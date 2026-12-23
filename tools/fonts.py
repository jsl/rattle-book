#!/usr/bin/env python3
"""Make the book's web fonts from the upstream TTF files.

    pip install fonttools brotli
    python3 tools/fonts.py DIR

DIR holds these files:
  DMSans.ttf, Newsreader.ttf, Newsreader-Italic.ttf   the variable fonts in github.com/google/fonts
  JuliaMono-Regular.ttf, JuliaMono-SemiBold.ttf       from github.com/cormullion/juliamono

JuliaMono is a Reserved Font Name, so the shortened copy is renamed "Proofs Mono", as its
license asks. If a page needs a symbol that isn't here, add its range to MONO.
"""
import os
import shutil
import sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

LATIN = "U+20-7E,U+A0-17F,U+218-21B,U+2010-2015,U+2018-201E,U+2020-2022,U+2026,U+2030,U+2032-2033,U+2039-203A,U+20AC,U+2122,U+2190-2193,U+2196-2199,U+2212"
MONO = ("U+20-7E,U+A0-17F,U+2B0-2FF,U+300-304,U+370-3FF,U+1D2C-1D6A,U+2010-2027,U+2030-2037,U+2070-209C,U+2102-2124,"
        "U+2150-215E,U+2190-21FF,U+2200-22FF,U+2308-230B,U+2500-257F,U+25A0-25CF,U+2605-2606,U+2713-2717,U+27E6-27EF,"
        "U+27F5-27FF,U+2983-2988,U+2A00-2AFF,U+1D4B6-1D4CF,U+1D538-1D56B")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "theme", "fonts")
EBOOK = os.path.join(os.path.dirname(OUT), "ebook-fonts")


def make(src, out, unicodes, features, rename=None, axes=None):
    font = TTFont(os.path.join(sys.argv[1], src), recalcTimestamp=False)
    if axes:
        font = instantiateVariableFont(font, axes)
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = features
    options.name_IDs = ["*"]
    tool = subset.Subsetter(options)
    tool.populate(unicodes=subset.parse_unicodes(unicodes))
    tool.subset(font)
    if rename:
        for record in list(font["name"].names):
            if record.nameID in (1, 3, 4, 6, 16, 18, 20, 21, 25):
                style = "SemiBold" if "SemiBold" in src else "Regular"
                text = rename if record.nameID in (1, 16, 21) else f"{rename} {style}"
                font["name"].setName(text.replace(" ", "") if record.nameID in (6, 20, 25) else text,
                                     record.nameID, record.platformID, record.platEncID, record.langID)
    path = os.path.join(OUT, out)
    font.flavor = "woff2"
    font.save(path)
    print(f"{out}: {os.path.getsize(path) // 1024} KB")


TEXT = ["kern", "liga", "mark", "mkmk", "ccmp", "locl", "lnum", "tnum", "onum", "pnum", "sups"]
make("DMSans.ttf", "dm-sans.woff2", LATIN, TEXT)
make("Newsreader.ttf", "newsreader.woff2", LATIN, TEXT)
make("Newsreader-Italic.ttf", "newsreader-italic.woff2", LATIN, TEXT)
make("JuliaMono-Regular.ttf", "proofs-mono.woff2", MONO, ["mark", "ccmp"], "Proofs Mono")
make("JuliaMono-SemiBold.ttf", "proofs-mono-semibold.woff2", MONO, ["mark", "ccmp"], "Proofs Mono")

# The EPUB and PDF use the same fonts. Some e-readers can't use a variable font, so the headings
# get one with a fixed weight. The body font falls back to its regular weight there.
os.makedirs(EBOOK, exist_ok=True)
make("Newsreader.ttf", "../ebook-fonts/heading.woff2", LATIN, TEXT, axes={"opsz": 36, "wght": 560})
for source, copy in [("newsreader.woff2", "body.woff2"), ("newsreader-italic.woff2", "body-italic.woff2"),
                     ("proofs-mono.woff2", "code.woff2"), ("NEWSREADER-OFL.txt", "NEWSREADER-OFL.txt"),
                     ("JULIAMONO-OFL.txt", "JULIAMONO-OFL.txt")]:
    shutil.copyfile(os.path.join(OUT, source), os.path.join(EBOOK, copy))
