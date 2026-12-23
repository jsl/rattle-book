#!/usr/bin/env python3
"""Draw the cover of the EPUB and PDF, theme/cover.svg. Its text becomes paths, so it needs no fonts.

    pip install fonttools
    python3 tools/cover.py DIR

DIR holds DMSans.ttf and Newsreader.ttf, the variable fonts in github.com/google/fonts.
"""
import os
import sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "theme", "cover.svg")
LEFT, WIDTH = 14, 142


def face(name, **axes):
    return instantiateVariableFont(TTFont(os.path.join(sys.argv[1], name)), axes)


def kerning(font):
    """Pair adjustments from GPOS, enough for Latin text."""
    pairs = []
    gpos = font["GPOS"].table
    wanted = {i for f in gpos.FeatureList.FeatureRecord if f.FeatureTag == "kern" for i in f.Feature.LookupListIndex}
    for i in sorted(wanted):
        for sub in gpos.LookupList.Lookup[i].SubTable:
            sub = getattr(sub, "ExtSubTable", sub)
            if sub.LookupType == 2:
                pairs.append(sub)

    def kern(a, b):
        for sub in pairs:
            if a not in sub.Coverage.glyphs:
                continue
            if sub.Format == 1:
                for rec in sub.PairSet[sub.Coverage.glyphs.index(a)].PairValueRecord:
                    if rec.SecondGlyph == b:
                        return getattr(rec.Value1, "XAdvance", 0) or 0
            else:
                one = sub.ClassDef1.classDefs.get(a, 0)
                two = sub.ClassDef2.classDefs.get(b, 0)
                value = sub.Class1Record[one].Class2Record[two].Value1
                return getattr(value, "XAdvance", 0) or 0
        return 0
    return kern


def line(font, text, size, x, y, fill, tracking=0.0):
    glyphs, cmap, kern = font.getGlyphSet(), font.getBestCmap(), kerning(font)
    scale, pen, last = size / font["head"].unitsPerEm, SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")), None
    for char in text:
        name = cmap[ord(char)]
        if last:
            x += kern(last, name) * scale + tracking * size
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyphs[name].width * scale
        last = name
    if x > LEFT + WIDTH + 0.5:
        sys.exit(f"{text!r} is too wide: it ends at {x:.1f}")
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


title = face("Newsreader.ttf", opsz=72, wght=540)
small = face("DMSans.ttf", opsz=14, wght=500)
parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 170 239" role="img" aria-labelledby="t">',
    '<title id="t">Proofs All the Way Down. Learning Rattle, and the ideas inside its compiler. '
    'Written by AI agents, directed by Justin Leitgeb.</title>',
    '<rect width="170" height="239" fill="#143f32"/>',
    line(title, "Proofs All", 33, LEFT - 1, 39, "#fcfbf5", -0.035),
    line(title, "the Way", 33, LEFT - 1, 69, "#fcfbf5", -0.035),
    line(title, "Down", 33, LEFT - 1, 99, "#fcfbf5", -0.035),
    '<g fill="none" stroke="#d7f594" stroke-width="1.5" stroke-linejoin="round">'
    '<path d="M14 112h142L85 204z"/><path d="M29.4 119h111.2L85 191z"/><path d="M44.8 126h80.4L85 178z"/></g>',
    '<path fill="#ffb27a" d="M60.300 133h49.400L85 165z"/>',
    line(small, "Learning Rattle, and the ideas inside its compiler", 6.05, LEFT, 217, "#fcfbf5"),
    line(small, "Written by AI agents, directed by Justin Leitgeb", 5.4, LEFT, 227, "#d7e6d2"),
    "</svg>",
]
open(OUT, "w").write("\n".join(parts) + "\n")
print(f"{OUT}: {os.path.getsize(OUT) // 1024} KB")
