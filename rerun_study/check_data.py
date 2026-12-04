"""Check the collected snapshots for small samples, bot reruns, and missing days."""

import gzip
import json
from datetime import timedelta

from capture_data import ROOT, rerun_attempts_after_failure
from ingest_github import parse_utc


def review(snapshot):
    start, end, cutoff = (parse_utc(snapshot["window"][key]) for key in ("start", "end", "attempt_start_cutoff"))
    runs = snapshot["enumerations"]["after"]["runs"]
    failed = rerun = by_bot = 0
    for history in snapshot["histories"]:
        attempts = [item["attempt"] for item in history["attempts"]]
        if not attempts or attempts[0]["run_attempt"] != 1 or attempts[0]["conclusion"] != "failure":
            continue
        failed += 1
        numbers = rerun_attempts_after_failure(attempts, cutoff)
        rerun += bool(numbers)
        by_bot += any(attempt["by_bot"] for attempt in attempts if attempt["run_attempt"] in numbers)

    days = {parse_utc(run["created_at"]).date() for run in runs}
    window = [start.date() + timedelta(days=offset) for offset in range((end - start).days)]
    missing = [day for day in window if day.weekday() < 5 and day not in days]
    notes = []
    if rerun < 50:
        notes.append("small sample")
    if by_bot * 2 > rerun:
        notes.append("mostly bots")
    if missing:
        notes.append(f"{len(missing)} weekdays without runs")
    return {"runs": len(runs), "failed": failed, "rerun": rerun, "by_bot": by_bot, "notes": notes}


def main():
    print("| Project | Runs | Failed runs | Rerun | Rerun by a bot | Notes |")
    print("| --- | ---: | ---: | ---: | ---: | --- |")
    for path in sorted((ROOT / "data/cohorts").glob("*-pull-requests-*.json.gz")):
        snapshot = json.loads(gzip.decompress(path.read_bytes()))
        row = review(snapshot)
        print(f"| `{snapshot['repository']}` | {row['runs']:,} | {row['failed']:,} | {row['rerun']:,} | "
              f"{row['by_bot']:,} | {', '.join(row['notes'])} |")


if __name__ == "__main__":
    main()
