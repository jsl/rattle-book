#!/usr/bin/env python3
"""Make the EPUB and PDF downloads from the built site, so that they can't differ from it.

Usage: tools/ebook.py SITE OUT [--chrome BIN] [--cover FILE.svg] [--fonts DIR]

SITE is what `mdbook build` wrote. The pages, their order and their titles come from
src/SUMMARY.md, and their text from SITE. Solutions, which the site folds away, are shown
open, since many e-readers can't unfold them. Links between pages work inside the book.

The EPUB needs only Python. The PDF is printed by Chromium (--chrome, or $CHROME), and is
left out without it. Give it `chrome-headless-shell`: the full browser can hang here. DIR may hold body.woff2, body-italic.woff2, heading.woff2 and code.woff2 to embed.
"""
import argparse
import datetime
import html
import os
import re
import subprocess
import sys
import tempfile
import uuid
import zipfile
from html.parser import HTMLParser
from urllib.parse import urljoin

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_URL = "https://proofsallthewaydown.com/"
TITLE = "Proofs All the Way Down"
SKIP = {"cover", "download"}  # pages that only make sense on the site
VOID = {"br", "hr", "img", "input", "col", "wbr"}
DROP = {"script", "style", "button", "noscript"}
XML_TAGS = {"svg", "path", "g", "rect", "circle", "line", "text", "title", "polyline", "polygon"}

CSS = """
body { font-family: Body, Georgia, serif; line-height: 1.5; margin: 0 4%; overflow-wrap: anywhere; }
h1, h2, h3, h4 { font-family: Heading, Georgia, serif; line-height: 1.2; font-weight: 600; page-break-after: avoid; break-after: avoid; }
h1 { font-size: 1.8em; margin: 1.5em 0 .8em; }
h2 { font-size: 1.35em; margin-top: 1.8em; }
h3 { font-size: 1.12em; margin-top: 1.4em; }
h1 a, h2 a, h3 a, h4 a { color: inherit; text-decoration: none; }
a { color: #175740; }
code, pre { font-family: Code, "DejaVu Sans Mono", monospace; }
code { font-size: .88em; overflow-wrap: anywhere; }
pre { white-space: pre-wrap; overflow-wrap: anywhere; font-size: .82em; line-height: 1.45; padding: .7em .9em; background: #f3f5ec; border-left: 3px solid #175740; }
pre code { font-size: 1em; }
blockquote { margin: 1em 0; padding: 0 1em; border-left: 3px solid #d9ddd1; color: #35493f; }
table { border-collapse: collapse; width: 100%; font-size: .88em; }
th, td { text-align: left; vertical-align: top; border-bottom: 1px solid #d9ddd1; padding: .35em .5em; overflow-wrap: anywhere; }
.snippet-tag, .pin, .license { font-size: .78em; color: #56675e; }
.snippet-tag { page-break-after: avoid; break-after: avoid; }
.solution { margin: 1em 0; padding-left: 1em; border-left: 3px solid #cb662e; }
.part { text-align: center; margin-top: 30%; font-size: 2em; }
.cover { text-align: center; margin: 0; padding: 0; }
.cover svg { max-width: 100%; max-height: 98vh; }
nav ol { list-style: none; padding-left: 0; }
nav li { margin: .35em 0; }
nav li.toc-part { margin-top: 1.2em; font-weight: 600; }
"""
COLUMNS = 81  # of code, across a printed page at the size in PRINT_CSS
PRINT_CSS = """
@page { size: 170mm 240mm; margin: 18mm 16mm 20mm; @bottom-center { content: counter(page); font: 9pt Georgia, serif; color: #56675e; } }
@page cover { margin: 0; @bottom-center { content: none; } }
html { font-size: 9.8pt; } body { margin: 0; }
section.page { break-before: page; } .cover { page: cover; background: #143f32; height: 239.5mm; overflow: hidden; break-after: page; }
.cover svg { display: block; width: 100%; height: 100%; max-height: none; }
pre { font-size: .74em; }
/* If anything is wider than the page, Chromium shrinks the whole book to fit it. */
section.page { overflow: clip; }
p, li { orphans: 2; widows: 2; } tr, img, figure { break-inside: avoid; }
"""


def summary():
    """Yield ("part", title) and ("page", title, name) in the book's order."""
    for line in open(os.path.join(HERE, "src", "SUMMARY.md"), encoding="utf-8"):
        if m := re.match(r"\s*(?:- )?\[(.+)\]\((\S+)\.md\)\s*$", line):
            if m[2] not in SKIP:
                yield "page", m[1], m[2]
        elif (m := re.match(r"# (.+)", line)) and m[1].strip() != "Summary":
            yield "part", m[1].strip()


class Page(HTMLParser):
    """Copy a page's <main> as XHTML, keeping its text and dropping what only a browser uses."""

    def __init__(self, name, names, link, ident):
        super().__init__(convert_charrefs=True)
        self.name, self.names, self.link, self.ident = name, names, link, ident
        self.out, self.stack, self.depth, self.skip, self.ids = [], [], 0, [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.depth = 1
            return
        if not self.depth:
            return
        if self.skip or tag in DROP:
            if tag not in VOID:
                self.skip.append(tag)
            return
        if tag == "details":
            tag, a = "div", {"class": "solution"}
        elif tag == "summary":
            tag, a = "p", {}
        elif tag == "main":
            tag = "div"
        keep = {}
        for k, v in a.items():
            if tag not in XML_TAGS and k not in ("id", "class", "href", "src", "alt", "colspan", "rowspan", "start", "lang"):
                continue
            keep[k] = v or ""
        if "id" in keep:
            keep["id"] = self.ident(self.name, keep["id"])
            if keep["id"] in self.ids:
                del keep["id"]
            else:
                self.ids.add(keep["id"])
        if "href" in keep:
            keep["href"] = self.resolve(keep["href"])
        if tag == "img":
            keep.setdefault("alt", "")
        text = "".join(f' {k}="{html.escape(v)}"' for k, v in keep.items())
        self.out.append(f"<{tag}{text}{'/' if tag in VOID else ''}>")
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if not self.depth or tag in VOID:
            return
        if self.skip:
            if tag in self.skip:
                while self.skip.pop() != tag:
                    pass
            return
        if tag == "main":
            while self.stack:
                self.out.append(f"</{self.stack.pop()}>")
            self.depth = 0
            return
        tag = {"details": "div", "summary": "p"}.get(tag, tag)
        if tag in self.stack:
            while (top := self.stack.pop()) != tag:
                self.out.append(f"</{top}>")
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if self.depth and not self.skip:
            self.out.append(html.escape(data, quote=False))

    def resolve(self, href):
        if re.match(r"[a-z]+:", href):
            return href
        path, _, anchor = href.partition("#")
        page = path[:-5] if path.endswith(".html") else ("" if path else self.name)
        if page in self.names:
            return self.link(page, anchor)
        return urljoin(SITE_URL, href)


def read_pages(site, link, ident):
    items = list(summary())
    names = {i[2] for i in items if i[0] == "page"}
    for item in items:
        if item[0] == "part":
            yield *item, None, None
            continue
        page = Page(item[2], names, link, ident)
        page.feed(open(os.path.join(site, item[2] + ".html"), encoding="utf-8").read())
        if not page.out:
            sys.exit(f"{item[2]}.html has no text")
        yield *item, "".join(page.out).strip()


def cover_svg(path):
    if path:
        return re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", open(path, encoding="utf-8").read(), flags=re.S).strip()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 170 239"><rect width="170" height="239" fill="#132f26"/>'
            '<g fill="#fcfbf5" font-family="Georgia, serif" font-size="19"><text x="18" y="52">Proofs</text>'
            '<text x="18" y="75">All the Way</text><text x="18" y="98">Down</text></g>'
            '<path d="M25 130h120L85 215zM40 140h90L85 204zM55 150h60L85 193zM70 160h30L85 182z" fill="none" stroke="#d7f594"/></svg>')


def fonts(directory):
    """Return (CSS, {file name: path}) for the fonts in DIR."""
    css, files = "", {}
    for name in ("body", "body-italic", "heading", "code"):
        family, _, style = name.partition("-")
        path = os.path.join(directory or "", name + ".woff2")
        if directory and os.path.isfile(path):
            files[name + ".woff2"] = path
            css += f'@font-face {{ font-family: {family.title()}; src: url("{{}}{name}.woff2"); font-weight: 100 900; font-style: {style or "normal"}; }}\n'
    return css, files


def xhtml(title, body, css="style.css", kind=""):
    return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">'
            f'<head><meta charset="utf-8"/><title>{html.escape(title)}</title><link rel="stylesheet" href="{css}"/></head>'
            f"<body{kind}>{body}</body></html>")


def epub(site, out, cover, font_dir):
    link = lambda page, anchor: f"{page}.xhtml" + (f"#{anchor}" if anchor else "")
    entries, toc, spine = {}, [], ["cover", "nav"]
    entries["cover.xhtml"] = xhtml(TITLE, f'<div class="cover">{cover}</div>')
    parts = 0
    for kind, title, name, body in read_pages(site, link, lambda page, i: i):
        if kind == "part":
            parts += 1
            name, body = f"part{parts}", f'<h1 class="part">{html.escape(title)}</h1>'
        entries[f"{name}.xhtml"] = xhtml(title, body)
        spine.append(name)
        toc.append(f'<li{" class=" + chr(34) + "toc-part" + chr(34) if kind == "part" else ""}><a href="{name}.xhtml">{html.escape(title)}</a></li>')
    entries["nav.xhtml"] = xhtml("Contents", f'<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>{"".join(toc)}</ol></nav>')
    font_css, files = fonts(font_dir)
    entries["style.css"] = font_css.replace("{}", "") + CSS
    svg = {n for n, t in entries.items() if "<svg" in t}
    items = "".join(
        f'<item id="{n}" href="{n}.xhtml" media-type="application/xhtml+xml"'
        + (' properties="nav"' if n == "nav" else ' properties="svg"' if n + ".xhtml" in svg else "") + "/>" for n in spine)
    items += '<item id="css" href="style.css" media-type="text/css"/>'
    items += "".join(f'<item id="{f[:-6]}-font" href="{f}" media-type="font/woff2"/>' for f in files)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    opf = ('<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id" xml:lang="en">'
           '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
           f'<dc:identifier id="id">urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, SITE_URL)}</dc:identifier><dc:title>{TITLE}</dc:title>'
           '<dc:language>en</dc:language><dc:creator>AI agents, directed by Justin Leitgeb</dc:creator>'
           f'<dc:source>{SITE_URL}</dc:source><meta property="dcterms:modified">{now}</meta></metadata>'
           f'<manifest>{items}</manifest><spine>{"".join(f"<itemref idref={chr(34)}{n}{chr(34)}/>" for n in spine)}</spine></package>')
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        z.writestr("OEBPS/content.opf", opf)
        for name, text in entries.items():
            z.writestr("OEBPS/" + name, text)
        for name, path in files.items():
            z.write(path, "OEBPS/" + name)


def fit(match):
    """Print a block of code smaller if its lines are too long, so that diagrams keep their shape."""
    text = html.unescape(re.sub(r"<[^>]+>", "", match[2]))
    longest = max((len(line.rstrip()) for line in text.split("\n")), default=0)
    if longest <= COLUMNS:
        return match[0]
    return f'<pre style="font-size: {max(.74 * COLUMNS / longest, .52):.3f}em"{match[1]}>{match[2]}</pre>'


def pdf(site, out, cover, font_dir, chrome):
    link = lambda page, anchor: f"#{page}" + (f"--{anchor}" if anchor else "")
    body, toc = [], []
    parts = 0
    for kind, title, name, text in read_pages(site, link, lambda page, i: f"{page}--{i}"):
        if kind == "part":
            parts += 1
            name, text = f"part{parts}", f'<h1 class="part">{html.escape(title)}</h1>'
        toc.append(f'<li{" class=toc-part" if kind == "part" else ""}><a href="#{name}">{html.escape(title)}</a></li>')
        text = re.sub(r"<pre([^>]*)>(.*?)</pre>", fit, text, flags=re.S)
        body.append(f'<section class="page" id="{name}">{text}</section>')
    font_css, _ = fonts(font_dir)
    css = font_css.replace("{}", "file://" + os.path.abspath(font_dir or ".") + "/") + CSS + PRINT_CSS
    page = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title><style>{css}</style></head><body>'
            f'<div class="cover">{cover}</div><nav><h1>Contents</h1><ol>{"".join(toc)}</ol></nav>{"".join(body)}</body></html>')
    with tempfile.TemporaryDirectory() as tmp:
        source = os.path.join(tmp, "book.html")
        open(source, "w", encoding="utf-8").write(page)
        subprocess.run([chrome, "--headless", "--disable-gpu", f"--user-data-dir={tmp}/profile", "--no-pdf-header-footer",
                        "--generate-pdf-document-outline",
                        f"--print-to-pdf={os.path.abspath(out)}", "file://" + source],
                       check=True, capture_output=True, timeout=120)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("site")
    ap.add_argument("out")
    ap.add_argument("--chrome", default=os.environ.get("CHROME"))
    ap.add_argument("--cover", default=os.path.join(HERE, "theme", "cover.svg"))
    ap.add_argument("--fonts", default=os.path.join(HERE, "theme", "ebook-fonts"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cover = cover_svg(a.cover)
    made = [os.path.join(a.out, "proofs-all-the-way-down.epub")]
    epub(a.site, made[0], cover, a.fonts)
    if a.chrome:
        made.append(os.path.join(a.out, "proofs-all-the-way-down.pdf"))
        pdf(a.site, made[1], cover, a.fonts, a.chrome)
    for path in made:
        print(f"{path}  {os.path.getsize(path) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
