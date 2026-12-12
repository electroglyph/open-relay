"""Replace printable ASCII in an existing Kreative Square TTF with Fira Code Medium."""
import argparse
from pathlib import Path

from fontTools import subset
from fontTools.misc.roundTools import otRound
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0

ASCII = range(32, 127)


def slots(font):
    cmap = font.getBestCmap()
    names = {cmap[i] for i in ASCII}
    if len(names) != len(ASCII):
        raise ValueError("Expected a distinct glyph for each printable ASCII character")
    return names


def check_target(font):
    names = slots(font)
    for table in font['cmap'].tables:
        for code, name in table.cmap.items():
            if name in names and code not in ASCII:
                raise ValueError(f"Shared ASCII glyph {name} at U+{code:04X}")
    glyf = font['glyf']
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.isComposite() and names.intersection(glyph.getComponentNames(glyf)):
            raise ValueError(f"ASCII component in {name}")
    if font['head'].unitsPerEm != 720 or 'GPOS' in font or 'kern' in font:
        raise ValueError("Expected the regular Kreative Square metrics and layout")


def replace(font, donor, mode):
    check_target(font)
    source = donor.getGlyphSet()
    cmap = font.getBestCmap()
    donor_map = donor.getBestCmap()
    if (donor['OS/2'].usWeightClass != 500 or donor['head'].unitsPerEm != 2000
            or any(source[n].width != 1200 for n in slots(donor))):
        raise ValueError("Expected static Fira Code Medium")
    scale = 480 / donor['glyf'][donor_map[ord('H')]].yMax
    natural = otRound(scale * 1200)
    for code in ASCII:
        char = chr(code)
        name = cmap[code]
        original = donor_map[code]
        advance = natural
        if mode == 'grid':
            advance = font['head'].unitsPerEm
        elif mode == 'reading':
            if char == ' ':
                advance = otRound(natural * 0.8)
            elif char in "il.,:;'!":
                advance = otRound(natural * 0.9)
        # Center the original advance, preserving asymmetric side bearings.
        dx = (advance - natural) // 2
        if char == 'Q':
            dx -= 12  # keep the tail clear of a following full block
        dy = min(0, 560 - donor['glyf'][original].yMax * scale) if char != ' ' else 0
        pen = TTGlyphPen(None)
        if char != ' ':
            outline = DecomposingRecordingPen(source)
            source[original].draw(outline)
            outline.replay(TransformPen(pen, (scale, 0, 0, scale, dx, dy)))
        glyph = pen.glyph()
        glyph.recalcBounds(font['glyf'])
        if (glyph.yMin < -160 or glyph.yMax > 560 or glyph.xMin < 0
                or glyph.xMax > advance or (char != ' ' and not glyph.numberOfContours)):
            raise ValueError(f"Check outline and spacing of {char!r}")
        font['glyf'][name] = glyph
        font['hmtx'][name] = advance, glyph.xMin
    font['OS/2'].sxHeight = font['glyf'][cmap[ord('x')]].yMax
    font['OS/2'].recalcAvgCharWidth(font)


def add_text_kerning(font):
    """Tighten adjacent ASCII without changing standalone advances or map cells."""
    cmap = font.getBestCmap()
    # Left/right whitespace to remove, in the 720-unit target em. Use the
    # proportions of a sans-serif face but allow for Fira Code's wide serifs.
    trim = {}
    for chars, left, right in (
        ('bdehnopquvxy', 14, 14),
        ('a', 8, 12), ('c', 22, 26), ('f', 28, 4), ('g', 6, 4),
        ('i', 34, 20), ('j', 20, 54), ('k', 18, 0), ('l', 10, 26),
        ('r', 18, 22), ('s', 12, 24), ('t', 28, 28), ('z', 32, 32),
        ('E', 22, 8), ('F', 32, 12), ('I', 24, 24), ('J', 8, 16),
        ('L', 30, 16), ('P', 12, 0), ('TZ', 10, 10),
        ('0123456789', 14, 14),
        (' ', 108, 108), ('!', 108, 108), ('"', 60, 60), ("'", 118, 118),
        ('(', 40, 76), (')', 76, 40), ('[', 76, 64), (']', 64, 76),
        ('{', 38, 58), ('}', 58, 38), ('|', 116, 116),
        (',.:;', 94, 94), ('-', 32, 32), ('/\\', 10, 10),
        ('<=>', 18, 18), ('?', 16, 24), ('`', 70, 70),
    ):
        for char in chars:
            trim[char] = left, right

    # Diagonals and overhanging crossbars can nest more closely.
    extra = {}
    for first, second, amount in (
        ('A', 'TVY', 46), ('A', 'W', 26), ('VY', 'A', 46), ('W', 'A', 26),
        ('L', 'TVY', 48), ('L', 'W', 26), ('FT', 'A', 36), ('P', 'A', 32),
        ('T', 'acdeogpqsu', 48), ('VY', 'acdeogpqs', 30), ('W', 'aeo', 14),
        ('F', 'aeo', 18), ('FTPVY', '.,', 42), ('vwry', '.,', 20),
        # Give facing tips and wide stems room at small text sizes.
        ('W', 'W', -28), ('W', 'VY@T', -18), ('VYT', 'W', -18),
        ('K', 'A', -20), ('A', 'A', -18), ('R', 'A', -12),
        ('TVY', 'TVY', -10), ('K', 'XxWM', -10), ('A', 'Xx', -10),
        ('Xxk', 'A', -10), ('w', 'w%', -12), ('T', '@', -8),
        ('F', 'W', -8), ('W', '%', -8),
    ):
        for a in first:
            for b in second:
                extra[a, b] = amount

    # GPOS pair positioning suppresses fallback mark placement in HarfBuzz.
    # A single horizontal legacy subtable leaves that positioning intact.
    kern = font['kern'] = newTable('kern')
    kern.version = 0
    pairs = KernTable_format_0()
    pairs.version = 0
    pairs.coverage = 1
    pairs.kernTable = {}
    kern.kernTables = [pairs]
    for i in ASCII:
        for j in ASCII:
            a, b = chr(i), chr(j)
            amount = trim.get(a, (0, 0))[1] + trim.get(b, (0, 0))[0]
            amount += extra.get((a, b), 0)
            if amount:
                pairs.kernTable[cmap[i], cmap[j]] = -amount


def grid_subset(font):
    # Only ASCII should come from the companion. Keep all artwork in the main face.
    for tag in ('GSUB', 'PUAA', 'FFTM'):
        if tag in font:
            del font[tag]
    sub = subset.Subsetter()
    sub.populate(unicodes=ASCII)
    sub.subset(font)
    font['post'].isFixedPitch = 1
    font['OS/2'].recalcAvgCharWidth(font)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('medium', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--mode', choices=['natural', 'reading', 'grid'], default='natural')
    args = parser.parse_args()
    with TTFont(args.base, recalcTimestamp=False) as font, TTFont(args.medium) as donor:
        replace(font, donor, args.mode)
        if args.mode == 'grid':
            grid_subset(font)
        if args.mode in ('natural', 'grid'):
            add_text_kerning(font)
        # Keep locally installed copies of the square original from shadowing
        # the derived faces in desktop renderers and font caches.
        family = {'natural': 'Kreative Square Text', 'reading': 'Kreative Square Reading',
                  'grid': 'Kreative Square Grid'}[args.mode]
        for record in font['name'].names:
            if record.nameID in (1, 3, 4, 6, 16):
                value = family.replace(' ', '') if record.nameID == 6 else family
                record.string = value.encode(record.getEncoding())
        font.save(args.output)


if __name__ == '__main__':
    main()
