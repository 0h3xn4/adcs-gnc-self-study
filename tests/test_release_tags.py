"""Tests for .github/scripts/release_tags.py (the release workflow).

The script runs in a throwaway git repository with a bare "origin" and a
fake ``gh`` on PATH that records each call and acts like the GitHub API.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "release_tags.py"

pytestmark = [
    pytest.mark.skipif(shutil.which("git") is None, reason="needs git"),
    # The release workflow runs on ubuntu-latest only. The fake gh is a
    # "#!python" script, which Windows cannot start as "gh".
    pytest.mark.skipif(sys.platform == "win32", reason="the release workflow runs on Linux"),
]

CHANGELOG = """\
# Changelog

## [{new}] - 2026-12-12

### Fixed

- Entry for {new}.

## [0.1.0]

- First version.
"""

FAKE_GH = r'''
import json, os, subprocess, sys
args = sys.argv[1:]
with open(os.environ["FAKE_GH_LOG"], "a") as f:
    f.write(json.dumps(args) + "\n")
assert args[0] == "api", args
path = args[1]
fields = {}
for flag, value in zip(args, args[1:]):
    if flag in ("-f", "-F"):
        k, _, v = value.partition("=")
        if flag == "-F" and v.startswith("@"):
            v = open(v[1:]).read()
        fields[k] = v
releases = os.environ["FAKE_GH_RELEASES"]


def refuse():  # what gh prints when GitHub answers 403
    print('{"message":"Resource not accessible by integration","status":"403"}')
    print("gh: Resource not accessible by integration (HTTP 403)", file=sys.stderr)
    sys.exit(1)


if path.endswith("/git/refs") and fields["ref"].endswith(os.environ.get("FAKE_GH_REFUSE", "-")):
    refuse()
elif path.endswith("/git/refs"):
    subprocess.run(["git", "--git-dir", os.environ["FAKE_GH_ORIGIN"], "update-ref",
                    fields["ref"], fields["sha"]], check=True)
elif "/releases?" in path:
    page = int(path.rsplit("page=", 1)[1])
    names = open(releases).read().split() if os.path.exists(releases) else []
    print("\n".join(names[(page - 1) * 100: page * 100]))
elif path.endswith("/releases"):
    if fields["tag_name"].endswith(os.environ.get("FAKE_GH_REFUSE_RELEASE_TAG", "-")):
        refuse()
    tags = subprocess.run(["git", "--git-dir", os.environ["FAKE_GH_ORIGIN"], "tag"],
                          capture_output=True, text=True, check=True).stdout.split()
    if fields["tag_name"] not in tags:   # GitHub creates the tag at the target
        subprocess.run(["git", "--git-dir", os.environ["FAKE_GH_ORIGIN"], "update-ref",
                        "refs/tags/" + fields["tag_name"], fields["target_commitish"]],
                       check=True)
    with open(releases, "a") as f:
        f.write(fields["tag_name"] + "\n")
    with open(releases + ".json", "a") as f:
        f.write(json.dumps(fields) + "\n")
else:
    sys.exit("unexpected call")
'''


def load():
    spec = importlib.util.spec_from_file_location("release_tags", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout.strip()


def commit(repo: Path, subject: str, version: str | None = None, extra: str = ""):
    if version:
        (repo / "pyproject.toml").write_text(f'[project]\nversion = "{version}"\n')
        (repo / "gnclab").mkdir(exist_ok=True)
        (repo / "gnclab" / "__init__.py").write_text(f'__version__ = "{version}"\n')
        (repo / "CHANGELOG.md").write_text(CHANGELOG.format(new=version))
    (repo / "work.txt").write_text(subject + extra)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", subject)
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def world(tmp_path, monkeypatch):
    origin = tmp_path / "origin.git"
    repo = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    for k, v in {"user.name": "t", "user.email": "t@example.invalid",
                 "commit.gpgsign": "false"}.items():
        git(repo, "config", k, v)
    git(repo, "remote", "add", "origin", str(origin))

    bindir = tmp_path / "bin"
    bindir.mkdir()
    fake = bindir / "gh"
    fake.write_text(f"#!{sys.executable}\n{FAKE_GH}")
    fake.chmod(0o755)
    log = tmp_path / "gh.log"
    releases = tmp_path / "releases.txt"
    monkeypatch.setenv("PATH", f"{bindir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("FAKE_GH_LOG", str(log))
    monkeypatch.setenv("FAKE_GH_ORIGIN", str(origin))
    monkeypatch.setenv("FAKE_GH_RELEASES", str(releases))
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.chdir(repo)

    class World:
        pass

    w = World()
    w.repo, w.origin, w.log, w.releases = repo, origin, log, releases
    w.push = lambda: git(repo, "push", "-q", "origin", "main")
    w.tags = lambda: dict(
        reversed(line.split()) for line in
        git(repo, "ls-remote", "--tags", "origin").splitlines())
    w.calls = lambda: ([json.loads(x) for x in log.read_text().splitlines()]
                       if log.exists() else [])
    w.created = lambda: [json.loads(x) for x in
                         Path(str(releases) + ".json").read_text().splitlines()]
    return w


def history(w):
    """main: 0.1.0 start, a fix, release 0.2.0, a feat, release 0.3.0, docs."""
    commit(w.repo, "chore: start", "0.1.0")
    commit(w.repo, "fix: a bug (#2)")
    r2 = commit(w.repo, "chore(release): 0.2.0 (#3)", "0.2.0")
    commit(w.repo, "feat: a thing (#4)")
    r3 = commit(w.repo, "chore(release): 0.3.0 (#5)", "0.3.0")
    commit(w.repo, "docs: words (#6)")
    w.push()
    return r2, r3


def test_tags_and_releases_every_release_commit(world):
    r2, r3 = history(world)
    rt = load()
    assert rt.main(["--repo", "o/r"]) == 0
    assert world.tags() == {"refs/tags/v0.2.0": r2, "refs/tags/v0.3.0": r3}
    made = world.created()
    assert [m["tag_name"] for m in made] == ["v0.2.0", "v0.3.0"]
    assert [m["make_latest"] for m in made] == ["false", "true"]
    # Release text = the version's CHANGELOG section on HEAD.
    assert made[1]["body"].strip() == "### Fixed\n\n- Entry for 0.3.0."


def test_second_run_changes_nothing(world):
    history(world)
    rt = load()
    assert rt.main(["--repo", "o/r"]) == 0
    before = len(world.calls())
    assert rt.main(["--repo", "o/r"]) == 0
    writes = [c for c in world.calls()[before:] if "POST" in c]
    assert writes == []


def test_dry_run_writes_nothing(world, capsys):
    history(world)
    assert load().main(["--dry-run", "--repo", "o/r"]) == 0
    assert world.tags() == {}
    assert [c for c in world.calls() if "POST" in c] == []
    assert "v0.3.0: would create tag" in capsys.readouterr().out


def test_existing_tag_on_other_commit_is_not_moved(world, capsys):
    r2, r3 = history(world)
    git(world.repo, "push", "-q", "origin", f"{r2}:refs/tags/v0.3.0")
    assert load().main(["--repo", "o/r"]) == 1
    assert world.tags()["refs/tags/v0.3.0"] == r2
    assert [m["tag_name"] for m in world.created()] == ["v0.2.0"]
    assert "v0.3.0 points to" in capsys.readouterr().out


def test_refused_tag_is_created_through_the_release(world, monkeypatch, capsys):
    r2, r3 = history(world)
    monkeypatch.setenv("FAKE_GH_REFUSE", "v0.2.0")
    assert load().main(["--repo", "o/r"]) == 0
    assert world.tags() == {"refs/tags/v0.2.0": r2, "refs/tags/v0.3.0": r3}
    made = world.created()
    assert [m["tag_name"] for m in made] == ["v0.2.0", "v0.3.0"]
    assert made[0]["target_commitish"] == r2
    assert "v0.2.0: created tag on" in capsys.readouterr().out


def test_refused_tag_does_not_stop_the_others(world, monkeypatch, capsys):
    r2, r3 = history(world)
    monkeypatch.setenv("FAKE_GH_REFUSE", "v0.2.0")
    monkeypatch.setenv("FAKE_GH_REFUSE_RELEASE_TAG", "v0.2.0")
    assert load().main(["--repo", "o/r"]) == 1
    assert world.tags() == {"refs/tags/v0.3.0": r3}
    assert [m["tag_name"] for m in world.created()] == ["v0.3.0"]
    out = capsys.readouterr().out
    assert "v0.2.0: gh api repos/o/r/releases failed" in out
    assert "Resource not accessible by integration" in out


def test_release_subject_without_version_bump_is_not_tagged(world, capsys):
    commit(world.repo, "chore: start", "0.1.0")
    commit(world.repo, "chore(release): 0.2.0 (#3)")   # forgot the bump
    world.push()
    assert load().main(["--repo", "o/r"]) == 1
    assert world.tags() == {}
    assert "not tagged" in capsys.readouterr().out


def test_version_bump_without_release_subject_is_reported(world, capsys):
    # 2026-12-19: a feature PR also set 0.22.0; its squash subject was
    # "feat(...)", so nothing was tagged and the release workflow's
    # android-app job failed with a bare "Not Found".
    r2, r3 = history(world)
    commit(world.repo, "feat: worked examples (#147)", "0.4.0")
    world.push()
    assert load().main(["--repo", "o/r"]) == 1
    assert world.tags() == {"refs/tags/v0.2.0": r2, "refs/tags/v0.3.0": r3}
    out = capsys.readouterr().out
    assert "version 0.4.0" in out and "'chore(release): 0.4.0'" in out


def test_released_head_version_is_not_reported(world, capsys):
    history(world)
    assert load().main(["--repo", "o/r"]) == 0
    assert "PROBLEM" not in capsys.readouterr().out


def test_only_first_parent_history_counts(world):
    commit(world.repo, "chore: start", "0.1.0")
    git(world.repo, "checkout", "-q", "-b", "side")
    commit(world.repo, "chore(release): 0.9.0 (#9)", "0.9.0")
    git(world.repo, "checkout", "-q", "main")
    commit(world.repo, "fix: other (#10)")
    git(world.repo, "merge", "-q", "--no-ff", "-X", "ours", "-m", "merge side", "side")
    world.push()
    commits, problems = load().release_commits()
    assert commits == [] and problems == []


def test_changelog_section():
    rt = load()
    text = textwrap.dedent("""\
        # Changelog

        ## [0.10.1] - 2026-12-11

        ### Fixed

        - b

        ## [0.10.0] - 2026-12-11

        ### Added

        - a

        [0.10.0]: https://example.invalid/0.10.0
        """)
    assert rt.changelog_section(text, "0.10.1") == "### Fixed\n\n- b"
    assert rt.changelog_section(text, "0.10.0") == "### Added\n\n- a"
    assert rt.changelog_section(text, "0.1.0") is None


def test_workflow_is_pinned_and_least_privilege():
    wf = (SCRIPT.parents[1] / "workflows" / "release.yml").read_text()
    for line in wf.splitlines():
        if "uses:" in line:
            if line.split("uses:", 1)[1].strip().startswith("./"):
                continue  # a workflow of this repository, pinned by the commit itself
            ref = line.split("@", 1)[1].split()[0]
            assert len(ref) == 40, f"action not pinned to a commit SHA: {line}"
    top = wf.split("jobs:", 1)[0]
    assert "permissions:\n  contents: read" in top
    assert "github.ref == 'refs/heads/main'" in wf


def test_android_app_workflow_attaches_the_apk_to_releases():
    wfs = SCRIPT.parents[1] / "workflows"
    wf = (wfs / "android-app.yml").read_text()
    assert "uses:" not in wf  # gh only: nothing to pin
    top = wf.split("jobs:", 1)[0]
    assert "permissions:\n  contents: read" in top
    assert "github.ref == 'refs/heads/main'" in wf
    assert "APP_REPO: 0h3xn4/gnclab-lectures" in wf
    assert "ASSET: ADCS-Academy.apk" in wf
    assert "secrets." not in wf  # the app repository is public: no token
    release = (wfs / "release.yml").read_text()
    job = release.split("\n  android-app:\n", 1)[1]
    assert "uses: ./.github/workflows/android-app.yml" in job
    assert "tag: ${{ needs.desktop-version.outputs.tag }}" in job

