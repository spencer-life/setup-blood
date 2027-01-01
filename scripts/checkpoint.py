"""Scan and publish an already reviewed commit to its private GitHub task branch."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

if __package__:
    from .secret_scope import SHA, git
else:
    from secret_scope import SHA, git


def github(path: str) -> dict:
    return json.loads(
        subprocess.check_output(
            ["gh", "api", "--hostname", "github.com", f"repos/{path}"],
            stderr=subprocess.PIPE,
        )
    )


def destination(root: Path) -> tuple[str, str]:
    metadata = json.loads((root / ".template/metadata.json").read_bytes())
    repo = "spencer-life/project-template"
    if metadata["initialized"]:
        repo = metadata["project"]
    if not isinstance(repo, str) or not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("expected a hosted project with canonical metadata")
    urls = {
        f"{prefix}{repo}{suffix}".lower()
        for prefix in (
            "https://github.com/",
            "git@github.com:",
            "ssh://git@github.com/",
        )
        for suffix in ("", ".git")
    }
    for options in ((), ("--push",)):
        url = git(root, "remote", "get-url", *options, "--all", "origin")
        if url.lower() not in urls:
            raise ValueError("origin must have one matching GitHub fetch and push URL")
    info = github(repo)
    if info["full_name"].lower() != repo.lower() or info["visibility"] != "private":
        raise ValueError("expected the authorized private GitHub repository")
    return repo, info["default_branch"]


def scan(root: Path, start: str, head: str) -> None:
    opts = f"--full-history --diff-merges=first-parent {start}..{head}"
    subprocess.run(
        ["gitleaks", "git", "--redact", "--no-banner", f"--log-opts={opts}", "."],
        cwd=root,
        check=True,
    )


def checkpoint(root: Path) -> None:
    branch = git(root, "branch", "--show-current")
    if "/" not in branch or branch.split("/")[0] in {"release", "prod", "deploy"}:
        raise ValueError("use a named task branch such as fix/issue")
    if git(root, "rev-parse", "--is-shallow-repository") != "false":
        raise ValueError("a complete checkout is required")
    repo, default = destination(root)
    if branch == default:
        raise ValueError("refusing to checkpoint the default branch")
    head = git(root, "rev-parse", "--verify", "HEAD")
    ref = f"refs/heads/{branch}"
    main = f"refs/heads/{default}"
    refs = git(root, "ls-remote", "--refs", "origin", main, ref)
    tips = {name: sha for sha, name in (line.split() for line in refs.splitlines())}
    previous = tips.get(ref)
    start = previous or tips[main]
    if not SHA.fullmatch(start) or not SHA.fullmatch(head):
        raise ValueError("invalid commit identity")
    endpoint = f"{repo}/branches/{quote(branch, safe='')}"
    if previous:
        remote = github(endpoint)
        if remote["protected"] or remote["commit"]["sha"] != previous:
            raise ValueError("protected or changed remote branch")
        git(root, "merge-base", "--is-ancestor", previous, head)
    else:
        git(root, "merge-base", start, head)
    if head != previous:
        if not git(root, "rev-list", "--max-count=1", f"{start}..{head}"):
            raise ValueError("no task commits to publish")
        scan(root, start, head)
        if (
            git(root, "rev-parse", "HEAD") != head
            or git(root, "branch", "--show-current") != branch
        ):
            raise ValueError("HEAD changed while scanning")
        git(
            root,
            "-c",
            "remote.origin.mirror=false",
            "push",
            "--no-follow-tags",
            "--recurse-submodules=no",
            "origin",
            f"{head}:{ref}",
        )
    if github(endpoint)["commit"]["sha"] != head:
        raise ValueError("GitHub readback differs from the selected commit")
    print(f"GitHub confirmed {repo} {branch} {head}")
    if git(root, "status", "--porcelain", "--untracked-files=all"):
        print("Uncommitted or untracked files remain outside this checkpoint.")
    print("Verify essential ignored assets and independent recovery separately.")


if __name__ == "__main__":
    try:
        checkpoint(Path.cwd())
    except subprocess.CalledProcessError as exc:
        print(
            f"Checkpoint unverified ({exc.cmd[0]} exited {exc.returncode}). "
            "Inspect local and remote state before retrying.",
            file=sys.stderr,
        )
        sys.exit(1)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(f"Checkpoint unverified: {exc}", file=sys.stderr)
        sys.exit(1)
