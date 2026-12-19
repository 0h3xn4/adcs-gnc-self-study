#!/usr/bin/env python3
"""Create the tag vX.Y.Z and a GitHub Release for each release commit on main.

Run by .github/workflows/release.yml. Standard library only.

A release commit is a commit on the first-parent history of the checked-out
branch (main) that

- has the subject "chore(release): X.Y.Z" (the squash merge of a release PR),
- sets ``version = "X.Y.Z"`` in pyproject.toml and ``__version__ = "X.Y.Z"``
  in gnclab/__init__.py, and
- changes the pyproject.toml version (its first parent has another one).

For each release commit, oldest first:

- If the tag vX.Y.Z does not exist on origin, create it on that commit.
  If GitHub refuses that (HTTP 403, which happens to the workflow token for
  some commits near a change to .github/workflows/), let the release API
  create the tag instead (tag_name + target_commitish), then check it.
- If the tag exists on another commit, leave it as it is (published tags are
  never moved) and report a problem.
- If no GitHub Release exists for the tag, create one. The text is the
  "## [X.Y.Z]" section of CHANGELOG.md on the checked-out commit, so lines
  that later docs PRs added to an old entry are included.

The script is idempotent: a second run changes nothing. It exits with 1 if a
problem was reported (after it has done all the other work).

Usage: release_tags.py [--dry-run] [--repo OWNER/NAME]
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile

SUBJECT = re.compile(r"^chore\(release\): (\d+\.\d+\.\d+)(?:\s|$)")
PYPROJECT_VERSION = re.compile(r'^version\s*=\s*"([^"]+)"', re.M)
INIT_VERSION = re.compile(r'^__version__\s*=\s*"([^"]+)"', re.M)


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True
    ).stdout


class GhError(Exception):
    """A ``gh`` call failed; the message holds its output."""


def gh(*args: str) -> str:
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode:
        out = " ".join((r.stdout + r.stderr).split())
        raise GhError(f"gh {' '.join(args[:2])} failed (exit {r.returncode}): {out}")
    return r.stdout


def file_at(sha: str, path: str) -> str | None:
    try:
        return git("show", f"{sha}:{path}")
    except subprocess.CalledProcessError:
        return None


def version_in(text: str | None, pattern: re.Pattern[str]) -> str | None:
    if text is None:
        return None
    m = pattern.search(text)
    return m.group(1) if m else None


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(p) for p in version.split("."))


def release_commits(ref: str = "HEAD") -> tuple[list[tuple[str, str]], list[str]]:
    """Return ([(version, sha), ...] oldest first, [problem, ...])."""
    found: list[tuple[str, str]] = []
    problems: list[str] = []
    log = git("log", "--first-parent", "--reverse", "--format=%H %P%x00%s", ref)
    for line in log.splitlines():
        shas, _, subject = line.partition("\x00")
        sha, *parents = shas.split()
        m = SUBJECT.match(subject)
        if not m:
            continue
        version = m.group(1)
        pyproject = version_in(file_at(sha, "pyproject.toml"), PYPROJECT_VERSION)
        init = version_in(file_at(sha, "gnclab/__init__.py"), INIT_VERSION)
        before = (
            version_in(file_at(parents[0], "pyproject.toml"), PYPROJECT_VERSION)
            if parents
            else None
        )
        if pyproject != version or init != version or before == version:
            problems.append(
                f"{sha[:7]} '{subject}': pyproject.toml has {pyproject}, "
                f"gnclab/__init__.py has {init}, parent had {before}; not tagged"
            )
            continue
        found.append((version, sha))
    seen: dict[str, str] = {}
    for version, sha in found:
        if version in seen:
            problems.append(
                f"version {version} has two release commits "
                f"({seen[version][:7]}, {sha[:7]}); only the first is tagged"
            )
        else:
            seen[version] = sha
    return [(v, s) for v, s in seen.items()], problems


def unreleased_head_version(commits: list[tuple[str, str]]) -> list[str]:
    """Report a version on HEAD that no release commit set.

    This happens when a release PR's squash merge loses its
    "chore(release): X.Y.Z" subject (e.g. a feature PR that also bumps the
    version). Nothing is tagged then, and the later jobs of the release
    workflow fail with a bare "Not Found" for the missing release.
    """
    version = version_in(file_at("HEAD", "pyproject.toml"), PYPROJECT_VERSION)
    if version is None or version in {v for v, _ in commits}:
        return []
    return [
        f"pyproject.toml on HEAD has version {version}, but no first-parent "
        f"commit with the subject 'chore(release): {version}' set it, so "
        f"v{version} gets no tag and no release. Keep that exact subject on "
        f"the squash merge of a release PR. To ship the change now, open a "
        f"release PR for the next patch version."
    ]


def changelog_section(text: str, version: str) -> str | None:
    """Return the body of "## [version]" in a Keep a Changelog file."""
    head = re.compile(rf"^## \[{re.escape(version)}\][^\n]*\n", re.M)
    m = head.search(text)
    if not m:
        return None
    rest = text[m.end():]
    nxt = re.search(r"^## \[", rest, re.M)
    body = rest[: nxt.start()] if nxt else rest
    # Drop link reference definitions ("[0.1.0]: https://...") at the end.
    body = re.sub(r"(?:^\[[^\]]+\]:\s*\S+\s*\n?)+\Z", "", body, flags=re.M)
    return body.strip() or None


def remote_tags() -> dict[str, str]:
    """Tag name -> commit SHA on origin (annotated tags are peeled)."""
    tags: dict[str, str] = {}
    for line in git("ls-remote", "--tags", "origin").splitlines():
        sha, ref = line.split()
        name = ref.removeprefix("refs/tags/")
        if name.endswith("^{}"):
            tags[name[:-3]] = sha
        else:
            tags.setdefault(name, sha)
    return tags


def release_tags(repo: str) -> set[str]:
    names: set[str] = set()
    page = 1
    while True:
        out = gh("api", f"repos/{repo}/releases?per_page=100&page={page}",
                 "--jq", ".[].tag_name")
        batch = out.split()
        names.update(batch)
        if len(batch) < 100:
            return names
        page += 1


def publish(repo: str, version: str, sha: str, tag: str, tags: dict[str, str],
            releases: set[str], changelog: str, latest: str | None,
            dry_run: bool, problems: list[str]) -> None:
    """Create the tag and the release of one version where missing."""
    do = "would create" if dry_run else "created"
    if tag in tags and tags[tag] != sha:
        problems.append(
            f"{tag} points to {tags[tag][:7]}, but the release commit is "
            f"{sha[:7]}; tag and release left as they are"
        )
        return
    tag_via_release = False
    if tag not in tags:
        if not dry_run:
            try:
                gh("api", f"repos/{repo}/git/refs", "-X", "POST",
                   "-f", f"ref=refs/tags/{tag}", "-f", f"sha={sha}")
            except GhError as e:
                if "HTTP 403" not in str(e) or tag in releases:
                    raise
                # GitHub refuses the workflow token some refs near a change
                # to .github/workflows/. The release API can still create the
                # tag (tag_name + target_commitish), so try that below.
                tag_via_release = True
                print(f"{tag}: tag refused ({e}); creating it with the release")
        if not tag_via_release:
            print(f"{tag}: {do} tag on {sha[:7]}")
    if tag in releases:
        print(f"{tag}: release exists")
        return
    notes = (changelog_section(changelog, version)
             or changelog_section(file_at(sha, "CHANGELOG.md") or "", version))
    if notes is None:
        notes = f"No CHANGELOG.md entry was found for {version}."
        problems.append(f"{tag}: no CHANGELOG.md section; release has a stub text")
    if not dry_run:
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                         encoding="utf-8") as f:
            f.write(notes + "\n")
        try:
            gh("api", f"repos/{repo}/releases", "-X", "POST",
               "-f", f"tag_name={tag}", "-f", f"target_commitish={sha}",
               "-f", f"name={tag}", "-F", f"body=@{f.name}",
               "-f", f"make_latest={'true' if version == latest else 'false'}")
        finally:
            os.unlink(f.name)
    print(f"{tag}: {do} release" + (" (latest)" if version == latest else ""))
    if tag_via_release:
        now = remote_tags().get(tag)
        if now != sha:
            problems.append(f"{tag}: the release created the tag on {now}, "
                            f"not on {sha[:7]}; check it by hand")
        else:
            print(f"{tag}: created tag on {sha[:7]} (through the release)")



def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true",
                    help="print what would be created; change nothing")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"),
                    help="OWNER/NAME (default: $GITHUB_REPOSITORY)")
    args = ap.parse_args(argv)
    if not args.repo:
        ap.error("--repo or GITHUB_REPOSITORY is required")

    commits, problems = release_commits()
    problems += unreleased_head_version(commits)
    if not commits:
        print("No release commits found.")
    changelog = file_at("HEAD", "CHANGELOG.md") or ""
    latest = max((v for v, _ in commits), key=version_key, default=None)
    tags = remote_tags()
    releases = release_tags(args.repo)

    for version, sha in commits:
        tag = f"v{version}"
        try:
            publish(args.repo, version, sha, tag, tags, releases, changelog,
                    latest, args.dry_run, problems)
        except GhError as e:
            # Report it and go on: one refused tag must not stop the others.
            problems.append(f"{tag}: {e}")

    for p in problems:
        print(f"::error::{p}" if os.environ.get("GITHUB_ACTIONS") else f"PROBLEM: {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
