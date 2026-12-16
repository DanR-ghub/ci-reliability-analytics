"""Collect every finished week, add the helper files, and rebuild the reports. The weekly workflow runs it.

The steps run in this order, because each one needs the result of the one before it:

1. rerun_study/capture_data.py saves one folder per finished week of each project.
2. The database is built from all folders, while the new ones still lack their helper files.
3. rerun_study/capture_unstarted_runs.py finds the failed runs in which no job started.
4. The database is built again, because those runs do not count as failures.
5. rerun_study/capture_recovery_times.py and capture_failed_jobs.py read the runs that need them.
6. The database is built again, because the failed jobs show which jobs failed at random.
7. rerun_study/capture_failure_causes.py reads the logs of those jobs before GitHub deletes them.
8. The database is built from complete folders only.
9. The report tables, the project pages, the browser report, and the numbers in the README are written again.

The database loads only files recorded in data/manifest.csv, so scripts/write_manifest.py runs after each step
that adds files.

Any error stops it. The weekly workflow then opens no pull request, so a failed collection changes nothing.
"""

import argparse
import csv
import os
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from raw_files import ROOT, batch_folders, window_of

DATABASE = ROOT / "data/local/rerun-study.duckdb"
REPOSITORY = "https://github.com/DanR-ghub/ci-reliability-analytics"
GOLD = ROOT / "data/gold"


def run(script, *arguments):
    print(f"\n> {script} {' '.join(arguments)}", flush=True)
    subprocess.run([sys.executable, str(ROOT / script), *arguments], cwd=ROOT, check=True)


def build(*options):
    run("scripts/run_rerun_kpis.py", "--output", str(DATABASE), *options)


def project_numbers(folder=GOLD):
    """Return the period, the runs, and the failed, rerun, and recovered runs of each project in the report tables."""
    with (folder / "report_projects.csv").open(encoding="utf-8", newline="") as file:
        numbers = {row["repository"]: {"name": row["project"], "last_day": row["last_day"],
                                       "runs": int(row["listed_runs"]), "failed": 0, "rerun": 0, "recovered": 0}
                   for row in csv.DictReader(file)}
    with (folder / "report_failed_runs.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            project = numbers[row["repository"]]
            project["failed"] += 1
            project["rerun"] += row["rerun"] == "true"
            project["recovered"] += row["recovered"] == "true"
    return numbers


def rate(part, whole):
    return f"{part / whole:.0%}" if whole else "none"


def summary(new_folders, before, after):
    """Describe the new weeks and how the numbers of each project changed, for the pull request."""
    # A folder is named after its window, whose end is the first day after it.
    weeks = [f"{start} to {date.fromisoformat(end) - timedelta(days=1)}"
             for start, end in sorted({tuple(folder.name.split("--")) for folder in new_folders})]
    lines = [
        f"This pull request adds the pull request runs of {', '.join(weeks)}, "
        f"in {len(new_folders)} new folders in data/raw, one per project and week.",
        "",
        "| Project | Data until | Runs | Failed runs | Rerun after a failure | Turned green |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for repository, new in sorted(after.items(), key=lambda item: item[1]["name"].lower()):
        old = before.get(repository, {"last_day": "none", "runs": 0, "failed": 0, "rerun": 0, "recovered": 0})
        show = lambda value: f"{value:,}" if isinstance(value, int) else value
        changed = lambda key: show(new[key]) if old[key] == new[key] else f"{show(old[key])} → {show(new[key])}"
        lines.append(" | ".join([
            f"| {new['name']}", changed("last_day"), changed("runs"), changed("failed"),
            f"{rate(old['rerun'], old['failed'])} → {rate(new['rerun'], new['failed'])}",
            f"{rate(old['recovered'], old['rerun'])} → {rate(new['recovered'], new['rerun'])} |",
        ]))
    lines += [
        "",
        "The weekly workflow collected the data, rebuilt every report table, and ran the tests. "
        "Merge it to update the reports, the full study, the project pages, and the numbers in the README. "
        f"[How to review it]({REPOSITORY}/blob/main/docs/data-refresh.md#review-the-pull-request).",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--now", help="Collect the weeks finished by this time instead of now, for a test")
    parser.add_argument("--summary", type=Path, help="Write the description of the pull request to this file")
    args = parser.parse_args()
    # The summary holds arrows, which the Windows console cannot show in its default encoding.
    sys.stdout.reconfigure(encoding="utf-8")
    before_folders = set(batch_folders())
    before = project_numbers()

    run("rerun_study/capture_data.py", *(["--now", args.now] if args.now else []))
    new_folders = sorted(set(batch_folders()) - before_folders)
    changed = bool(new_folders)
    if changed:
        run("scripts/write_manifest.py")
        build("--allow-incomplete")
        run("rerun_study/capture_unstarted_runs.py", str(DATABASE))
        run("scripts/write_manifest.py")
        build("--allow-incomplete")
        run("rerun_study/capture_recovery_times.py", str(DATABASE))
        run("rerun_study/capture_failed_jobs.py", str(DATABASE))
        run("scripts/write_manifest.py")
        build("--allow-incomplete")
        run("rerun_study/capture_failure_causes.py", str(DATABASE))
        run("scripts/write_manifest.py")
        build()
        run("scripts/export_report_data.py", str(DATABASE))
        run("scripts/write_project_pages.py", str(DATABASE))
        run("scripts/write_site.py", str(DATABASE))
        text = summary(new_folders, before, project_numbers())
        print("\n" + text)
        if args.summary:
            args.summary.write_text(text, encoding="utf-8")
        for folder in new_folders:
            repository, start = window_of(folder)
            print(f"New: {repository} from {start:%Y-%m-%d}")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            output.write(f"changed={str(changed).lower()}\n")
            if new_folders:
                end = max(date.fromisoformat(folder.name.split("--")[1]) for folder in new_folders)
                output.write(f"last_day={end - timedelta(days=1):%Y-%m-%d}\n")


if __name__ == "__main__":
    main()
