"""Prioritize a first batch of JS/TS tests. Never execute project code."""
from collections import Counter, defaultdict, deque
import os
from pathlib import Path
import re

SUITE = re.compile(r"(?:\.(?:spec|test)\.[cm]?[jt]sx?$|(?:^|/)__tests__/)")
NOISE = {"tests", "test", "unit", "integration", "index", "spec", "src", "application",
         "domain", "infrastructure", "service", "services", "case", "core", "base", "data"}


def scope(git, base):
    commit = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip().decode()
    changes = git("diff", "--no-ext-diff", "--no-renames", "--name-only", "-z", commit, "--")
    new = git("ls-files", "--others", "--exclude-standard", "-z")
    return commit, {os.fsdecode(n) for n in (changes + new).split(b"\0") if n}


def category(name):
    parts = name.lower().split("/")
    if "e2e" in parts or ".e2e." in name.lower() or ".e2e-" in name.lower():
        return "e2e"
    if "integration" in parts or ".integration." in name.lower():
        return "integration"
    return "unit" if "unit" in parts else "unclassified"


def words(name):
    return set(re.findall("[a-z0-9]{4,}", name.lower())) - NOISE


METHOD = re.compile(
    r"^(?:export |default |abstract |public |protected |private |static |override |async |function )*"
    r"([a-zA-Z_$][\w$]{3,})\s*\("
)
IDENTIFIER = re.compile(r"[A-Za-z_$][\w$]*")


def changed_methods(git, commit, name, read):
    """Lexical hints for directly referenced files. Never infer coverage from these."""
    diff = git("diff", "--no-ext-diff", "--no-textconv", "--unified=0", commit, "--",
               ":(literal)" + name).decode(errors="replace")
    hunks = re.findall(r"^@@ -[0-9,]+ \+(\d+)(?:,(\d+))? @@", diff, re.M)
    if not hunks:
        return set()
    methods = set()
    lines = read(name).splitlines()
    for start, count in hunks:
        start = max(0, int(start) - 1)
        for line in lines[start:start + int(count or 1)]:
            if len(line) - len(line.lstrip()) > 2:
                continue
            match = METHOD.match(line.strip())
            if match:
                methods.add(match[1])
        for i in range(min(start, len(lines) - 1), -1, -1):
            line = lines[i]
            if not line.strip() or len(line) - len(line.lstrip()) > 2:
                continue
            match = METHOD.match(line.strip())
            if match:
                methods.add(match[1])
            break
    return methods - {"constructor", "super", "catch", "switch", "return", "while"}


def prioritize(files, changed, extensions, resolve, limit, method_hints=None):
    reverse = defaultdict(set)
    suites = set()
    warnings = set()
    for name, (_, _, refs) in files.items():
        if not name.endswith(extensions):
            continue
        if SUITE.search(name):
            suites.add(name)
        for ref in refs:
            target = resolve(ref, files)
            if target:
                reverse[target].add(name)

    sources = []
    for name in sorted(changed):
        if name not in files:
            warnings.add("deleted_or_unindexed")
        elif files[name][1] == "guide":
            continue
        elif not name.endswith(extensions) or re.search(r"(?:^|[./])(?:config|setup|setupTests|d)\.", name):
            warnings.add("configuration_or_unsupported")
        elif name not in suites:
            sources.append(name)
            if files[name][0][1] > 512 * 1024:
                warnings.add("oversized_source")

    hits = defaultdict(dict)
    reach = Counter()
    for origin in sources:
        queue = deque([(origin, 0)])
        seen = {origin}
        while queue:
            current, distance = queue.popleft()
            for user in reverse[current] - seen:
                seen.add(user)
                if user in suites:
                    hits[user][origin] = distance + 1
                    reach[origin] += 1
                queue.append((user, distance + 1))

    missing = sorted(set(sources) - reach.keys())
    if missing:
        warnings.add("sources_without_import_path")
    if any(n > limit for n in reach.values()):
        warnings.add("shared_dependency")
    if len(sources) > 40 and method_hints:
        warnings.add("method_hints_skipped_large_diff")
        method_hints = None
    groups = defaultdict(list)
    names = {}

    def read(name):
        path = Path(name)
        if path.is_symlink() or path.resolve() != path.absolute() or path.stat().st_size > 512 * 1024:
            return ""
        return path.read_text(encoding="utf-8", errors="replace")

    origin_words = {n: words(n) for n in sources}
    for test in suites:
        paths = hits[test]
        modified = test in changed
        if not modified and not paths:
            continue
        direct = [n for n, depth in paths.items() if depth == 1]
        mentions = 0
        if method_hints and direct:
            try:
                for n in direct:
                    if n not in names:
                        names[n] = method_hints(n, read)
                identifiers = set(IDENTIFIER.findall(read(test)))
                mentions = len(identifiers.intersection(set().union(*(names[n] for n in direct))))
            except (OSError, RuntimeError):
                warnings.add("method_hints_unavailable")
        tokens = words(test)
        # Discount shared imports and long paths through barrel files.
        weight = sum(1 / (reach[n] * depth ** 2) for n, depth in paths.items())
        overlap = max((len(tokens & origin_words[n]) for n in paths), default=0)
        reason = "changed" if modified else "direct" if 1 in paths.values() else "transitive"
        nearest = sorted(paths, key=lambda n: (paths[n], reach[n], n))
        row = dict(path=test, reason=reason, distance=0 if modified else paths[nearest[0]],
                   origins=len(paths), method_mentions=mentions, examples=nearest[:2])
        rank = (not modified, reason != "direct", -mentions, -overlap, -weight, test)
        groups[category(test)].append((rank, row))

    batches = {}
    for key, rows in sorted(groups.items()):
        ordered = [r for _, r in sorted(rows)]
        size = max(limit, sum(r["reason"] == "changed" for r in ordered))
        batches[key] = dict(candidates=len(rows), first=ordered[:size], deferred=max(0, len(rows)-size))
    if not groups:
        warnings.add("no_candidates")
    return dict(changed_count=len(changed), changed_sources=len(sources), warnings=sorted(warnings),
                unmapped_count=len(missing), unmapped_examples=missing[:limit], batches=batches)
