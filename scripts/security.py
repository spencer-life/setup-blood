#!/usr/bin/env python3
"""Run the pinned workflow and secret audits for the current repository."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

if __package__:
    from .secret_scope import scan_secrets
else:
    from secret_scope import scan_secrets

PUBLIC_WORKFLOW = ".template/ci.public.yml"


def workflow_files(root: Path) -> list[str]:
    """Return all workflow YAML files plus the portable public caller."""
    directory = root / ".github/workflows"
    files = sorted(
        path.relative_to(root).as_posix()
        for path in directory.rglob("*")
        if path.is_file() and path.suffix.lower() in {".yml", ".yaml"}
    )
    public = root / PUBLIC_WORKFLOW
    if not public.is_file():
        raise FileNotFoundError(
            f"required public workflow is missing: {PUBLIC_WORKFLOW}"
        )
    return [*files, PUBLIC_WORKFLOW]


def run_security(
    root: Path,
    *,
    workflows: bool = True,
    secrets: bool = True,
    pull_request: bool = False,
) -> None:
    if workflows:
        files = workflow_files(root)
        pyflakes = shutil.which("pyflakes")
        if pyflakes is None:
            raise FileNotFoundError(
                "Pyflakes is required for inline Python coverage; "
                "run the repository security task through Mise"
            )
        commands = (
            ["actionlint", f"-pyflakes={pyflakes}", *files],
            ["zizmor", "--offline", "--no-progress", *files],
        )
        for command in commands:
            subprocess.run(command, cwd=root, check=True)
    if secrets:
        scan_secrets(root, pull_request=pull_request)
        for pattern in ("secret_scope_regression.py", "gitleaks_regression.py"):
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "unittest",
                    "discover",
                    "-s",
                    "tests",
                    "-p",
                    pattern,
                    "-v",
                ],
                cwd=root,
                check=True,
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    audit_mode = parser.add_mutually_exclusive_group()
    audit_mode.add_argument(
        "--workflows-only",
        action="store_true",
        help="run workflow audits without scanning Git history for secrets",
    )
    audit_mode.add_argument(
        "--secrets-only",
        action="store_true",
        help="scan Git history for secrets without running workflow audits",
    )
    parser.add_argument(
        "--pull-request",
        action="store_true",
        help="verify and scan every introduced PR commit and its integration result",
    )
    args = parser.parse_args()
    if args.pull_request and args.workflows_only:
        parser.error("--pull-request requires secret scanning")
    try:
        run_security(
            Path.cwd(),
            workflows=not args.secrets_only,
            secrets=not args.workflows_only,
            pull_request=args.pull_request,
        )
    except subprocess.CalledProcessError as exc:
        print(
            f"security check failed: {exc.cmd[0]} exited with {exc.returncode}",
            file=sys.stderr,
        )
        return exc.returncode or 1
    except (OSError, ValueError) as exc:
        print(f"security check failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
