"""Local Git worktree navigation hints. No project code is executed."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import posixpath
import re
import stat
import subprocess
import sys
import tempfile

VERSION = 2
JS = (".ts", ".tsx", ".js", ".jsx", ".mts", ".mjs", ".cts", ".cjs")
SOURCE = JS + (".kt", ".kts", ".java", ".swift", ".py", ".go", ".rs", ".cs",
               ".rb", ".php", ".vue", ".svelte", ".dart", ".prisma", ".proto", ".sql")
MARKERS = {"SKILL.md", "package.json", "pnpm-lock.yaml", "yarn.lock", "package-lock.json",
           "bun.lock", "tsconfig.json", "gradlew", "Makefile", "pom.xml",
           "Cargo.toml", "pyproject.toml", "go.mod", "AGENTS.md", "README.md"}
SKIP = {"node_modules", "vendor", "dist", "coverage", "build", ".gradle", ".git",
        ".venv", ".next", "target", "__pycache__", ".ssh", "secrets"}
IMPORT = re.compile(r"""(?:\bfrom\s+|\bimport\s*\(?\s*|\brequire\s*\(\s*)['"]((?:\.{1,2}/|@/)[\w./-]+)['"]""")
TEST = re.compile(r"(?:^|/)(?:tests?|__tests__|\w*Test)/|\.(?:spec|test)\.|Test\.\w+$|(?:^|/)test_|_test\.")


def git(*args):
    return subprocess.check_output(["git", *args])


def classify(path):
    if SKIP.intersection(path.parts) or any(p.startswith(".env") for p in path.parts):
        return None
    if path.name in MARKERS:
        return "guide" if path.suffix == ".md" else "config"
    if path.suffix == ".md" and path.parts[0] in ("docs", "doc"):
        return "guide"
    if path.suffix in SOURCE:
        return "test" if TEST.search(str(path)) else "source"
    return None


def read_metadata(path, name, size):
    if size > 512 * 1024 or not (name.endswith(JS) or path.name == "package.json"):
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.name == "package.json":
        try:
            doc = json.loads(text)
        except ValueError:
            return []
        scripts = doc.get("scripts") if isinstance(doc, dict) else None
        return sorted(k for k in scripts if re.fullmatch(r"[\w:.-]{1,100}", k)) if isinstance(scripts, dict) else []
    refs = set()
    for spec in IMPORT.findall(text):
        target = "src/" + spec[2:] if spec.startswith("@/") else posixpath.join(posixpath.dirname(name), spec)
        target = posixpath.normpath(target)
        if not target.startswith("../"):
            refs.add(target)
    return sorted(refs)


def load(cache):
    if cache.is_symlink():
        return {}
    try:
        data = json.loads(cache.read_bytes())
        if isinstance(data, dict) and data.get("version") == VERSION and isinstance(data.get("files"), dict):
            return data["files"]
    except (OSError, ValueError):
        pass
    return {}


def save(cache, files):
    fd, name = tempfile.mkstemp(dir=cache.parent)
    try:
        with os.fdopen(fd, "w") as out:
            json.dump({"version": VERSION, "files": files}, out, separators=(",", ":"))
        os.replace(name, cache)
    finally:
        Path(name).unlink(missing_ok=True)


def refresh(root, cache, rebuild):
    old = {} if rebuild else load(cache)
    files = {}
    changed = skipped = 0
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    safe_dirs = {root: True}
    for raw in sorted(set(names.split(b"\0")) - {b""}):
        name = os.fsdecode(raw)
        rel = Path(name)
        kind = classify(rel)
        if not kind:
            continue
        path = root / rel
        try:
            if path.parent not in safe_dirs:
                safe_dirs[path.parent] = path.parent.resolve() == path.parent
            if not safe_dirs[path.parent]:
                continue
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode):
                continue
            sig = [info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns]
            item = old.get(name)
            if not (isinstance(item, list) and len(item) == 3 and item[:2] == [sig, kind]
                    and isinstance(item[2], list) and all(isinstance(x, str) for x in item[2])):
                item = [sig, kind, read_metadata(path, name, info.st_size)]
                changed += 1
            files[name] = item
        except FileNotFoundError:
            continue
        except (OSError, RuntimeError):
            skipped += 1
    stored = True
    if rebuild or files != old or not cache.exists():
        try:
            save(cache, files)
        except OSError:
            stored = False
    return files, dict(indexed=len(files), updated=changed, removed=len(old.keys()-files.keys()),
                       skipped=skipped, persisted=stored)


def resolve(target, files):
    if target in files:
        return target
    base = target.removesuffix(".js")
    for prefix in (base, base + "/index"):
        for ext in JS:
            if prefix + ext in files:
                return prefix + ext


def query(files, term, limit):
    if not term:
        groups = Counter("/".join(name.split("/")[:2]) for name, row in files.items()
                         if row[1] in ("source", "test") and "/" in name)
        return dict(areas=groups.most_common(limit),
                    guides=sorted((n for n, row in files.items() if row[1] == "guide" and
                                   (Path(n).name in MARKERS or re.search("arquitetura|architecture|conventions", n))),
                                  key=lambda n: (n.count("/"), len(n), n))[:limit],
                    manifests=[n for n in files if Path(n).name in MARKERS and not n.endswith(".md")][:limit],
                    scripts=files.get("package.json", [None, None, []])[2][:50])
    words = re.findall(r"\w+", term.casefold().replace("_", " "))
    matches = [term] if term in files else [
        n for n in files if words and all(w in n.casefold() for w in words)
    ]
    matches.sort(key=lambda n: (n != term, term.casefold() not in Path(n).name.casefold(), len(n), n))
    selected = [n for n in matches if files[n][1] == "source"][:limit]
    hints = {n for n in matches if files[n][1] == "source"}
    deps, users, tests = set(), set(), set()
    for n, (_, kind, refs) in files.items():
        if kind not in ("test", "source"):
            continue
        for ref in refs:
            dep = resolve(ref, files)
            if dep and n in selected:
                deps.add(dep)
            if dep in hints:
                (tests if kind == "test" else users).add(n)
    result = dict(matches=len(matches), sources=selected, imports=sorted(deps)[:limit],
                  consumers=sorted(users-hints)[:limit], direct_tests=sorted(tests)[:limit])
    for kind in ("guide", "test", "config"):
        result[kind + "s"] = [n for n in matches if files[n][1] == kind][:limit]
    if term in files and Path(term).name == "package.json":
        result["scripts"] = files[term][2][:50]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("term", nargs="?", default="")
    mode.add_argument("--impact", metavar="BASE", help="Rank tests against a Git revision")
    parser.add_argument("--limit", type=int, choices=range(1, 31), default=6, metavar="1..30")
    parser.add_argument("--rebuild", action="store_true")
    args = parser.parse_args()
    root = Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n"))).resolve()
    os.chdir(root)
    cache = Path(os.fsdecode(git("rev-parse", "--absolute-git-dir").rstrip(b"\n"))) / "workflow-kit-index.json"
    files, stats = refresh(root, cache, args.rebuild)
    if args.impact is not None:
        sys.dont_write_bytecode = True
        from impact import changed_methods, prioritize, scope
        commit, changed = scope(git, args.impact)
        result = prioritize(files, changed, JS, resolve, args.limit,
                            lambda name, read: changed_methods(git, commit, name, read))
        if stats["skipped"]:
            result["warnings"].append("incomplete_index")
        result["base"] = commit
    else:
        result = query(files, args.term, args.limit)
    print(json.dumps(dict(refresh=stats, **result), ensure_ascii=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError):
        sys.exit("Unable to inspect Git worktree. Check the working directory and permissions.")
