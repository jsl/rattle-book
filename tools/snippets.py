#!/usr/bin/env python3
"""Check the book's code snippets against Rattle, and label them in the built site.

Every ```rust and ```antt block in src/ carries a tag after its language, for example
```rust,compiles or ```antt,quoted=rattle/logic/README.md. The tags are:

  compiles      `rattle build --unproved` accepts it. A `fn main() {}` is added if the
                snippet has none. Checks typing, linearity and borrows, not proofs.
  refused       `rattle build --unproved` rejects it, as the text says it should.
  quoted=PATH   it is copied from PATH in Rattle's repository at the pinned commit. Each
                run of lines between elision lines (`...`, `…`, `// ...`) must appear there,
                in order (whitespace is normalized).
  abridged=PATH every line appears in PATH, in order, but lines between them (bodies,
                comments) may be left out without an elision mark, a line may elide its
                middle with `…`, and a trailing `// note` may be the book's own.
  rust          (on a ```rust block) Rust code shown for comparison; not compiled.
  excerpt       not checked: an adapted fragment, a signature without its body, or
                pseudo-code. The site says so.

Usage:
  tools/snippets.py check [--rattle-repo DIR] [--rattle BIN] [--no-compile] [FILE...]
  tools/snippets.py preprocess      (called by mdBook; see book.toml)

RATTLE_COMMIT names the commit the book describes. `check` refuses a Rattle checkout at a
different commit.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "src")
PIN = open(os.path.join(HERE, "RATTLE_COMMIT")).read().strip()
CHECKED_LANGS = {"rust", "antt"}
FENCE = re.compile(r"^(?P<indent>[ \t]*)```(?P<info>[^\n`]*)$", re.M)
# A line that stands for omitted source: `...`, `…`, `// ...`, `// … the gap method`, or
# `-- (imports omitted)`.
ELISION = re.compile(r"^\s*(?:(?://|--)?\s*(?:\.\.\.|…|⋮)(?:\s.*)?|(?://|--)\s*\(.*\bomitted\b.*\))\s*$")
LIBS = [
    ("core", "core"), ("os", "os,core"), ("access", "access,core,os"),
    ("heap", "heap,core,access,os"), ("global", "global,core"),
    ("alloc", "alloc,core,global"), ("std", "std,core,access,alloc,global,heap,os"),
]


def blocks(text):
    """Yield (start, end, indent, lang, tags, body) for each fenced block."""
    pos = 0
    while True:
        m = FENCE.search(text, pos)
        if not m:
            return
        close = re.compile(r"^" + re.escape(m.group("indent")) + r"```\s*$", re.M).search(text, m.end())
        if not close:
            return
        info = m.group("info").strip()
        lang, _, rest = info.partition(",")
        tags = [t.strip() for t in rest.split(",") if t.strip()] if rest else []
        body = text[m.end() + 1:close.start()]
        yield m.start(), close.end(), m.group("indent"), lang.strip(), tags, body
        pos = close.end()


def dedent(body, indent):
    return "\n".join(l[len(indent):] if l.startswith(indent) else l for l in body.split("\n"))


def norm(line):
    return " ".join(line.split())


def check_quoted(body, path, repo):
    full = os.path.join(repo, path)
    if not os.path.isfile(full):
        return f"no such file in Rattle at {PIN}: {path}"
    have = [norm(l) for l in open(full, encoding="utf-8", errors="replace").read().split("\n")]
    have = [l for l in have if l]
    chunks, cur = [], []
    for line in body.split("\n"):
        if ELISION.match(line):
            if cur:
                chunks.append(cur)
            cur = []
        elif norm(line):
            cur.append(norm(line))
    if cur:
        chunks.append(cur)
    at = 0
    for chunk in chunks:
        n = len(chunk)
        found = next((i for i in range(at, len(have) - n + 1) if have[i:i + n] == chunk), None)
        if found is None:
            return f"not found in {path} (from line: {chunk[0][:70]!r})"
        at = found + n
    return None


COMMENT = re.compile(r"^(--|///?|//!|\*)\s?")
INLINE_ELISION = re.compile(r"\s*(?:/\*\s*(?:\.\.\.|…)\s*\*/|\.\.\.|…)\s*")
TRAILING_NOTE = re.compile(r"\s+//\s.*$")


def line_matches(want, have):
    """Does a quoted line `want` stand for the source line `have`?"""
    if want == have or want == COMMENT.sub("", have):
        return True
    for cand in (want, TRAILING_NOTE.sub("", want)):
        if cand in (have, COMMENT.sub("", have)):
            return True
        parts = [p for p in INLINE_ELISION.split(cand) if p]
        if len(parts) > 1 or (parts and parts[0] != cand):
            at = 0
            for p in parts:
                at = have.find(p, at)
                if at < 0:
                    break
                at += len(p)
            else:
                return True
        if parts and parts[0] != cand and len(parts[0]) >= 10 and have.startswith(parts[0]):
            return True  # the elided rest of the line runs onto later source lines
        if len(cand) >= 20 and cand in have:
            return True
    return False


def check_abridged(body, path, repo):
    full = os.path.join(repo, path)
    if not os.path.isfile(full):
        return f"no such file in Rattle at {PIN}: {path}"
    have = [norm(l) for l in open(full, encoding="utf-8", errors="replace").read().split("\n")]
    at = 0
    for line in body.split("\n"):
        if ELISION.match(line) or not norm(line):
            continue
        want = norm(line)
        while at < len(have) and not line_matches(want, have[at]):
            at += 1
        if at == len(have):
            return f"line not found in order in {path}: {want[:70]!r}"
        at += 1
    return None


def compile_snippet(body, rattle, repo):
    lib = os.path.join(repo, "rattle", "library")
    src = body if re.search(r"\bfn\s+main\s*\(", body) else body + "\n\nfn main() {}\n"
    with tempfile.TemporaryDirectory(dir=os.environ.get("SNIPPET_TMP")) as d:
        root = os.path.join(d, "snippet.rt")
        open(root, "w").write(src)
        args = [rattle, "build", "--unproved", "--crate-name", "snippet", "--output", os.path.join(d, "out"),
                "--library-crates", ",".join(n for n, _ in LIBS)]
        for name, deps in LIBS:
            first, *rest = deps.split(",")
            args.append(f"{name}=" + ",".join([os.path.join(lib, first, "src", "lib.rt")] + rest))
        args.append(f"snippet={root},core,std")
        p = subprocess.run(args, capture_output=True, text=True, timeout=300)
        out = (p.stdout + p.stderr).replace(d, "<snippet>")
        ok = p.returncode == 0 and not re.search(r"^found \d+ errors?", out, re.M)
        return ok, out


def check(argv):
    import argparse
    ap = argparse.ArgumentParser(prog="snippets.py check")
    ap.add_argument("--rattle-repo", default=os.environ.get("RATTLE_REPO"))
    ap.add_argument("--rattle", default=os.environ.get("RATTLE"))
    ap.add_argument("--no-compile", action="store_true")
    ap.add_argument("--verbose", "-v", action="store_true")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    if not a.rattle_repo:
        sys.exit("give --rattle-repo (or set RATTLE_REPO) to a checkout of Rattle at " + PIN)
    head = subprocess.run(["git", "-C", a.rattle_repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if not head.startswith(PIN):
        sys.exit(f"Rattle checkout {a.rattle_repo} is at {head[:12] or '?'}, but the book pins {PIN}")
    rattle = a.rattle or os.path.join(a.rattle_repo, "rattle", "build", "rattle")
    compile_ok = not a.no_compile and os.access(rattle, os.X_OK)
    files = a.files or sorted(os.path.join(SRC, f) for f in os.listdir(SRC) if f.endswith(".md"))
    counts, failures = {}, []
    for f in files:
        text = open(f).read()
        for start, _, indent, lang, tags, body in blocks(text):
            if lang not in CHECKED_LANGS:
                continue
            line = text.count("\n", 0, start) + 1
            where = f"{os.path.relpath(f, HERE)}:{line}"
            body = dedent(body, indent)
            kind = tags[0].split("=")[0] if tags else "untagged"
            counts[kind] = counts.get(kind, 0) + 1
            err = None
            if kind == "untagged":
                err = "no tag (compiles, refused, quoted=PATH, abridged=PATH, rust or excerpt)"
            elif kind == "quoted":
                err = check_quoted(body, tags[0].split("=", 1)[1], a.rattle_repo)
            elif kind == "abridged":
                err = check_abridged(body, tags[0].split("=", 1)[1], a.rattle_repo)
            elif kind in ("compiles", "refused"):
                if lang != "rust":
                    err = f"{kind} applies only to rust blocks"
                elif not compile_ok:
                    counts["not compiled (--no-compile or no rattle binary)"] = counts.get("not compiled (--no-compile or no rattle binary)", 0) + 1
                    continue
                else:
                    ok, out = compile_snippet(body, rattle, a.rattle_repo)
                    if ok != (kind == "compiles"):
                        err = ("expected to compile, but was refused:\n" if ok is False else
                               "expected to be refused, but compiled:\n") + "\n".join(out.strip().split("\n")[:12])
                    elif a.verbose and kind == "refused":
                        print(f"{where}: refused as expected: {out.strip().splitlines()[0] if out.strip() else ''}")
            elif kind not in ("excerpt", "rust"):
                err = f"unknown tag {tags[0]!r}"
            if err:
                failures.append(f"{where} [{lang},{','.join(tags)}]: {err}")
    for fail in failures:
        print("FAIL", fail)
    print("snippets:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), f"| failures {len(failures)}")
    sys.exit(1 if failures else 0)


LABELS = {
    "compiles": "Checked: compiles with <code>rattle build --unproved</code>",
    "refused": "Checked: the compiler refuses this, as intended",
    "quoted": "Checked: quoted from <code>{}</code>",
    "abridged": "Checked: abridged from <code>{}</code> (its lines appear there in order; omissions and added comments allowed)",
    "rust": "Rust, not Rattle: shown for comparison, not compiled here",
    "excerpt": "Excerpt: not compiled on its own",
}


def label_content(text):
    out, pos = [], 0
    for start, end, indent, lang, tags, body in blocks(text):
        if not tags:
            continue
        kind, _, arg = tags[0].partition("=")
        label = LABELS.get(kind, "").format(arg)
        head = text[start:end].split("\n", 1)
        out.append(text[pos:start])
        if label and lang in CHECKED_LANGS:
            out.append(f'{indent}<div class="snippet-tag">{label}</div>\n\n')
        out.append(f"{indent}```{lang}\n{head[1] if len(head) > 1 else ''}")
        pos = end
    out.append(text[pos:])
    return "".join(out)


def preprocess():
    if len(sys.argv) > 2 and sys.argv[2] == "supports":
        sys.exit(0)
    context, book = json.load(sys.stdin)

    def walk(items):
        for item in items:
            ch = item.get("Chapter") if isinstance(item, dict) else None
            if ch:
                ch["content"] = label_content(ch["content"])
                walk(ch.get("sub_items", []))
    walk(book.get("items", book.get("sections", [])))
    json.dump(book, sys.stdout)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "preprocess":
        preprocess()
    elif cmd == "supports":
        sys.exit(0)
    else:
        check(sys.argv[2:] if cmd == "check" else sys.argv[1:])
