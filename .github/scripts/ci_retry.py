#!/usr/bin/env python3
"""Re-run the jobs of a workflow run that failed only because of GitHub.

Run by .github/workflows/ci-retry.yml when a watched workflow run ends red.
Standard library and ``gh`` only.

Some failures are not caused by the code. The most frequent one: a job
waits about 15 to 20 minutes for a runner and is then cancelled with the
annotation "The job was not acquired by Runner of type hosted even after
multiple attempts" (GitHub has too few runners of that type; it happened
most on ``macos-latest`` arm64, before the course dropped macOS). The run is
red, ``lectures/pipeline/safemerge.sh`` refuses the PR,
and a release can lose its installers. A re-run of the failed jobs is the
fix.

The script re-runs the failed jobs of the run only when all of these are
true:

- at least one failed job has an annotation that names a GitHub-side runner
  problem (``INFRA_PATTERNS``),
- no failed job failed in its own steps (a test failure, a build error, a
  timeout): those are real failures and a re-run could hide a flaky test,
- no newer run of the same workflow exists for the same branch (a newer
  push replaces the run anyway; its cancelled jobs are not a failure),
- the run has had fewer than ``MAX_ATTEMPTS`` attempts.

A failed job that never got a runner and has no annotation (for example a
``publish`` job whose ``needs`` were cancelled) counts as neither. The
script never fails the workflow because of the run it looks at: it only
reports what it decided (also in the job summary).

Usage: ci_retry.py --repo OWNER/NAME --run-id ID [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass, field

# The run attempt that would follow attempt 3 is not started: if GitHub fails
# three times in a row, a person (or the CI watch) should look.
MAX_ATTEMPTS = 3

# Lower-case parts of annotation messages that GitHub writes when the
# runner, not the job, failed.
INFRA_PATTERNS = (
    "was not acquired by runner",
    "lost communication with the server",
    "runner has received a shutdown signal",
    "while provisioning resources",
    "hosted runner encountered an error",
)

RED = ("failure", "cancelled", "timed_out", "startup_failure")


@dataclass
class Job:
    id: int
    name: str
    conclusion: str | None
    runner_name: str = ""
    steps_run: int = 0
    annotations: list[str] = field(default_factory=list)


def classify(job: Job) -> str:
    """Return "ok", "infra", "real" or "dependent" for one job."""
    if job.conclusion not in RED:
        return "ok"
    text = " ".join(job.annotations).lower()
    if any(p in text for p in INFRA_PATTERNS):
        return "infra"
    if not job.runner_name and job.steps_run == 0:
        return "dependent"
    return "real"


def decide(jobs: list[Job], attempt: int, newer_run: bool) -> tuple[bool, str]:
    """Return (re-run?, reason)."""
    kinds = {j.name: classify(j) for j in jobs}
    infra = sorted(n for n, k in kinds.items() if k == "infra")
    real = sorted(n for n, k in kinds.items() if k == "real")
    if not infra:
        return False, "no job failed because of a GitHub runner problem"
    if real:
        return False, ("not re-run: real failures too (" + ", ".join(real)
                       + "); runner problem in " + ", ".join(infra))
    if newer_run:
        return False, "not re-run: a newer run of this workflow exists for the branch"
    if attempt >= MAX_ATTEMPTS:
        return False, (f"not re-run: attempt {attempt} of {MAX_ATTEMPTS} also hit a "
                       "runner problem (" + ", ".join(infra) + ")")
    return True, "re-run: GitHub runner problem in " + ", ".join(infra)


class GhError(Exception):
    """A ``gh`` call failed; the message holds its output."""


def gh(*args: str) -> str:
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode:
        out = " ".join((r.stdout + r.stderr).split())
        raise GhError(f"gh {' '.join(args[:2])} failed (exit {r.returncode}): {out}")
    return r.stdout


def api(path: str) -> dict | list:
    return json.loads(gh("api", path))


def load_jobs(repo: str, run_id: str) -> list[Job]:
    jobs: list[Job] = []
    page = 1
    while True:
        data = api(f"repos/{repo}/actions/runs/{run_id}/jobs?filter=latest"
                   f"&per_page=100&page={page}")
        batch = data["jobs"]
        for j in batch:
            job = Job(
                id=j["id"], name=j["name"], conclusion=j.get("conclusion"),
                runner_name=j.get("runner_name") or "",
                steps_run=sum(1 for s in j.get("steps") or []
                              if s.get("conclusion") not in (None, "skipped")),
            )
            if job.conclusion in RED:
                notes = api(f"repos/{repo}/check-runs/{job.id}/annotations")
                job.annotations = [a.get("message") or "" for a in notes]
            jobs.append(job)
        if len(batch) < 100:
            return jobs
        page += 1


def newer_run_exists(repo: str, run: dict) -> bool:
    runs = api(f"repos/{repo}/actions/workflows/{run['workflow_id']}/runs"
               f"?branch={run['head_branch']}&per_page=5")["workflow_runs"]
    return any(r["id"] != run["id"] and r["created_at"] > run["created_at"]
               for r in runs)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--repo", required=True)
    p.add_argument("--run-id", required=True)
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)

    run = api(f"repos/{a.repo}/actions/runs/{a.run_id}")
    jobs = load_jobs(a.repo, a.run_id)
    rerun, reason = decide(jobs, int(run.get("run_attempt") or 1),
                           newer_run_exists(a.repo, run))
    line = f"{run['name']} run {a.run_id} (attempt {run.get('run_attempt')}): {reason}"
    if rerun and not a.dry_run:
        gh("api", "-X", "POST", f"repos/{a.repo}/actions/runs/{a.run_id}/rerun-failed-jobs")
    print(line)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
