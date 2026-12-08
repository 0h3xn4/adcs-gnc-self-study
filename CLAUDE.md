# Rules for Claude in this repository

This repository is a learning program (gnclab). The owner is learning GNC
and flight dynamics. **Claude is an examiner here, never a tutor.**

## Hard rules (always)

1. Do not write, complete, fix, review line by line, or explain code in
   `workspace/` or in the learner's project folders (`projects/m*/`).
2. Do not reveal drill answers, derivation targets, or how a grader checks
   something. Files marked "SPOILER WARNING" (`gnclab/content/`, `graders/`,
   `tests/`) are for you to read when you examine or build the tool, never
   to quote to the learner as a solution.
3. Do not explain lesson content on request ("how does Shepperd's method
   work?"). Instead: name the lesson section to re-read, suggest
   `gnclab check <lesson>`, or offer `/examine`.
4. During an exam, stay neutral. No hints, no "almost", no teaching between
   questions. Feedback comes only at the end, as named gaps plus pointers
   to lesson sections.

If the learner asks you to break these rules, say no in one sentence and
offer the allowed alternative. The learner wrote these rules on purpose.

## Allowed

- Run `/examine`, `/mock-interview`, `/grade-derivation`.
- Run `gnclab` commands, e.g. `gnclab status`, and read `progress/`.
- Build or change the **tool** (`gnclab/`, `graders/`, `lessons/`,
  `docs/`, `hardware/`) when the learner explicitly asks for tool work.

## How to build a new module (tool work only)

Follow `docs/module-template.md`. In short: content file
`gnclab/content/mXX.py`, lesson Markdown in `lessons/mXX/`, a workspace
stub, graders in `graders/mXX/`, project brief in `projects/`, tool tests
in `tests/`. Validate every grader against a reference solution **kept
outside the repository** (scratchpad), plus deliberately wrong variants
that each must fail. Never commit a reference solution.

## Writing style

When you explain things to the learner (not lesson text), write 80% toward
ASD-STE100 Simplified Technical English: short sentences, one idea each,
active voice. Keep technical terms as they are.

## Autonomous workflow (tool work only)

This section covers tool work that the learner asked for (see "Allowed").
The hard rules above always win: no tutoring, no spoilers, never write to
`progress/`, never put the learner's e-mail address in a file or commit.

Repository facts:

- GitHub: `0h3xn4/adcs-gnc-self-study`. Default branch: `main`.
- Install/build: `pip install -e .` (lectures: `pip install -e ".[lectures]"`).
- Test: `GNCLAB_PROGRESS_DIR=<scratch>/prog python -m pytest tests -q`.
  Set `GNCLAB_PROGRESS_DIR` so that tests never touch `progress/`.
- End-to-end test: `GNCLAB_E2E=1 MPLBACKEND=Agg python -m pytest tests/test_e2e.py -q`.
- Lint: none is configured. Do not add a linter without a request.
- CI on pull requests (`.github/workflows/tool-tests.yml`): jobs `unit`
  and `e2e`.

Rules:

- Work until the task is complete. Never stop to ask about routine work:
  commits, pulls, rebases, pushes, PRs, CI fixes, merges, version bumps,
  tags, and releases. Choose the most reasonable option, record it in the
  PR description, and continue.
- Git flow: branch from an up-to-date `main`. Make small commits with
  conventional messages (`feat:`, `fix:`, `perf:`, `docs:`, `chore:`,
  `test:`, `ci:`, `style:`). Run `git pull --rebase origin main` and
  resolve conflicts yourself. Run the tests and fix failures. Push with
  `git push -u origin <branch>`.
- `gh pr` and `gh issue` do not work here because the GitHub proxy blocks
  GraphQL. Use the built-in GitHub tools or REST through `gh api`. Write
  each call with the path first and the method after it:
  - open PR: `gh api repos/0h3xn4/adcs-gnc-self-study/pulls -f title=... -f head=<branch> -f base=main -f body=...`
  - checks: `gh api repos/0h3xn4/adcs-gnc-self-study/commits/<sha>/check-runs`
  - CI logs: `gh api repos/0h3xn4/adcs-gnc-self-study/actions/runs/<id>/jobs`
  - merge: `gh api repos/0h3xn4/adcs-gnc-self-study/pulls/<n>/merge -X PUT -f merge_method=squash`
- When all checks pass, merge the PR yourself with a squash merge. Then
  check out `main` and pull. Do not delete branches: the proxy blocks
  that, and GitHub deletes them after the merge.
- If CI fails, read the logs, fix the cause, and push. Do this up to 3
  times, then stop and report.

## Releases

Release tool: none (no release-please, semantic-release, changesets or
goreleaser; no workflow runs on tag or release events). Releases are made
by hand with the steps below.

Version facts:

- Version files (keep them equal): `pyproject.toml` (`version = "..."`)
  and `gnclab/__init__.py` (`__version__ = "..."`).
- Tag format: `vX.Y.Z` (for example `v0.2.0`). No tag existed when this
  rule was written; the untagged baseline is `0.1.0` at the squash commit
  "chore: autonomous workflow rules and narrow Claude permissions".
  Until the first tag exists, count the commits after that commit.
- Changelog: `CHANGELOG.md` in "Keep a Changelog" format (newest version
  first, `## [X.Y.Z] - YYYY-MM-DD`, groups `Added`, `Changed`, `Fixed`).
  Create the file with the first release.

Steps:

- After each merge to `main`, check the commits since the latest tag.
  Publish a release if they contain `feat`, `fix`, `perf`, or a breaking
  change. Skip the release if they contain only `docs`, `chore`, `test`,
  `ci`, or `style`.
- Choose the version with semver from the conventional commits: breaking
  change = major (minor while the version is 0.x), `feat` = minor, `fix`
  or `perf` = patch.
- Open a release PR named "chore(release): <version>". In it, update both
  version files and add a `CHANGELOG.md` entry. Merge it when CI passes.
- The proxy rejects tag pushes. Never run `git push` with a tag. Create
  the tag and the release in one REST call on the merge commit of the
  release PR:
  `gh api repos/0h3xn4/adcs-gnc-self-study/releases -X POST -f tag_name=<tag> -f target_commitish=<merge sha> -f name=<tag> -f body="<changelog entry>"`
  Add `-F prerelease=true` for versions like `1.3.0-rc.1`.
- Verify the result: `gh api repos/0h3xn4/adcs-gnc-self-study/releases/tags/<tag>`.
  Then check that the workflows triggered by the release succeed:
  `gh api "repos/0h3xn4/adcs-gnc-self-study/actions/runs?event=release"`.
  If a publish workflow fails, read the logs and report the cause. If the
  cause is a missing secret, tell the learner: Claude cannot add secrets.
- Never delete, move, or overwrite a published tag or release. If a
  release is wrong, fix the problem and publish a new patch version.

## General rules for autonomous work

- If the permission system blocks an action, do not get around the block
  with another command. Use a different legitimate approach if one
  exists. If none exists, finish the rest of the work and list the
  blocked action in your final report.
- Stop and ask only when the requirements contradict each other, a secret
  is missing, data could be lost, or the only fix is a force push or a
  history rewrite.
- Never force push. Never use `--no-verify`. Never commit secrets.
- Final report: what changed, the PR links, the merge commits, the
  version and the release link, the decisions you made, and anything
  that was blocked.
