#!/usr/bin/env python3
"""Scan verified PR history and integration, or explicitly scan all Git refs."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import NamedTuple

SHA = re.compile(r"[0-9a-f]{40}")
REPOSITORY = re.compile(r"[\w.-]+/[\w.-]+")


class PullRequestBounds(NamedTuple):
    base: str
    head: str
    integration: str
    merge_base: str


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=root, text=True, stderr=subprocess.PIPE
    ).strip()


def pull_request_bounds(root: Path, environ: Mapping[str, str]) -> PullRequestBounds:
    """Verify immutable event SHAs against the fetched target and checked-out merge."""
    if environ.get("GITHUB_EVENT_NAME") != "pull_request":
        raise ValueError("PR secret scanning requires a pull_request event")
    if git(root, "rev-parse", "--is-shallow-repository") != "false":
        raise ValueError("PR secret scanning requires complete, non-shallow history")
    event_path = environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        raise ValueError("missing pull request event file")
    event = json.loads(Path(event_path).read_text())
    try:
        number = event["number"]
        pr = event["pull_request"]
        base, head = pr["base"]["sha"], pr["head"]["sha"]
        branch = pr["base"]["ref"]
        base_repo = pr["base"]["repo"]["full_name"]
        head_repo = pr["head"]["repo"]["full_name"]
    except (KeyError, TypeError) as exc:
        raise ValueError("incomplete pull request bounds") from exc
    integration = environ.get("GITHUB_SHA", "")
    if any(
        not isinstance(sha, str) or not SHA.fullmatch(sha)
        for sha in (base, head, integration)
    ):
        raise ValueError("invalid pull request commit SHA")
    if (
        type(number) is not int
        or number < 1
        or environ.get("GITHUB_REF") != f"refs/pull/{number}/merge"
        or not isinstance(branch, str)
        or not branch
        or any(
            not isinstance(repo, str) or not REPOSITORY.fullmatch(repo)
            for repo in (base_repo, head_repo)
        )
        or base_repo.casefold() != environ.get("GITHUB_REPOSITORY", "").casefold()
    ):
        raise ValueError("invalid pull request repository or integration ref")
    git(root, "check-ref-format", f"refs/heads/{branch}")
    target = git(
        root,
        "rev-parse",
        "--verify",
        "--end-of-options",
        f"refs/remotes/origin/{branch}^{{commit}}",
    )
    if target != base:
        raise ValueError(
            "pull request target moved; require a fresh event and checkout"
        )
    for sha in (base, head, integration):
        if git(root, "cat-file", "-t", sha) != "commit":
            raise ValueError("pull request bound is not a commit")
    if git(root, "rev-parse", "HEAD") != integration:
        raise ValueError("checkout does not match the event integration commit")
    parents = git(root, "show", "-s", "--format=%P", integration).split()
    if parents != [base, head]:
        raise ValueError("integration parents do not match the event base and head")
    merge_bases = git(root, "merge-base", "--all", base, head).split()
    if len(merge_bases) != 1 or not SHA.fullmatch(merge_bases[0]):
        raise ValueError("pull request requires one verified merge base")
    if int(git(root, "rev-list", "--count", f"{base}..{head}")) < 1:
        raise ValueError("pull request introduces no commits")
    return PullRequestBounds(base, head, integration, merge_bases[0])


def scan_secrets(root: Path, *, pull_request: bool = False) -> None:
    bounds = pull_request_bounds(root, os.environ) if pull_request else None
    ranges = (
        [
            f"--full-history --diff-merges=first-parent {bounds.base}..{bounds.head}",
            f"--max-count=1 --diff-merges=first-parent {bounds.integration}",
        ]
        if bounds
        else ["--full-history --all --diff-merges=first-parent"]
    )
    for options in ranges:
        subprocess.run(
            [
                "gitleaks",
                "git",
                "--redact",
                "--no-banner",
                "--verbose",
                f"--log-opts={options}",
                ".",
            ],
            cwd=root,
            check=True,
        )
    if bounds and pull_request_bounds(root, os.environ) != bounds:
        raise ValueError("pull request bounds changed during secret scanning")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pull-request", action="store_true")
    args = parser.parse_args()
    try:
        scan_secrets(Path.cwd(), pull_request=args.pull_request)
    except subprocess.CalledProcessError as exc:
        print(
            f"secret scan failed: {exc.cmd[0]} exited {exc.returncode}", file=sys.stderr
        )
        return exc.returncode or 1
    except (OSError, ValueError) as exc:
        print(f"secret scan failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
