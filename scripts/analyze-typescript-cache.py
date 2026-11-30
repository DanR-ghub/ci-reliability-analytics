"""Evaluate the preregistered TypeScript cache decision from pair evidence."""

import argparse
import json
from math import isfinite, sqrt
from pathlib import Path
from statistics import mean, stdev

from typescript_cache_plan import PAIRS, PRACTICAL_THRESHOLD, REVISIONS, T_CRITICAL_DF_4

PHASES = {"install", "build", "single_threaded", "default"}


def pair_reduction(record):
    arms = record["arms"]
    baseline, treatment = arms["A"], arms["B"]
    if baseline["build_cache"] != "empty" or treatment["build_cache"] != "restored":
        raise ValueError("cache states differ from the protocol")
    if baseline["checks"] != treatment["checks"] or baseline["compiler_version"] != treatment["compiler_version"]:
        raise ValueError("compiler versions or diagnostics differ")
    if not record["archive_sha256"] or not record["dependency_hashes"]:
        raise ValueError("missing provenance for the cache archive or dependencies")
    for arm, expected_phases in ((baseline, PHASES), (treatment, PHASES | {"restore"})):
        if not arm["built_with_race"] or arm["exit_codes"] != dict.fromkeys(PHASES, 0):
            raise ValueError("race-enabled builds and all four successful steps are required")
        if set(arm["phases_ms"]) != expected_phases:
            raise ValueError("missing or unexpected phase timings")
        if any(not isinstance(value, (int, float)) or not isfinite(value) or value <= 0
               for value in [arm["elapsed_ms"], *arm["phases_ms"].values()]):
            raise ValueError("invalid time measurement")
    return 100 * (baseline["elapsed_ms"] - treatment["elapsed_ms"]) / baseline["elapsed_ms"]


def analyze(records):
    attempts = {pair_id: [] for pair_id in PAIRS}
    for record in records:
        pair_id = record["pair_id"]
        spec = PAIRS.get(pair_id)
        if spec is None or any(record.get(key) != value for key, value in spec.items()):
            raise ValueError(f"Evidence does not match the registered plan for {pair_id}")
        attempts[pair_id].append(record)

    reductions = {revision: [] for revision in REVISIONS}
    unresolved = []
    for pair_id, history in attempts.items():
        history.sort(key=lambda record: record["attempt"])
        numbers = [record["attempt"] for record in history]
        if not numbers or numbers[0] != 1 or len(numbers) > 2 or len(set(numbers)) != len(numbers):
            unresolved.append(f"{pair_id}: missing or unexpected attempts")
            continue
        if len(history) == 2 and history[0]["status"] != "setup_failed":
            unresolved.append(f"{pair_id}: retry outside the protocol")
            continue
        final = history[-1]
        if final["status"] != "valid":
            unresolved.append(f"{pair_id}: {final['status']}")
            continue
        try:
            reductions[final["revision"]].append(pair_reduction(final))
        except (ValueError, KeyError) as error:
            unresolved.append(f"{pair_id}: {error}")

    completed = sum(map(len, reductions.values()))
    summary = {"valid_pairs": completed, "expected_pairs": len(PAIRS),
               "unresolved": unresolved, "decision": "inconclusive"}
    if unresolved:
        return summary

    commit_means = {revision: mean(values) for revision, values in reductions.items()}
    middle = mean(commit_means.values())
    margin = T_CRITICAL_DF_4 * stdev(commit_means.values()) / sqrt(len(REVISIONS))
    lower, upper = middle - margin, middle + margin
    decision = "inconclusive"
    if lower > PRACTICAL_THRESHOLD:
        decision = "meets_practical_threshold"
    elif upper < PRACTICAL_THRESHOLD:
        decision = "below_practical_threshold"
    return {
        **summary,
        "decision": decision,
        "commit_means_pct": commit_means,
        "estimate_pct": middle,
        "interval_95_pct": [lower, upper],
        "practical_threshold_pct": PRACTICAL_THRESHOLD,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.evidence.is_file():
        records = json.loads(args.evidence.read_text(encoding="utf-8"))
    elif args.evidence.is_dir():
        paths = sorted(args.evidence.rglob("P*-attempt-*.json"))
        records = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    else:
        parser.error("evidence must be a JSON ledger or a directory of pair records")
    result = json.dumps(analyze(records), indent=2, sort_keys=True)
    args.output.write_text(result + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
