"""Tests for .github/scripts/ci_retry.py and .github/workflows/ci-retry.yml."""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "scripts" / "ci_retry.py"
WORKFLOWS = ROOT / ".github" / "workflows"

_spec = importlib.util.spec_from_file_location("ci_retry", SCRIPT)
cr = importlib.util.module_from_spec(_spec)
sys.modules["ci_retry"] = cr   # dataclasses look the module up
_spec.loader.exec_module(cr)

NOT_ACQUIRED = ("The job was not acquired by Runner of type hosted even after "
                "multiple attempts")
CAPACITY = ("Due to capacity constraints, jobs targeting macOS arm64 runners "
            "may experience longer queue times.")


def ok(name):
    return cr.Job(1, name, "success", runner_name="GitHub Actions 7", steps_run=9)


def not_acquired(name="build (macos-latest, app)"):
    # What the GitHub API returned for job 152461482577 on 2026-12-15.
    return cr.Job(2, name, "cancelled", runner_name="", steps_run=0,
                  annotations=[NOT_ACQUIRED, CAPACITY])


def test_failure_only_from_the_runner_is_re_run():
    jobs = [ok("build (windows-latest, nsis)"), not_acquired(),
            cr.Job(3, "publish", "skipped")]
    rerun, reason = cr.decide(jobs, attempt=1, newer_run=False)
    assert rerun
    assert "build (macos-latest, app)" in reason


def test_cancelled_dependent_job_does_not_block_the_re_run():
    publish = cr.Job(3, "publish", "cancelled", runner_name="", steps_run=0)
    assert cr.classify(publish) == "dependent"
    assert cr.decide([not_acquired(), publish], 1, False)[0]


@pytest.mark.parametrize("job", [
    # A failing test: the runner ran the steps.
    cr.Job(4, "unit (ubuntu-latest, 3.12)", "failure", runner_name="GitHub Actions 3",
           steps_run=6, annotations=["Process completed with exit code 1."]),
    # A timeout is a real failure too.
    cr.Job(5, "e2e (windows-latest)", "cancelled", runner_name="GitHub Actions 9",
           steps_run=4, annotations=["The job has exceeded the maximum execution time"]),
])
def test_a_real_failure_is_never_re_run(job):
    assert cr.classify(job) == "real"
    rerun, reason = cr.decide([not_acquired(), job], 1, False)
    assert not rerun
    assert job.name in reason


def test_no_runner_problem_no_re_run():
    failed = cr.Job(6, "book", "failure", runner_name="GitHub Actions 2", steps_run=5)
    assert not cr.decide([failed], 1, False)[0]
    assert not cr.decide([ok("book")], 1, False)[0]


def test_newer_run_or_too_many_attempts_stop_the_re_run():
    assert not cr.decide([not_acquired()], 1, newer_run=True)[0]
    assert cr.decide([not_acquired()], cr.MAX_ATTEMPTS - 1, False)[0]
    rerun, reason = cr.decide([not_acquired()], cr.MAX_ATTEMPTS, False)
    assert not rerun and "attempt" in reason


@pytest.mark.parametrize("message", [
    NOT_ACQUIRED,
    "The hosted runner: GitHub Actions 12 lost communication with the server.",
    "The runner has received a shutdown signal.",
    "An error occurred while provisioning resources (Error Type: Disconnect).",
])
def test_known_runner_messages_are_infra(message):
    job = cr.Job(7, "x", "failure", runner_name="GitHub Actions 1", steps_run=3,
                 annotations=[message])
    assert cr.classify(job) == "infra"


def test_workflow_watches_every_workflow_and_is_least_privilege():
    wf = (WORKFLOWS / "ci-retry.yml").read_text(encoding="utf-8")
    watched = re.search(r"workflows: \[([^\]]*)\]", wf).group(1)
    watched = {w.strip() for w in watched.split(",")}
    names = set()
    for path in WORKFLOWS.glob("*.yml"):
        name = re.search(r"^name: (\S+)", path.read_text(encoding="utf-8"), re.M).group(1)
        names.add(name)
    names.discard("ci-retry")
    assert names <= watched, f"ci-retry.yml does not watch: {sorted(names - watched)}"
    top = wf.split("jobs:", 1)[0]
    assert "permissions:\n  contents: read" in top
    assert "actions: write" in wf
    assert "secrets." not in wf
    # workflow_run gets a write token for pull request runs: never run PR code.
    assert "github.event.workflow_run.head_sha" not in wf
    assert "sparse-checkout: .github/scripts" in wf
    for line in wf.splitlines():
        if "uses:" in line:
            ref = line.split("@", 1)[1].split()[0]
            assert len(ref) == 40, f"action not pinned to a commit SHA: {line}"


def test_runner_apt_steps_drop_the_microsoft_list():
    """packages.microsoft.com answered 403 on 2026-12-15/16 and failed apt-get
    update (renders, the e2e browser install). Every runner step that runs apt
    first removes that list, which no job here needs. The WSL steps of
    fresh-install.yml run in a fresh distribution without it."""
    drop = "sudo rm -f $(grep -rl packages.microsoft.com /etc/apt/sources.list.d/ || true)"
    for path in WORKFLOWS.glob("*.yml"):
        if path.name == "fresh-install.yml":
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if "apt-get update" in line or "--with-deps" in line:
                before = "\n".join(lines[max(0, i - 3):i])
                assert drop in before, f"{path.name}:{i + 1} runs apt without dropping the list"
