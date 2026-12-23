"""Run explicitly independent, non-interactive checks and report local timings."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
from time_check import run


def fingerprint(paths, commands):
    digest = hashlib.sha256()

    def add(value):
        digest.update(json.dumps(value, sort_keys=True).encode() + b"\0")

    env = dict(os.environ)
    # Codex assigns a fresh transport ID to every shell invocation.
    env.pop("CODEX_TOOL_CALL_ID", None)
    add([str(Path.cwd()), sys.version, platform.platform(), env, commands])
    for binary in sorted({cmd[0] for cmd in commands}):
        executable = shutil.which(binary)
        if not executable:
            return None
        paths = [*paths, Path(executable).resolve()]
    for root in paths:
        if not root.exists():
            return None
        pending = [root]
        while pending:
            path = pending.pop()
            if path.is_symlink():
                return None
            stat = path.stat()
            add([str(path.absolute()), stat.st_mode, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino])
            if path.is_dir():
                pending.extend(sorted(path.iterdir()))
            elif path.is_file():
                with path.open("rb") as src:
                    for chunk in iter(lambda: src.read(1048576), b""):
                        digest.update(chunk)
                add(stat.st_size)
            else:
                return None
    return digest.hexdigest()


def key(opts, commands):
    if not (opts.cache or opts.guard or opts.verify) or opts.fresh:
        return None
    try:
        return fingerprint(opts.input, commands)
    except OSError:
        return None


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", choices=[1, 2], type=int, default=1)
    parser.add_argument("--input", type=Path, action="append", default=[])
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--guard", type=Path, help="Write a new receipt only on stable success")
    modes.add_argument("--verify", type=Path, help="Compare a receipt without running commands")
    modes.add_argument("--cache", type=Path, help="Private task-local evidence file")
    parser.add_argument("--fresh", action="store_true", help="Ignore and invalidate previous evidence")
    parser.add_argument("checks", nargs=argparse.REMAINDER)
    opts = parser.parse_args(argv)
    if (opts.guard or opts.verify) and (not opts.input or opts.fresh):
        parser.error("guarded checks require --input and cannot use --fresh")
    if opts.cache and not opts.input:
        parser.error("--cache requires explicit --input paths")
    checks = {}
    if opts.checks[:1] != ["--"]:
        parser.error("expected -- label command [args] [::: label command ...]")
    group = []
    for arg in opts.checks[1:] + [":::"]:
        if arg != ":::":
            group.append(arg)
            continue
        if len(group) < 2 or not re.fullmatch(r"[A-Za-z0-9_-]+", group[0]) or group[0] in checks:
            parser.error("each check needs a unique simple label and a command")
        checks[group[0]] = group[1:]
        group = []
    return opts, checks


def main(argv):
    opts, checks = parse(argv)
    start = time.monotonic()
    commands = list(checks.values())
    receipt = opts.guard or opts.verify
    before = key(opts, commands)
    if receipt:
        if before is None:
            print("evidence=unavailable", file=sys.stderr)
            return 75
        expected = f"workflow-kit-guard-v1 {opts.jobs} {before}\n"
        if opts.verify:
            try:
                valid = (not receipt.is_symlink() and receipt.is_file()
                         and receipt.read_bytes() == expected.encode())
            except OSError:
                valid = False
            print("evidence=current" if valid else "evidence=stale_or_missing", file=sys.stderr)
            return 0 if valid else 75
        if receipt.exists() or receipt.is_symlink() or not receipt.parent.is_dir():
            raise SystemExit("Use a new receipt path in an existing private directory")
    cache = opts.cache
    if cache:
        if cache.is_symlink():
            raise SystemExit("Refusing a symlink cache")
        if cache.exists():
            data = cache.read_text()
            if not re.fullmatch(r"workflow-kit-v1 [0-9a-f]{64}\n", data):
                raise SystemExit("Expected a private workflow-kit evidence file")
            if before and data == f"workflow-kit-v1 {before}\n":
                print(f"reused={len(checks)} executed=0 wall_s={time.monotonic()-start:.3f}", file=sys.stderr)
                return 0
            cache.unlink()

    def timed(item):
        label, command = item
        then = time.monotonic()
        status = run(command)
        print(f"check={label} duration_s={time.monotonic()-then:.3f} exit={status}", file=sys.stderr)
        return status

    with ThreadPoolExecutor(max_workers=opts.jobs) as pool:
        results = list(pool.map(timed, checks.items()))
    status = next((code for code in results if code), 0)
    if opts.guard:
        if key(opts, commands) != before:
            print("evidence=stale", file=sys.stderr)
            status = status or 75
        elif not status:
            with os.fdopen(os.open(receipt, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as out:
                out.write(expected)
            print("evidence=stable", file=sys.stderr)
    if cache and before and not status and key(opts, commands) == before:
        with os.fdopen(
            os.open(cache, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w"
        ) as output:
            output.write(f"workflow-kit-v1 {before}\n")
    print(f"executed={len(results)} failed={sum(bool(r) for r in results)} "
          f"wall_s={time.monotonic()-start:.3f}", file=sys.stderr)
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
