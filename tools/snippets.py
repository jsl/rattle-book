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
  lesson=PATH   it is a run of whole lines from lessons/PATH in this repository, which
                tools/lessons.py proves or refuses with a released Rattle. A second tag, `try`,
                adds a link that opens the whole file in the AnTT playground. The file must
                stand alone, since the playground has no libraries. `try=STATUS` says what the
                playground answers (accepted, open or rejected); tools/playground.mjs checks it.
  excerpt       not checked: an adapted fragment, a signature without its body, or
                pseudo-code. The site says so.

Usage:
  tools/snippets.py check [--rattle-repo DIR] [--rattle BIN] [--no-compile] [FILE...]
  tools/snippets.py site DIR        (checks the playground links in a built site)
  tools/snippets.py preprocess      (called by mdBook; see book.toml)

Source fences say `rust` for Rattle too, so that editors color them. In the built site, blocks
of Rattle become `rattle`, for theme/rattle-highlight, and only real Rust (the `rust` tag) stays
`rust`.

RATTLE_PLAYGROUND sets another playground for the "Try this proof" links, to preview the book
with an unreleased one. Set it for `mdbook build -d DIR` and for `site DIR`, never for docs/.

RATTLE_COMMIT names the commit the chapters describe. `check` refuses a Rattle checkout at a
different commit.
"""
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from urllib.parse import quote, unquote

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


def check_lesson(body, path):
    full = os.path.join(HERE, "lessons", path)
    if not os.path.isfile(full):
        return f"no such file: lessons/{path}"
    have = open(full, encoding="utf-8").read().rstrip("\n").split("\n")
    want = body.rstrip("\n").split("\n")
    if not any(have[i:i + len(want)] == want for i in range(len(have) - len(want) + 1)):
        return f"not a run of lines of lessons/{path}"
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
                err = "no tag (compiles, refused, quoted=PATH, abridged=PATH, lesson=PATH, rust or excerpt)"
            elif kind == "quoted":
                err = check_quoted(body, tags[0].split("=", 1)[1], a.rattle_repo)
            elif kind == "abridged":
                err = check_abridged(body, tags[0].split("=", 1)[1], a.rattle_repo)
            elif kind == "lesson":
                err = check_lesson(body, tags[0].split("=", 1)[1])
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
    "lesson": "Checked: from <code>lessons/{}</code>",
    "rust": "Rust, not Rattle: shown for comparison, not compiled here",
    "excerpt": "Excerpt: not compiled on its own",
}


PUBLIC_PLAYGROUND = "https://rattleshed.dev/playground/"
PLAYGROUND = os.environ.get("RATTLE_PLAYGROUND") or PUBLIC_PLAYGROUND
URL_LIMIT = 8000
HEADING = re.compile(r"^#{1,6}[ \t]+(.+?)[ \t]*#*$", re.M)


def section(text, pos):
    """The id that mdBook gives the heading above POS, or "" if there's none that a link can use."""
    fences = [(start, end) for start, end, *_ in blocks(text)]
    seen, found = {}, ""
    for m in HEADING.finditer(text, 0, pos):
        if any(start <= m.start() < end for start, end in fences):
            continue
        title = re.sub(r"\[([^\]]*)\]\([^)]*\)|[*`]", lambda x: x[1] or "", m[1])
        slug = "".join("-" if c.isspace() else c.lower() for c in title if c.isalnum() or c in "_-" or c.isspace())
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        found = f"{slug}-{n}" if n else slug
    return found if re.fullmatch(r"[A-Za-z0-9_-]+", found) else ""


def try_link(path, origin):
    """A link that opens lessons/PATH in the playground, which links back to ORIGIN."""
    source = open(os.path.join(HERE, "lessons", path), encoding="utf-8").read()
    url = PLAYGROUND + "#proof=" + quote(source, safe="") + "&lesson=" + quote(origin, safe="")
    if len(url) >= URL_LIMIT:
        sys.exit(f"lessons/{path} is too long for a playground link ({len(url)} characters; it must be under {URL_LIMIT})")
    return f'<p class="try"><a href="{url}">Try this proof ▸</a></p>'


def label_content(text, page):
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
        shown = "rattle" if lang == "rust" and kind != "rust" else lang
        out.append(f"{indent}```{shown}\n{head[1] if len(head) > 1 else ''}")
        if kind == "lesson" and any(t.split("=")[0] == "try" for t in tags[1:]):
            anchor = section(text, start)
            out.append(f"\n\n{indent}{try_link(arg, page + (anchor and chr(35) + anchor))}\n")
        pos = end
    out.append(text[pos:])
    return "".join(out)


def check_site(directory):
    """Check that each playground link holds its proof whole and leads back to its section."""
    with open(os.path.join(directory, "index.html"), encoding="utf-8") as home:
        if 'property="og:image" content="https://proofsallthewaydown.com/proofs-card.png"' not in home.read():
            raise ValueError("missing book preview image metadata")
    with open(os.path.join(directory, "proofs-card.png"), "rb") as image:
        if image.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError("invalid book preview image")
    count, bad = 0, []
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".html"):
            continue
        page = open(os.path.join(directory, name), encoding="utf-8").read()
        if PLAYGROUND == PUBLIC_PLAYGROUND and (m := re.search(r"[\w.-]+\.ts\.net\b|\blocalhost:\d+", page)):
            bad.append(f"{name}: has the private address {m[0]}")
        for m in re.finditer(r'<p class="try"><a href="([^"]*)"', page):
            count += 1
            url = html.unescape(m[1])
            if not (parts := re.fullmatch(re.escape(PLAYGROUND) + r"#proof=([^&]*)&lesson=([^&]*)", url)):
                bad.append(f"{name}: not a link to {PLAYGROUND}: {url[:60]}")
                continue
            if len(url) >= URL_LIMIT:
                bad.append(f"{name}: a link has {len(url)} characters")
            proof, (back, _, anchor) = unquote(parts[1]), unquote(parts[2]).partition("#")
            files = re.findall(r"from <code>lessons/([^<]+)</code>", page[:m.start()])
            if not files or proof != open(os.path.join(HERE, "lessons", files[-1]), encoding="utf-8").read():
                bad.append(f"{name}: a link's proof isn't the file named above it")
            if name != "print.html" and back != name:
                bad.append(f"{name}: a link leads back to {back}")
            target = os.path.join(directory, back)
            if not anchor or not os.path.isfile(target) or f'id="{anchor}"' not in open(target, encoding="utf-8").read():
                bad.append(f"{name}: a link leads back to a missing section, {back}#{anchor}")
    for b in bad:
        print("FAIL", b)
    print(f"playground links {count} | failures {len(bad)}")
    sys.exit(1 if bad else 0)


def preprocess():
    if len(sys.argv) > 2 and sys.argv[2] == "supports":
        sys.exit(0)
    context, book = json.load(sys.stdin)

    def walk(items):
        for item in items:
            ch = item.get("Chapter") if isinstance(item, dict) else None
            if ch:
                page = re.sub(r"\.md$", ".html", ch.get("path") or "")
                ch["content"] = label_content(ch["content"], page)
                walk(ch.get("sub_items", []))
    walk(book.get("items", book.get("sections", [])))
    json.dump(book, sys.stdout)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "preprocess":
        preprocess()
    elif cmd == "supports":
        sys.exit(0)
    elif cmd == "site":
        check_site(sys.argv[2])
    else:
        check(sys.argv[2:] if cmd == "check" else sys.argv[1:])
