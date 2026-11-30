"""Run a planned pair in a disposable GitHub-hosted Ubuntu job."""

import argparse
from hashlib import file_digest
import json
import os
from pathlib import Path
import platform
import re
import runpy
import shutil
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from typescript_cache_plan import PAIRS

STEPS = runpy.run_path(str(Path(__file__).with_name("run-typescript-smoke.py")))["STEPS"]
PHASES = ("install", "build", "single_threaded", "default")


class SmokeFailure(Exception):
    pass


def output(command, cwd=None, env=None):
    return subprocess.check_output(command, cwd=cwd, env=env, text=True).strip()


def milliseconds(start):
    return (perf_counter_ns() - start) / 1_000_000


def measure(arm, checkout, env, archive, record, log):
    record.update({"built_with_race": False, "checks": {}, "phases_ms": {}, "exit_codes": {}})
    start = perf_counter_ns()
    if arm == "B":
        subprocess.run(("tar", "-xf", archive, "-C", env["GOCACHE"]), check=True)
        record["phases_ms"]["restore"] = milliseconds(start)

    for phase, (label, command) in zip(PHASES, STEPS, strict=True):
        step_start = perf_counter_ns()
        result = subprocess.run(command, cwd=checkout, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, errors="replace")
        finish = perf_counter_ns()
        record["phases_ms"][phase] = (finish - step_start) / 1_000_000
        record["exit_codes"][phase] = result.returncode
        if phase in ("single_threaded", "default"):
            record["checks"][phase] = result.stdout.strip()
        if phase == "default":
            record["elapsed_ms"] = (finish - start) / 1_000_000
        print(f"{arm} {label}: {record['phases_ms'][phase]:.1f} ms ({result.returncode})", flush=True)
        print(f"{label}\n{result.stdout}", file=log, flush=True)
        if result.returncode:
            raise SmokeFailure(f"{arm} {phase} exited {result.returncode}")

    binary = checkout / "built/local/tsc"
    build_info = output(("go", "version", "-m", binary), cwd=checkout, env=env)
    record["built_with_race"] = bool(re.search(r"(?m)^\s*build\s+-race=true\s*$", build_info))
    record["compiler_version"] = output((binary, "--version"), cwd=checkout, env=env)
    if not record["built_with_race"]:
        raise SmokeFailure(f"{arm} compiler build metadata did not confirm -race=true")


def digest(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def run_pair(upstream, root, spec, record, logs):
    revision = spec["revision"]
    if output(("git", "rev-parse", "HEAD"), cwd=upstream) != revision:
        raise ValueError("Checkout revision differs from the registered revision")

    checkout = root / "source"
    cache = root / "go-build"
    modules = root / "go-modules"
    npm_cache = root / "npm"
    archive = root / "go-build.tar"
    env = {
        **os.environ,
        "GOCACHE": str(cache),
        "GOMODCACHE": str(modules),
        "npm_config_cache": str(npm_cache),
        "GOFLAGS": "-modcacherw",
        "GOTOOLCHAIN": "local",
    }
    tracked = output(("git", "ls-files"), cwd=upstream).splitlines()
    lock_names = {"package-lock.json", "go.mod", "go.sum", "go.work", "go.work.sum"}
    record["dependency_hashes"] = {
        name: digest(upstream / name) for name in tracked if Path(name).name in lock_names
    }
    record["toolchain"] = {
        "node": output(("node", "--version"), env=env),
        "npm": output(("npm", "--version"), env=env),
        "go": output(("go", "env", "GOVERSION"), env=env),
        "cc": output(("cc", "--version"), env=env).splitlines()[0],
    }
    expected_versions = {"node": "v24.22.1", "npm": "11.21.1", "go": "go1.27.2"}
    if any(record["toolchain"][name] != version for name, version in expected_versions.items()):
        raise ValueError("Toolchain differs from the registered versions")

    def fresh_checkout():
        if checkout.exists():
            shutil.rmtree(checkout)
        subprocess.run(("git", "clone", "--quiet", "--local", "--no-hardlinks", "--no-checkout",
                        upstream, checkout), check=True)
        subprocess.run(("git", "checkout", "--quiet", "--detach", revision), cwd=checkout, check=True)
        if output(("git", "status", "--porcelain"), cwd=checkout) or (checkout / "built").exists():
            raise ValueError("Each arm requires clean sources and empty build outputs")

    fresh_checkout()
    cache.mkdir()
    with (logs / "prime.log").open("w", encoding="utf-8") as log:
        measure("prime", checkout, env, archive, {}, log)
    subprocess.run(("tar", "-cf", archive, "-C", cache, "."), check=True)
    record["archive_sha256"] = digest(archive)
    for location in (modules, npm_cache):
        location.mkdir(exist_ok=True)
        location.rename(root / f"seed-{location.name}")

    for arm in spec["order"]:
        fresh_checkout()
        shutil.rmtree(cache)
        cache.mkdir()
        for location in (modules, npm_cache):
            if location.exists():
                shutil.rmtree(location)
            shutil.copytree(root / f"seed-{location.name}", location)
        arm_record = {"build_cache": "empty" if arm == "A" else "restored"}
        record["arms"][arm] = arm_record
        with (logs / f"{arm}.log").open("w", encoding="utf-8") as log:
            measure(arm, checkout, env, archive, arm_record, log)

    baseline, treatment = (record["arms"][arm] for arm in "AB")
    if baseline["checks"] != treatment["checks"] or baseline["compiler_version"] != treatment["compiler_version"]:
        raise SmokeFailure("Compiler versions or fixture check diagnostics differ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", action="store_true")
    parser.add_argument("--pair", choices=PAIRS)
    parser.add_argument("--upstream", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.matrix:
        print(json.dumps({"include": list(PAIRS.values())}, separators=(",", ":")))
        return
    if not (args.pair and args.upstream and args.output):
        parser.error("provide --pair, --upstream and --output to run a pair")

    spec = PAIRS[args.pair]
    attempt = int(os.environ["GITHUB_RUN_ATTEMPT"])
    run_url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    record = {
        **spec,
        "attempt": attempt,
        "job_run_url": f"{run_url}/attempts/{attempt}",
        "runner": {"image": os.environ["ImageOS"], "version": os.environ["ImageVersion"],
                   "architecture": platform.machine()},
        "arms": {},
        "status": "setup_failed",
    }
    args.output.mkdir(parents=True, exist_ok=True)
    try:
        with TemporaryDirectory(prefix="typescript-cache-", dir=os.environ["RUNNER_TEMP"]) as scratch:
            run_pair(args.upstream.resolve(), Path(scratch), spec, record, args.output)
        record["status"] = "valid"
    except SmokeFailure as error:
        record.update(status="validation_failed", reason=str(error))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        record["reason"] = str(error)
    finally:
        path = args.output / f"{args.pair}-attempt-{attempt}.json"
        path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("PAIR_EVIDENCE " + json.dumps(record, separators=(",", ":")), flush=True)

    if record["status"] != "valid":
        raise SystemExit(record["reason"])


if __name__ == "__main__":
    main()
