#!/usr/bin/env python3
"""
Rebake the woff2 weights served at /fonts/ so that:

  sTypoAscender / em  ==  sCapHeight / em  (1490 / 2048 = 0.7275)
  sTypoDescender / em ==  -(em - sCapHeight) / em  (-558 / 2048 = -0.2725)
  sTypoLineGap        ==  0

Mirror the same values into hhea.ascent / hhea.descent / hhea.lineGap (some
WebKit code paths look there even when USE_TYPO_METRICS is set).

Keep usWinAscent / usWinDescent at their original values (1984 / 494) so that
composed glyphs like Ä / Ą / J̌ don't get clipped by the font's glyph rect.

Motivation
----------
Inter ships with OS/2 fsSelection bit 7 (USE_TYPO_METRICS) set and an
sTypoAscender of 1984 / 2048 = 0.9688 em. That means a line-height: 1 line-box
puts the baseline ~0.85 em below the line-box top in WebKit — and ascent-override
in @font-face is silently ignored by WebKit when USE_TYPO_METRICS is set. The
practical effect on ericmoderbacher.com is that pill-rim alignment is ~2.5 px
off in Safari.

Setting sTypoAscender to cap-height bakes the desired baseline position into
the font itself, so neither @font-face overrides nor text-box-trim are needed.

Usage
-----
    /tmp/font-venv/bin/python WebEngineBase/inter/misc/rebake-metrics.py

(Requires fontTools + brotli; the project's devcontainer has them, or the
matching /tmp/font-venv used during development on macOS.)

If Inter's source is rebuilt and the woff2 files are regenerated, re-run this
script to re-apply the change. The .py file lives inside the fork so the diff
travels with the font.
"""

from fontTools.ttLib import TTFont
import os
import sys

FONT_DIR = os.path.join(os.path.dirname(__file__), '..', 'docs', 'font-files')

WEIGHTS = ['Inter-Regular', 'Inter-Medium', 'Inter-SemiBold', 'Inter-Bold']

# Inter unitsPerEm = 2048, sCapHeight = 1490. Total ascent+descent == em so
# line-height: normal is exactly 1 em and CSS line-height: 1 needs no leading
# adjustment.
DESIRED_ASCENDER  = 1490
DESIRED_DESCENDER = -558
DESIRED_LINE_GAP  = 0


def rebake(path):
    f = TTFont(path)
    os2 = f['OS/2']
    hhea = f['hhea']
    upm = f['head'].unitsPerEm

    if upm != 2048:
        raise RuntimeError(f'{path}: unitsPerEm {upm} != expected 2048')

    os2.sTypoAscender  = DESIRED_ASCENDER
    os2.sTypoDescender = DESIRED_DESCENDER
    os2.sTypoLineGap   = DESIRED_LINE_GAP
    hhea.ascent        = DESIRED_ASCENDER
    hhea.descent       = DESIRED_DESCENDER
    hhea.lineGap       = DESIRED_LINE_GAP

    f.save(path)


def main():
    for name in WEIGHTS:
        path = os.path.join(FONT_DIR, f'{name}.woff2')
        if not os.path.exists(path):
            print(f'  SKIP  {name} (not found)')
            continue
        rebake(path)
        print(f'  OK    {name}')


if __name__ == '__main__':
    main()
