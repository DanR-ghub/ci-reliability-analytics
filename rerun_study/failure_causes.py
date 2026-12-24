"""Find in the log of a failed job why it failed: the tests it names, a failed download, a lost machine, or a time limit.

The rules are in docs/analysis/rerun-study-protocol.md, "Why jobs fail at random". The functions read only text, so they
can be tested without GitHub.
"""

import re

CAUSES = ("test", "download", "machine", "timeout", "unknown")
# One broken server or crash can fail hundreds of tests at once. Above this number, a log says nothing about one test.
MOST_TESTS = 10
TIMESTAMP = re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT[\d:.]+Z ?", re.M)
COLOUR = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
# How much of the log before the first error counts for the cause. A log also mentions downloads that worked in the end.
TAIL = 12_000
AFTER = 1_500

MACHINE = re.compile(
    r"AWS interrupted the EC2 Spot|runner has received a shutdown signal|lost communication with the server"
    r"|Failed to launch runner|The hosted runner encountered an error")
KILLED = re.compile(r"exit(?:ed with)? code 137\b|\bexited with 137\b")
# A name in quotes after "Could not resolve" is a file that a build could not find, not a download.
DOWNLOAD = re.compile(
    r"Could not (?:resolve(?! \")|collect|transfer)|[Cc]onnection (?:reset|refused|timed out|closed)|ETIMEDOUT|ECONNRESET"
    r"|UND_ERR_|SocketTimeoutException|SSLError|Max retries exceeded|max retries|stream error: stream ID"
    r"|i/o timeout|no healthy upstream|status code:? (?:429|5\d\d)|HTTP (?:Error |response code: |status )?(?:429|5\d\d)"
    r"|\b50[0234]:? (?:Bad|Service|Gateway|Internal)|Response code (?:403|429|5\d\d|618)|returned error: (?:429|[56]\d\d)"
    r"|error sending request|request error while|answered with HTTP|Unexpected HTTP response|unexpected status"
    r"|anonymous token|toomanyrequests|quota exhausted|Failed to fetch|[Ff]ailed to (?:download|copy|resolve)"
    r"|Downloading from \S+ failed|Unable to (?:fetch|download)|download the requested|Can't get Docker image"
    r"|failed to solve: [\w./:-]+: not found|unresolved dependency|PluginResolutionException|DependencyResolutionException"
    r"|no installation candidate|DO NOT MATCH THE HASHES|corrupt and has been removed|is not valid JSON"
    r"|Failed to get JSON|RPC failed|npm error network|Network is unreachable|Temporary failure"
    r"|429: Too Many Requests|writing layer blob|failed to reserve cache|there is no version of|Internet unreachable"
    r"|> Could not find \S+:\S+:\S+|FileNotFoundException: https?://|process \"/bin/sh -c curl|from daemon: (?:Head|Get) "
    r"|['\"]gh['\"], ['\"]api['\"]|\(EPERM\): pnpm install"
    r"|EXECUTOR_LIFECYCLE_SCRIPT_FAILED|cypress postinstall|install: `node install\.js` exited"
    r"|npm (?:ERR!|error) code (?:E404|E5\d\d|EIDLETIMEOUT)|curl: \(\d+\) |429: This request was rate-limited"
    r"|ERR_PNPM_(?:NO_MATURE_MATCHING_VERSION|MINIMUM_RELEASE_AGE_VIOLATION)|Failed to \w+Artifact: "
    r"|Could not download the |: Premature EOF|unable to access 'https?://"
    r"|Error when performing the request to https?://")
TIMEOUT = re.compile(r"has timed out after \d+|exceeded the maximum execution time|^Timeout reached|^\s*\| TimeoutError"
                     r"|was not published within|ContainerLaunchException: Timed out waiting|timed out after \d+ (?:retries|seconds)"
                     r"|^Some tasks were terminated on timeout", re.M)


def clean(log):
    """The text of a log without the timestamps and colours that GitHub adds."""
    text = log.decode("utf-8", "replace") if isinstance(log, bytes) else log
    return COLOUR.sub("", TIMESTAMP.sub("", text.replace("\r\n", "\n").replace("\r", "\n")))


def _go(text):
    names = set(re.findall(r"^\s*--- FAIL: (\S+) \(", text, re.M)) | set(re.findall(r"^=== FAIL: \S+ (\S+) \(", text, re.M))
    # A test that writes to its log after it has ended stops all the others.
    names |= set(re.findall(r"^panic: Log in goroutine after (\S+) has completed", text, re.M))
    # A test fails when one of its parts fails, so only the part is named.
    return {name for name in names if not any(other.startswith(name + "/") for other in names)}


def _ginkgo(text):
    names = re.findall(r"^\s*\[(?:FAIL|Fail)\] (.*\[(?:It|BeforeEach|AfterEach)\].*)$", text, re.M)
    # The labels at the end, such as [NodeConformance], are not part of the name.
    return {re.sub(r"(?: \[[^][]*\])+$", "", " ".join(name.replace("[It] ", "").split())) for name in names}


def _maven(text):
    names = re.findall(r"^\[ERROR\] +([\w.$]+\.\w+)[^\n]*? -- Time elapsed: [^\n]*<<< (?:FAILURE|ERROR)!", text, re.M)
    return {re.sub(r"^(?:\w+\.)+(?=[A-Z])", "", name) for name in names}


def _pytest(text):
    names = {name for name in re.findall(r"^(?:FAILED|ERROR) (\S+::\S+)", text, re.M)}
    if not names and re.search(r"^=+ FAILURES =+$", text, re.M):
        names = set(re.findall(r"^_{3,} (\S+) _{3,}$", text, re.M))
    return names


def _unittest(text):
    """CPython runs failed tests again. Its last list names the files that failed in the end."""
    lists = (r"^\d+ tests? (?:failed|failed again|altered the execution environment \(env changed\)):\n"
             r"((?: {4}\S.*\n(?: {6,}\S.*\n)*)+)")
    # If the last part lists nothing, the second run was stopped, and the first result stands.
    found = re.findall(lists, text.rpartition("== Tests result:")[2], re.M) or re.findall(lists, text, re.M)[-1:]
    if not found:
        return set()
    files = {name.rstrip(":").removeprefix("test.") for part in found
             for line in re.findall(r"^ {4}(\S.*)$", part, re.M) for name in line.split()}
    found = {owner if owner.endswith("." + test) else f"{owner}.{test}"
             for test, owner in re.findall(r"^(?:FAIL|ERROR): (test\w+) \(([\w.]+)\)", text, re.M)}
    found = {name.removeprefix("test.") for name in found}
    named = {name for name in found if any(name.startswith(file + ".") for file in files)}
    return named | {file for file in files if not any(name.startswith(file + ".") for name in named)}


def _trino_product(text):
    """Trino's product tests print the stack trace of each failure. Its last test line names the test."""
    names = set()
    for block in re.split(r"^\[(?:FAILURE|ERROR)\] ", text, flags=re.M)[1:]:
        lines = re.findall(r"^\s+at io\.trino\.tests\.product\.[\w.]*?(Test\w+\.test\w+)\(", block[:20_000], re.M)
        if lines:
            names.add(lines[-1])
    return names


def _bazel(text):
    return set(re.findall(r"^(//\S+) +(?:\(\S+ cached\) )?(?:FAILED|TIMEOUT)(?! TO BUILD)", text, re.M))


def _jest(text):
    """Next.js runs a failed test file up to three times and names the files that never passed."""
    files = set(re.findall(r"^(\S+\.test\.\w+) failed to pass within \d+ retries", text, re.M))
    if files or re.search(r"finished on retry \d+/\d+", text):
        return files
    return {re.sub(r" \(\d+ ms\)$", "", name).strip() for name in re.findall(r"^\s*● (.* › .*)$", text, re.M)}


def _vitest(text):
    return {" › ".join(name.split(" > ")) for name in re.findall(r"^\s*FAIL +(\S+\.test\.\w+ > .+)$", text, re.M)} | set(
        re.findall(r"^\s*FAIL +(\S+\.test\.\w+) \[ \S+ \]$", text, re.M))


def _nextest(text):
    last = re.findall(r"^(?:\S+: +)?\s*(?:TRY \d+ )?(?:FAIL|TIMEOUT|SIGABRT|SIGSEGV) \[ *[\d.]+s\] (?:\([\d/ ]+\) )?(\S+ \S+)$",
                      text, re.M)
    return set(last)


def _cargo(text):
    # A test that stops the whole program has no result. Its name is on the last line.
    return set(re.findall(r"^test (\S+) \.\.\. FAILED$", text, re.M)) | set(
        re.findall(r"^note: test exited abnormally.*\ntest (\S+) \.\.\.\s*$", text, re.M))


def _playwright(text):
    """Playwright runs failed tests again. The tests that it lists as flaky passed in the end."""
    return {re.sub(r":\d+:\d+ › ", " › ", name) for part in re.findall(
        r"^(?:##\[notice\])?  \d+ failed\n((?: {4}(?:\[[^]\n]+\] › )?\S+:\d+:\d+ › .+\n)+)", text, re.M)
        for name in re.findall(r"^ {4}(?:\[[^]\n]+\] › )?(.+?) *$", part, re.M)}


def _mocha(text):
    names = set()
    for block in re.findall(r"^ +\d+ failing\n(.*?)(?=\n##\[|\Z)", text, re.M | re.S):
        lines = block.split("\n")
        for i, line in enumerate(lines):
            head = re.match(r"^  \d+\) (.+)$", line)
            if not head:
                continue
            parts = [head[1].strip()]
            for part in lines[i + 1:i + 6]:
                if parts[-1].endswith(":") or not re.match(r"^ {7,}\S", part):
                    break
                parts.append(part.strip())
            # Without a colon at the end, the lines are not the name of a test.
            # A hook of the root suite prepares all the tests, so it is not a test.
            if parts[-1].endswith(":") and not parts[0].endswith('hook in "{root}":'):
                names.add(" › ".join(parts).rstrip(":"))
    return names


def failed_tests(text):
    """The names of the tests that failed in the end, sorted."""
    readers = (_go, _ginkgo, _maven, _pytest, _unittest, _trino_product, _bazel, _jest, _vitest, _nextest, _cargo,
               _playwright, _mocha)
    names = set().union(*(reader(text) for reader in readers))
    if _ginkgo(text):
        # Ginkgo runs inside one Go test, such as TestCRISuite, which fails with any of its tests.
        names = {name for name in names if not re.fullmatch(r"Test\w*Suite", name)}
    return sorted(names)


def cause(text, tests):
    """Why the job failed. A lost machine comes first, because the tests that it stopped did not fail by themselves."""
    if MACHINE.search(text):
        return "machine"
    if tests:
        return "test"
    error = text.find("##[error]")
    end = text[max(0, error - TAIL):error + AFTER] if error >= 0 else text[-TAIL:]
    if DOWNLOAD.search(end):
        return "download"
    if TIMEOUT.search(end):
        return "timeout"
    if KILLED.search(end):
        return "machine"
    return "unknown"


def pull_request(text):
    """The number of the pull request whose code the job checked out, or None."""
    match = re.search(r"refs/(?:remotes/)?pull/(\d+)/(?:merge|head)", text)
    return int(match[1]) if match else None


def read_log(log):
    """The cause, the pull request, the number of failed tests, and their names, unless too many failed at once."""
    text = clean(log)
    tests = failed_tests(text)
    why = cause(text, tests)
    if why != "test":
        tests = []
    return {"cause": why, "pull_request": pull_request(text), "failed_tests": len(tests),
            "tests": tests if len(tests) <= MOST_TESTS else []}
