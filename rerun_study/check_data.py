"""Check the collected raw files for small samples, bot reruns, and missing days."""

from datetime import timedelta
from itertools import groupby

from capture_data import rerun_attempts_after_failure
from ingest_github import parse_utc
from raw_files import batch_folders, read_batch


def review(batch):
    cohort = batch["cohorts"][0]
    start, end, cutoff = (parse_utc(cohort[key]) for key in ("window_start", "window_end", "attempt_start_cutoff"))
    failed = rerun = by_bot = 0
    ordered = sorted(batch["attempts"], key=lambda attempt: (attempt["run_id"], attempt["run_attempt"]))
    for _, group in groupby(ordered, key=lambda attempt: attempt["run_id"]):
        attempts = list(group)
        if attempts[0]["run_attempt"] != 1 or attempts[0]["conclusion"] != "failure":
            continue
        failed += 1
        numbers = rerun_attempts_after_failure(attempts, cutoff)
        rerun += bool(numbers)
        by_bot += any(attempt["by_bot"] for attempt in attempts if attempt["run_attempt"] in numbers)

    days = {parse_utc(run["created_at"]).date() for run in batch["runs"]}
    window = [start.date() + timedelta(days=offset) for offset in range((end - start).days)]
    missing = [day for day in window if day.weekday() < 5 and day not in days]
    notes = []
    if rerun < 50:
        notes.append("small sample")
    if by_bot * 2 > rerun:
        notes.append("mostly bots")
    if missing:
        notes.append(f"{len(missing)} weekdays without runs")
    return {"runs": len(batch["runs"]), "failed": failed, "rerun": rerun, "by_bot": by_bot, "notes": notes}


def main():
    print("| Project | Window | Runs | Failed runs | Rerun | Rerun by a bot | Notes |")
    print("| --- | --- | ---: | ---: | ---: | ---: | --- |")
    for folder in batch_folders():
        batch = read_batch(folder)
        row = review(batch)
        print(f"| `{batch['cohorts'][0]['repository']}` | {folder.name} | {row['runs']:,} | {row['failed']:,} | "
              f"{row['rerun']:,} | {row['by_bot']:,} | {', '.join(row['notes'])} |")


if __name__ == "__main__":
    main()
