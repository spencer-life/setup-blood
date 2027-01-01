#!/usr/bin/env python3
"""Stage, validate and activate Blood in an isolated, user-owned prefix."""

import argparse
import hashlib
import json
import os
import platform
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCK = HERE / "blood-lock.json"
OFFICIAL = ("rg", "fd", "du", "jq", "awk")
LOCAL = "sed sort wc diff bat sd fzf tokei ps hyperfine".split()
PROFILES = ("tools", "ready", "agent")
APPS = (
    "blood blood-dev blood-tools bgrep bfd bdu bjq bawk bsed bsort bwc bdiff "
    "bbat blood-sd bfzf blood-loc bpm bbench bcsv bhash bmd bproto bsqlite bterm btoml"
).split()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def prefix(profile):
    files = [LOCK, HERE / "build-suite.sh", HERE / "compat.sh", Path(__file__)]
    revision = hashlib.sha256("".join(map(digest, files)).encode()).hexdigest()[:16]
    base = Path.home() / ".local/share/setup-blood"
    require(not any(c in str(base) for c in ":\r\n"), "Unsupported HOME")
    return base / f"{revision}-{profile}"


def private(path):
    st = path.lstat()
    require(
        stat.S_ISDIR(st.st_mode)
        and st.st_uid == os.getuid()
        and stat.S_IMODE(st.st_mode) == 0o700,
        f"Expected private directory: {path}",
    )


def download(folder, offline=None):
    for name, lock in json.loads(LOCK.read_text()).items():
        path = folder / name
        if offline is not None:
            shutil.copyfile(offline / name, path)
        else:
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--proto",
                    "=https",
                    "--proto-redir",
                    "=https",
                    "--max-time",
                    "600",
                    "--retry",
                    "2",
                    "-o",
                    path,
                    lock["url"],
                ],
                check=True,
            )
        require(digest(path) == lock["sha256"], f"Checksum failed for {name}")


def original(name, search):
    for directory in search.split(os.pathsep):
        if not directory or not os.path.isabs(directory):
            continue
        path = Path(directory) / name
        if not path.is_file() or not os.access(path, os.X_OK):
            continue
        with path.open("rb") as f:
            head = f.read(256)
        if b"# blood-tools-shim" in head or b"# Local Blood compatibility shim" in head:
            continue
        return path
    return None


def configure(stage, root, profile, search):
    shims = stage / "shims"
    shims.mkdir(mode=0o700)
    if profile == "tools":
        return
    candidates = list(OFFICIAL) + LOCAL if profile == "agent" else list(OFFICIAL[:2])
    names = [name for name in candidates if original(name, search)]
    missing = sorted(set(candidates) - set(names))
    if missing:
        print("No original, skipping shim:", ", ".join(missing), file=sys.stderr)
    official = [name for name in names if name in OFFICIAL]
    if official:
        subprocess.run(
            [stage / "bin/blood-tools", "shim", *official, "--dir", shims],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        for name in official:
            path = shims / name
            # The generated script embeds its final PATH exclusion.
            quoted = shlex.quote(str(root / "shims"))
            rows = path.read_text().splitlines(keepends=True)
            indices = [i for i, line in enumerate(rows) if line.startswith("shim_dir=")]
            require(len(indices) == 1, "Unexpected upstream shim format")
            rows[indices[0]] = f"shim_dir={quoted}\n"
            path.write_text("".join(rows))
    for name in set(names).intersection(LOCAL):
        shutil.copyfile(HERE / "compat.sh", shims / name)
        (shims / name).chmod(0o700)


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        if path == root / "manifest.json":
            continue
        st = path.lstat()
        key = str(path.relative_to(root))
        require(st.st_uid == os.getuid(), f"Foreign owner: {key}")
        if path.is_symlink():
            require(
                path.resolve(strict=True).is_relative_to(root.resolve()),
                f"Escaping link: {key}",
            )
            result[key] = "link:" + os.readlink(path)
        else:
            require(not (st.st_mode & 0o022), f"Writable by others: {key}")
            if path.is_dir():
                continue
            require(path.is_file(), f"Special file: {key}")
            result[key] = str(stat.S_IMODE(st.st_mode)) + ":" + digest(path)
    return result


def validate(root):
    private(root)
    manifest = root / "manifest.json"
    require(not manifest.is_symlink() and manifest.is_file(), "Missing manifest")
    require(json.loads(manifest.read_text()) == inventory(root), "Installation drift")
    for app in APPS:
        path = root / "bin" / app
        require(path.is_file() and os.access(path, os.X_OK), f"Missing {app}")


def variables(root):
    return {
        "BLOOD_SHIM_DIR": str(root / "shims"),
        "BLOOD_SHIM_LOG": str(root.parent / (root.name + ".log")),
        "BGREP_NO_CACHE": "1",
        "BLOOD_CALLS": "off",
    }


def dirs(root):
    return [str(root / "shims"), str(root / "bin")]


def active_path(root):
    return os.pathsep.join([*dirs(root), os.environ["PATH"]])


def smoke(root, full):
    env = dict(os.environ, **variables(root), PATH=active_path(root))
    env.pop("BLOOD_SHIM_OFF", None)
    for name in APPS + [p.name for p in (root / "shims").iterdir()]:
        expected = root / ("bin" if name in APPS else "shims") / name
        require(shutil.which(name, path=env["PATH"]) == str(expected), f"PATH: {name}")
    with tempfile.TemporaryDirectory() as temp:

        def call(*args, data=b"", code=0, off=False):
            proc = subprocess.run(
                args,
                input=data,
                cwd=temp,
                timeout=40,
                env=dict(env, BLOOD_SHIM_OFF="1" if off else "0"),
                capture_output=True,
            )
            require(proc.returncode == code, f"{args[0]} failed: {proc.stderr[:250]!r}")
            return proc.stdout

        status = json.loads(call("blood-tools", "status", "--json"))
        names = sorted(p.name for p in (root / "shims").iterdir())
        for entry in status["tools"]:
            require(
                entry["installed"] and entry["shimmed"] == (entry["standard"] in names),
                "Official shim status mismatch",
            )
        print(f"{len(APPS) - 1} apps + compiler. Routes: {', '.join(names) or 'none'}")
        if not full:
            return

        def expect(condition, name):
            require(condition, f"Unexpected result from {name}")

        for app in APPS:
            call(app, "--help")
        d = Path(temp)
        (d / "hello.py").write_text("print(42)\n")
        (d / "other").write_text("other\n")
        expect(call("bgrep", "42", "hello.py") == b"print(42)\n", "bgrep")
        expect(b"hello.py" in call("bfd", "hello", "."), "bfd")
        expect(b"hello.py" in call("bdu", "-sk", "hello.py"), "bdu")
        expect(call("bjq", "-r", ".ok", data=b'{"ok":1}') == b"1\n", "bjq")
        expect(call("bawk", "-e", "BEGIN {print 42}") == b"42\n", "bawk")
        expect(call("bsed", "-n", "2p", data=b"a\nb\n") == b"b\n", "bsed")
        expect(call("bsort", "-u", data=b"b\na\nb\n") == b"a\nb\n", "bsort")
        expect(call("bwc", "-l", data=b"x\n") == b"1\n", "bwc")
        call("bdiff", "-q", "hello.py", "other", code=1)
        expect(call("bbat", "-pp", "hello.py") == b"print(42)\n", "bbat")
        expect(call("blood-sd", "-F", "x", "y", data=b"x") == b"y", "blood-sd")
        expect(call("bfzf", "--no-sort", "--filter=x", data=b"x\n") == b"x\n", "bfzf")
        expect(b"Python" in call("blood-loc", "."), "blood-loc")
        expect(json.loads(call("bpm", "--json", "--once")), "bpm")
        call("bbench", "-w", "0", "-r", "2", "/bin/true")
        expect(call("bcsv", "count", data=b"a,b\nx,y\n") == b"1\t2\n", "bcsv")
        expect(
            call("bhash", "--sha256", "other").startswith(digest(d / "other").encode()),
            "bhash",
        )
        expect(b"<p>hi</p>" in call("bmd", "--html", data=b"hi"), "bmd")
        expect(json.loads(call("btoml", data=b"x=1\n")) == {"x": 1}, "btoml")
        expect(call("bsqlite", ":memory:", "select 6*7;") == b"42\n", "bsqlite")
        (d / "x.proto").write_text('syntax = "proto3"; package demo; message X {}\n')
        for mode in ("generate", "check"):
            call("bproto", mode, "--out", "gen", "--proto-path", ".", "x.proto")
        call(
            "bterm",
            "--demo",
            "--config",
            str(d / "term.toml"),
            "--screenshot",
            str(d / "out.png"),
            "--cols",
            "55",
            "--rows",
            "12",
        )
        expect((d / "out.png").read_bytes().startswith(b"\x89PNG"), "bterm")
        call(
            "blood-dev",
            "strobe",
            "--cmd-a",
            "/bin/true",
            "--cmd-b",
            "/bin/true",
            "--runs",
            "1",
            "--json",
        )
        call("blood", "--version")
        for name in names:
            exe = original(name, env["PATH"])
            require(exe, f"{name} fallback is no longer installed")
            flag = ["-W", "version"] if name == "awk" else ["--version"]
            expect(
                call(name, *flag, off=True) == call(exe, *flag, off=True),
                name + " bypass",
            )
        if "rg" in names:
            call("rg", "missing", "hello.py", code=1)
        if "fd" in names:
            expect(b"hello.py" in call("fd", "hello", "."), "fd")
        expect(
            call("sh", "-c", "command -v blood-tools").decode().strip()
            == str(root / "bin/blood-tools"),
            "noninteractive PATH",
        )


def install(root, profile, archives):
    require(
        platform.system() == "Linux" and platform.machine() == "x86_64",
        "Only Linux x86-64 is supported",
    )
    root.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    private(root.parent)
    if root.exists() or root.is_symlink():
        validate(root)
        return
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        stage = Path(tmp)
        download(stage, archives)
        subprocess.run(
            ["sh", HERE / "build-suite.sh"],
            cwd=stage,
            check=True,
            env=dict(os.environ, BLOOD_SHIM_OFF="1"),
            stdout=sys.stderr,
        )
        product = stage / "product"
        product.chmod(0o700)
        configure(product, root, profile, os.environ["PATH"])
        (product / "manifest.json").write_text(json.dumps(inventory(product)))
        validate(product)
        smoke(product, True)
        product.rename(root)


def activate(root, github):
    if github:
        with Path(os.environ["GITHUB_PATH"]).open("a") as out:
            for directory in reversed(dirs(root)):
                print(directory, file=out)
        with Path(os.environ["GITHUB_ENV"]).open("a") as out:
            for k, v in variables(root).items():
                print(f"{k}={v}", file=out)
    else:
        print("export PATH=" + shlex.quote(os.pathsep.join(dirs(root))) + ':"$PATH"')
        for k, v in variables(root).items():
            print(f"export {k}={shlex.quote(v)}")


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("setup", "doctor", "verify", "env"))
    parser.add_argument("--profile", choices=PROFILES, default="agent")
    parser.add_argument("--archives", type=Path)
    parser.add_argument("--github", action="store_true")
    args = parser.parse_args()
    root = prefix(args.profile)
    if args.command == "setup":
        install(root, args.profile, args.archives)
    else:
        validate(root)
    if args.command == "env":
        activate(root, False)
        return
    smoke(root, args.command == "verify")
    if args.github:
        activate(root, True)
    print("Installation:", root)
    if args.command == "doctor":
        for name in ("blood-tools", *(p.name for p in (root / "shims").iterdir())):
            expected = root / ("bin" if name == "blood-tools" else "shims") / name
            require(
                shutil.which(name) == str(expected), f"Activate this prefix for {name}"
            )
        require(os.getenv("BLOOD_SHIM_OFF") != "1", "BLOOD_SHIM_OFF=1 bypasses shims")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"setup-blood: {exc}")
