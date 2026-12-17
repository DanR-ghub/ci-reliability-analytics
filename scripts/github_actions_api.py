import json
import math
import re
import time
from datetime import timedelta
from email.utils import parsedate_to_datetime
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


API_HOST = "api.github.com"
RUN_LIMIT = 1000
SECOND = timedelta(seconds=1)
NEXT_LINK = re.compile(r'<([^>]+)>\s*;\s*rel="next"')


def check_api_url(url):
    target = urlsplit(url)
    if target.scheme != "https" or target.netloc != API_HOST:
        raise ValueError("Expected a GitHub REST API URL on https://api.github.com")


class ApiRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_api_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class NoRedirects(HTTPRedirectHandler):
    """Return a redirect to the caller as it is, because the token must not go to another host."""

    def http_error_302(self, req, fp, code, msg, headers):
        return fp

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


class CappedRunWindow(Exception):
    pass


def retry_delay(error, attempt, now):
    headers = error.headers
    retry_after = headers.get("Retry-After")
    if retry_after is not None:
        if retry_after.isdecimal():
            return int(retry_after)
        try:
            date = parsedate_to_datetime(retry_after)
            if date.tzinfo is not None:
                return max(0, math.ceil(date.timestamp() - now))
        except (TypeError, ValueError, OverflowError):
            pass

    if error.code in {403, 429}:
        if headers.get("X-RateLimit-Remaining") == "0":
            reset = headers.get("X-RateLimit-Reset", "")
            if reset.isdecimal():
                return max(1, math.ceil(int(reset) - now))
        if error.code == 429 or b"rate limit" in error.read(4096).lower():
            return 60 * 2**attempt
    if error.code in {500, 502, 503, 504}:
        return 2**attempt
    return None


class GitHubActions:
    def __init__(self, token=None, *, opener=None, file_opener=None, sleep=time.sleep, clock=time.time):
        self.opener = opener if opener is not None else build_opener(ApiRedirects())
        # Files, such as job logs, are stored on another host. GitHub answers with a redirect to them.
        self.file_opener = file_opener if file_opener is not None else build_opener(NoRedirects())
        self.sleep = sleep
        self.clock = clock
        self.headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "ci-reliability-analytics",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def get(self, url):
        check_api_url(url)
        return self.read(self.opener, Request(url, headers=self.headers),
                         lambda response: (json.load(response), response.headers.get("Link", "")))

    def log(self, source_url, job_id):
        """Return the log of a job as bytes. GitHub redirects to a link that needs no token and works for a minute."""
        url = f"{source_url}/jobs/{job_id}/logs"
        check_api_url(url)
        for last in (False, True):
            link = self.read(self.file_opener, Request(url, headers=self.headers),
                             lambda response: response.headers.get("Location"))
            if urlsplit(link or "").scheme != "https":
                raise ValueError("Expected a redirect to the log")
            try:
                return self.read(self.file_opener, Request(link, headers={"User-Agent": self.headers["User-Agent"]}),
                                 lambda response: response.read())
            except RuntimeError as error:
                # The link expired while the download was tried again, so ask for a new one.
                if last or "HTTP 403" not in str(error):
                    raise

    def read(self, opener, request, parse):
        """Open a request and return what parse makes of the response. Try again after temporary errors."""
        for attempt in range(4):
            try:
                with opener.open(request, timeout=20) as response:
                    return parse(response)
            except HTTPError as error:
                with error:
                    delay = retry_delay(error, attempt, self.clock())
                reason = f"HTTP {error.code}"
            # A dropped connection can also cut a response short while it is read.
            except (OSError, HTTPException):
                delay = 2**attempt
                reason = "connection error"
            if delay is None or delay > 120 or attempt == 3:
                wait = f"; server wait is {delay} seconds" if delay is not None and delay > 120 else ""
                raise RuntimeError(f"GitHub API request failed ({reason}{wait}): {urlsplit(request.full_url).path}")
            self.sleep(delay)

    def collect(self, url, item_key, *, limit=None):
        items = {}
        seen_pages = set()
        total = None
        while url:
            if url in seen_pages:
                raise RuntimeError("GitHub pagination returned the same page twice")
            seen_pages.add(url)
            response, links = self.get(url)
            count = response["total_count"]
            if limit is not None and count >= limit:
                raise CappedRunWindow
            if total is not None and total != count:
                raise RuntimeError("GitHub result count changed during pagination; retry the batch")
            total = count
            for item in response[item_key]:
                key = item["id"]
                if key in items:
                    raise RuntimeError(f"GitHub pagination repeated {item_key} ID {key}; retry the batch")
                items[key] = item
            next_page = NEXT_LINK.search(links)
            url = next_page[1] if next_page else None
        if len(items) != total:
            raise RuntimeError(f"Expected {total} {item_key} from GitHub, received {len(items)}")
        return items.values()

    def completed_runs(self, source_url, workflow_id, start, end):
        return self.runs(source_url, workflow_id, start, end, status="completed")

    def runs(self, source_url, workflow_id, start, end, **filters):
        # GitHub's range is inclusive. Match the half-open UTC window in the checkpoint.
        created = f"{start:%Y-%m-%dT%H:%M:%SZ}..{end - SECOND:%Y-%m-%dT%H:%M:%SZ}"
        query = urlencode({"created": created, **filters, "per_page": 100})
        scope = f"/workflows/{workflow_id}" if workflow_id is not None else ""
        url = f"{source_url}{scope}/runs?{query}"
        try:
            rows = self.collect(url, "workflow_runs", limit=RUN_LIMIT)
        except CappedRunWindow:
            seconds = int((end - start).total_seconds())
            if seconds <= 1:
                raise RuntimeError(f"GitHub run cap reached in the one-second window starting {start}") from None
            midpoint = start + timedelta(seconds=seconds // 2)
            yield from self.runs(source_url, workflow_id, start, midpoint, **filters)
            yield from self.runs(source_url, workflow_id, midpoint, end, **filters)
        else:
            yield from rows

    def attempt(self, source_url, run_id, number):
        url = f"{source_url}/runs/{run_id}/attempts/{number}"
        payload, _ = self.get(url)
        return payload

    def jobs(self, source_url, run_id, number):
        url = f"{source_url}/runs/{run_id}/attempts/{number}/jobs?per_page=100"
        return self.collect(url, "jobs")
