"""Builds BeneHack and BeneComic from Poppins (SIL Open Font License 1.1).

    pip install -r requirements.txt
    python build.py

Reads Poppins-ExtraBold.ttf from this folder and writes TTF, WOFF2 and
fonts.json (used by the website and the tests).
"""

import json
import math
import random
import unicodedata
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.bezierTools import splitQuadraticAtT
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUTPUT = HERE.parent / "public" / "fonts"
SOURCE = HERE / "Poppins-ExtraBold.ttf"
VERSION = "3.000"
#: Seconds since 1904, fixed so that the same source gives the same file
CREATED = 3881520000

ASCENT, DESCENT, LINE_GAP = 1050, -350, 100

# Points are complex numbers. A contour is a list of segments:
# (start, end) for a line, (start, control, end) for a curve.


def turn(a, b):
    """Signed angle in degrees from direction a to direction b."""
    return math.degrees(math.atan2((a.conjugate() * b).imag, (a.conjugate() * b).real))


def start_direction(segment):
    return segment[1] - segment[0] or segment[-1] - segment[0]


def end_direction(segment):
    return segment[-1] - segment[-2] or segment[-1] - segment[0]


def split(segment, *ts):
    if len(segment) == 2:
        a, b = segment
        points = [a, *(a + (b - a) * t for t in ts), b]
        return list(zip(points, points[1:]))
    parts = splitQuadraticAtT(*((p.real, p.imag) for p in segment), *ts)
    return [tuple(complex(*p) for p in part) for part in parts]


def read_contours(glyphs, name):
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    contours, segments, here = [], [], 0j
    for command, args in pen.value:
        points = [None if p is None else complex(*p) for p in args]
        if command == "moveTo":
            segments, here = [], points[0]
        elif command == "lineTo":
            if points[0] != here:
                segments.append((here, points[0]))
            here = points[0]
        elif command == "qCurveTo":
            if points[-1] is None:  # only control points, the start lies between two of them
                middle = (points[0] + points[-2]) / 2
                here, points = middle, [*points[:-1], middle]
            *controls, last = points
            for index, control in enumerate(controls):
                end = (control + controls[index + 1]) / 2 if index + 1 < len(controls) else last
                segments.append((here, control, end))
                here = end
        elif command == "closePath":
            if segments and here != segments[0][0]:
                segments.append((here, segments[0][0]))
            if segments:
                contours.append(segments)
    return contours


def area(points):
    return sum((a.conjugate() * b).imag for a, b in zip(points, points[1:] + points[:1])) / 2


def outline(contour, steps=6):
    """The contour as a polygon, for measuring."""
    points = []
    for segment in contour:
        for step in range(steps if len(segment) == 3 else 1):
            t = step / steps
            points.append(segment[0] if len(segment) == 2 else (1 - t) ** 2 * segment[0] + 2 * t * (1 - t) * segment[1] + t * t * segment[2])
    return points


# --- BeneHack: every curve becomes one or two straight cuts -----------------


def at_extremes(segment):
    """Splits a curve where it runs horizontally or vertically."""
    a, b, c = segment
    ts = []
    for part in ("real", "imag"):
        p, q, r = (getattr(v, part) for v in (a, b, c))
        if p - 2 * q + r:
            t = (p - q) / (p - 2 * q + r)
            if 0.03 < t < 0.97:
                ts.append(t)
    return split(segment, *sorted(ts)) if ts else [segment]


def is_straight(direction, tolerance=2.5):
    return min(abs(turn(axis, direction)) for axis in (1, -1, 1j, -1j)) < tolerance


def cut_arc(arc):
    """Replaces an arc by the tangent lines at its start, middle and end."""
    start, end = arc[0][0], arc[-1][-1]
    first, last = start_direction(arc[0]), end_direction(arc[-1])
    angle = abs(turn(first, last))
    cross = (first.conjugate() * last).imag
    if angle < 16 or angle > 150 or abs(end - start) < 14 or not cross:
        return [start]
    corner = start + first * ((end - start).conjugate() * last).imag / cross
    if (corner - start).real * first.real + (corner - start).imag * first.imag <= 0:
        return [start]
    if angle < 48:
        return [start, corner]
    share = math.tan(math.radians(angle / 4)) / math.tan(math.radians(angle / 2))
    return [start, start + (corner - start) * share, end + (corner - end) * share]


def cut_contour(contour):
    pieces = [piece for segment in contour for piece in (at_extremes(segment) if len(segment) == 3 else [segment])]
    points, arc = [], []

    def bend(segment):
        return math.copysign(1, turn(start_direction(segment), end_direction(segment)))

    for piece in pieces:
        if arc:
            before, after = end_direction(arc[-1]), start_direction(piece)
            if len(piece) == 2 or abs(turn(before, after)) > 12 or is_straight(after) or bend(piece) != bend(arc[-1]):
                points += cut_arc(arc)
                arc = []
        if len(piece) == 2:
            points.append(piece[0])
        else:
            arc.append(piece)
    if arc:
        points += cut_arc(arc)
    return tidy(points)


def tidy(points):
    """Removes points that sit on a straight line or almost on top of each other."""
    changed = True
    while changed and len(points) > 3:
        changed = False
        for index, point in enumerate(points):
            before, after = points[index - 1], points[(index + 1) % len(points)]
            if abs(point - before) < 3 or abs(turn(point - before, after - point)) < 1.5:
                del points[index]
                changed = True
                break
    return points


def as_contour(points):
    return list(zip(points, points[1:] + points[:1]))


def keep_side(points, through, slope, side):
    """The part of a shape above (side 1) or below (side -1) a slanted line."""
    height = lambda p: side * ((p - through).imag - slope * (p - through).real)
    kept = []
    for a, b in zip(points, points[1:] + points[:1]):
        if height(a) >= 0:
            kept.append(a)
        if (height(a) >= 0) != (height(b) >= 0):
            kept.append(a + (b - a) * height(a) / (height(a) - height(b)))
    return kept


def hack_glyph(contours, name, _seed):
    contours = [[complex(p.real * 0.755, p.imag) for p in cut_contour(contour)] for contour in contours]
    if name == "zero":  # a slash through the hole, so that 0 and O cannot be mixed up
        hole = min(contours, key=lambda c: abs(area(c)))
        xs, ys = [p.real for p in hole], [p.imag for p in hole]
        slope = (max(ys) - min(ys)) * 0.4 / (max(xs) - min(xs))
        middle = complex((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
        contours.remove(hole)
        contours += [keep_side(hole, middle + 40j, slope, 1), keep_side(hole, middle - 40j, slope, -1)]
    return [as_contour(c) for c in contours]


# --- BeneComic: letters as if drawn with a thick pen -------------------------


def length(segment):
    points = outline([segment]) + [segment[-1]]
    return sum(abs(b - a) for a, b in zip(points, points[1:]))


def round_corners(contour, radius):
    result = []
    count = len(contour)
    lengths = [length(segment) for segment in contour]

    def cut_at(index):
        """How much the corner before segment `index` takes away, 0 if it is smooth."""
        before, after = contour[index - 1], contour[index % count]
        bend = abs(turn(end_direction(before), start_direction(after)))
        return 0 if bend < 24 else min(radius * min(1.25, bend / 90 + 0.25), 0.46 * lengths[index - 1], 0.46 * lengths[index % count])

    for index, segment in enumerate(contour):
        at_start, at_end = cut_at(index), cut_at((index + 1) % count)
        ts = [t for t in (at_start / lengths[index], 1 - at_end / lengths[index]) if 0 < t < 1]
        parts = split(segment, *ts) if ts else [segment]
        core = parts[1 if at_start else 0]
        if at_start:
            result.append((result[-1][-1] if result else None, segment[0], core[0]))
        result.append(core)
    if result[0][0] is None:
        result[0] = (result[-1][-1], *result[0][1:])
    else:
        result[-1] = (*result[-1][:-1], result[0][0])
    return [(result[i - 1][-1], *segment[1:]) for i, segment in enumerate(result)]


def comic_glyph(contours, name, seed):
    dice = random.Random(f"{name}/{seed}")
    letter = len(name) == 1 or name in ("germandbls",)
    points = [p for contour in contours for segment in contour for p in segment]
    if not points:
        return contours
    center = complex((min(p.real for p in points) + max(p.real for p in points)) / 2, 300)
    strength = 1 if letter else 0.5
    tilt = math.radians(dice.uniform(-3.2, 3.2) * strength)
    size = 1 + dice.uniform(-0.028, 0.028) * strength
    shift = complex(0, dice.uniform(-13, 13) * strength)

    def place(p):
        p = center + (p - center) * size * complex(math.cos(tilt), math.sin(tilt)) + shift
        return p

    result = []
    for contour in contours:
        corners = {segment[0]: complex(dice.uniform(-9, 9), dice.uniform(-7, 7)) if len(segment) == 2 or len(contour[i - 1]) == 2 else 0j
                   for i, segment in enumerate(contour)}
        moved = []
        for segment in contour:
            a, b = segment[0] + corners[segment[0]], segment[-1] + corners[segment[-1]]
            if len(segment) == 2:
                bow = (b - a) * 1j * dice.uniform(-0.024, 0.024)
                moved.append((place(a), place((a + b) / 2 + bow), place(b)))
            else:
                moved.append((place(a), place(segment[1] + (corners[segment[0]] + corners[segment[-1]]) / 2), place(b)))
        result.append(round_corners(moved, 44))
    return result


# --- Characters that Poppins does not have -----------------------------------


def polygon(*points):
    points = [complex(*p) for p in points]
    return as_contour(points if area(points) < 0 else points[::-1])


def extra_glyphs():
    star = [350 + 352j + (355 if i % 2 == 0 else 165) * complex(math.sin(math.pi * i / 5), math.cos(math.pi * i / 5)) for i in range(10)]
    right = [(50, 282), (50, 422), (400, 422), (300, 530), (478, 530), (650, 352), (478, 174), (300, 174), (400, 282)]
    up = [(x, y) for y, x in right]
    return {
        0x2605: ("star", 700, [polygon(*((p.real, p.imag) for p in star))]),
        0x2713: ("check", 700, [polygon((40, 330), (145, 435), (275, 300), (555, 610), (660, 510), (278, 90))]),
        0x2192: ("arrowright", 700, [polygon(*right)]),
        0x2190: ("arrowleft", 700, [polygon(*((700 - x, y) for x, y in right))]),
        0x2191: ("arrowup", 704, [polygon(*up)]),
        0x2193: ("arrowdown", 704, [polygon(*((x, 700 - y) for x, y in up))]),
    }


# --- Kerning -----------------------------------------------------------------

BANDS = range(-180, 760, 20)


def edges(contours, width):
    """Free space left and right of the glyph at every height."""
    left, right = {}, {}
    lines = [pair for contour in contours for pair in as_contour(outline(contour))]
    for y in BANDS:
        xs = [a.real + (b.real - a.real) * (y - a.imag) / (b.imag - a.imag) for a, b in lines if (a.imag <= y) != (b.imag <= y)]
        if xs:
            left[y], right[y] = min(xs), width - max(xs)
    return left, right


def kerning(shapes, groups):
    """Moves pairs such as AV, To or r. together until they look as close as HO and no."""
    reach = 130
    measured = {base: edges(*shapes[base]) for base in groups}

    def distance(first, second):
        right, left = measured[first][1], measured[second][0]
        # Compare only the heights both could share, otherwise n next to l would look too open
        top = min(max(right), max(left))
        bottom = max(min(right), min(left), 0) if max(min(right), min(left)) < top else 0
        bands = [y for y in BANDS if bottom <= y <= top]
        gaps = [min(reach, right.get(y, reach)) + min(reach, left.get(y, reach)) for y in bands]
        near = [right[y] + left[y] for y in BANDS if y in right and y in left]
        return sum(gaps) / len(gaps) if gaps else 2 * reach, min(near, default=2 * reach)

    usual = sorted(distance(a, b)[0] for a in "HOnoae" for b in "HOnoes")
    target = usual[len(usual) * 3 // 4]
    pairs = {}
    for first in groups:
        for second in groups:
            if not (first.isalpha() and len(first) == 1) and not (second.isalpha() and len(second) == 1):
                continue
            average, nearest = distance(first, second)
            value = max(-110, -(average - target) * 0.8, 34 - nearest)
            if value <= -12:
                pairs[first, second] = round(value)
    return pairs


def path(contours, lean):
    """The glyph as SVG path data, for the logo and the pictures on the website."""
    at = lambda p: f"{round(p.real + (p.imag - 250) * lean)} {round(750 - p.imag)}"
    return "".join("M" + at(c[0][0]) + "".join(("L" if len(s) == 2 else "Q") + " ".join(at(p) for p in s[1:]) for s in c) + "Z" for c in contours)


# --- Font files ---------------------------------------------------------------

FONTS = {
    "BeneHack": {"draw": hack_glyph, "scale": 1, "slant": 5, "alternates": 0, "track": 6, "show": ["S", "B"]},
    "BeneComic": {"draw": comic_glyph, "scale": 1, "slant": 4, "alternates": 2, "track": 4, "show": ["B", "B.alt1", "B.alt2"]},
}


def build(family, options):
    source = TTFont(SOURCE)
    glyph_set, cmap = source.getGlyphSet(), source.getBestCmap()
    cmap[0x03A9] = cmap[0x2126]  # Omega and the ohm sign look the same
    wanted = {code: name for code, name in cmap.items() if not 0x900 <= code < 0x980 and code not in (0x25CC, 0x20B9, 0x20A8, 0x200C, 0x200D)}
    shapes = {".notdef": ([polygon((60, 0), (60, 700), (440, 700), (440, 0)), polygon((120, 60), (120, 640), (380, 640), (380, 60))[::-1]], 500)}
    hole = shapes[".notdef"][0]
    hole[1] = [(b, a) for a, b in hole[1]]

    def add(name, contours, width, seed=0, target=None):
        drawn = options["draw"](contours, name, seed)
        if options["draw"] is hack_glyph:
            width *= 0.755
        shapes[target or name] = ([[tuple(p + options["track"] / 2 for p in s) for s in c] for c in drawn], round(width + options["track"]) if width else 0)

    letters = []
    for code, name in wanted.items():
        contours, width = read_contours(glyph_set, name), source["hmtx"][name][0]
        if name not in shapes:
            add(name, contours, width)
        if options["alternates"] and (code < 0x80 and chr(code).isalnum() or chr(code) in "ÄÖÜäöüß"):
            letters.append(name)
            for index in range(1, options["alternates"] + 1):
                add(name, contours, width, index, f"{name}.alt{index}")
    for code, (name, width, contours) in extra_glyphs().items():
        wanted[code] = name
        if name not in shapes:
            add(name, contours, width)

    # Accented letters are kerned like their base letter
    names = {name: code for code, name in sorted(wanted.items(), reverse=True)}
    groups = {}
    for name, code in names.items():
        base = unicodedata.normalize("NFD", chr(code))[0]
        base_name = wanted.get(ord(base), name)
        if (base.isalpha() and ord(base) < 0x250) or base in ".,-'\"\u2019\u201c\u201d\u201e\u2026":
            groups.setdefault(base_name, []).append(name)
    pairs = kerning(shapes, {base: members for base, members in groups.items() if base in shapes})
    with_alternates = {base: [m + suffix for m in members for suffix in ("", ".alt1", ".alt2") if m + suffix in shapes] for base, members in groups.items()}

    features = ["languagesystem DFLT dflt;", "languagesystem latn dflt;"]
    if options["alternates"]:
        base, one, two = (" ".join(name + suffix for name in letters) for suffix in ("", ".alt1", ".alt2"))
        features += [f"@base = [{base}];", f"@one = [{one}];", f"@two = [{two}];",
                     "lookup to_one { sub @base by @one; } to_one;", "lookup to_two { sub @base by @two; } to_two;",
                     "feature calt { sub @one @base' lookup to_two; sub @base @base' lookup to_one; } calt;"]
    used_first, used_second = sorted({p[0] for p in pairs}), sorted({p[1] for p in pairs})
    features += [f"@first_{b} = [{' '.join(with_alternates[b])}];" for b in used_first]
    features += [f"@second_{b} = [{' '.join(with_alternates[b])}];" for b in used_second]
    features += ["feature kern {", *(f"  pos @first_{a} @second_{b} {value};" for (a, b), value in sorted(pairs.items())), "} kern;"]

    lean = math.tan(math.radians(options["slant"]))
    order = list(shapes)
    glyphs, metrics = {}, {}
    for name in order:
        contours, width = shapes[name]
        pen = TTGlyphPen(None)
        for contour in contours:
            place = lambda p: (round(p.real + (p.imag - 250) * lean), round(p.imag))
            pen.moveTo(place(contour[0][0]))
            for segment in contour:
                pen.lineTo(place(segment[1])) if len(segment) == 2 else pen.qCurveTo(place(segment[1]), place(segment[2]))
            pen.closePath()
        glyphs[name] = pen.glyph(dropImpliedOnCurves=True)
        metrics[name] = (width, 0)

    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(order)
    builder.setupCharacterMap(wanted)
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics({name: (width, getattr(glyphs[name], "xMin", 0) or 0) for name, (width, _) in metrics.items()})
    builder.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT, lineGap=LINE_GAP)
    builder.setupNameTable({
        "copyright": "Copyright 2020 The Poppins Project Authors (https://github.com/itfoundry/Poppins). "
                     f"Modified as {family} by Benedikt Pankratz, 2026.",
        "familyName": family,
        "styleName": "Regular",
        "uniqueFontIdentifier": f"{family} {VERSION}",
        "fullName": family,
        "version": f"Version {VERSION}",
        "psName": f"{family}-Regular",
        "designer": f"Benedikt Pankratz, based on Poppins by Jonny Pinhorn and Ninad Kale",
        "vendorURL": "https://fonts.benedikt-pkr.info",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                              "This license is available with a FAQ at: https://openfontlicense.org",
        "licenseInfoURL": "https://openfontlicense.org",
    }, mac=False)
    builder.setupOS2(sTypoAscender=ASCENT, sTypoDescender=DESCENT, sTypoLineGap=LINE_GAP, usWinAscent=ASCENT + 50, usWinDescent=-DESCENT,
                     sxHeight=558, sCapHeight=705, usWeightClass=700, fsSelection=0x40 | 0x80, fsType=0, achVendID="BENE", version=4)
    builder.setupPost(italicAngle=-options["slant"])
    builder.setupHead(unitsPerEm=1000, fontRevision=float(VERSION), created=CREATED, modified=CREATED)
    font = builder.font
    drawings = {name: path(shapes[name][0], lean) for name in options["show"]}
    drawings["source"] = path([[tuple(complex(p.real * (0.755 if family == "BeneHack" else 1) + options["track"] / 2, p.imag) for p in s) for s in c]
                               for c in read_contours(glyph_set, options["show"][0])], lean)
    addOpenTypeFeaturesFromString(font, "\n".join(features))
    font.recalcTimestamp = False

    OUTPUT.mkdir(parents=True, exist_ok=True)
    font.save(OUTPUT / f"{family}.ttf")
    font.flavor = "woff2"
    font.save(OUTPUT / f"{family}.woff2")
    with ZipFile(OUTPUT / f"{family}.zip", "w", ZIP_DEFLATED) as archive:
        for file in (OUTPUT / f"{family}.ttf", OUTPUT / f"{family}.woff2", HERE / "OFL.txt"):
            archive.writestr(ZipInfo(file.name, (2027, 1, 1, 0, 0, 0)), file.read_bytes(), ZIP_DEFLATED)
    print(family, len(order), "glyphs,", len(wanted), "characters,", len(pairs), "kerning pairs,", (OUTPUT / f"{family}.woff2").stat().st_size, "bytes")
    return {
        "kerning": len(pairs),
        "woff2": (OUTPUT / f"{family}.woff2").stat().st_size,
        "drawings": drawings,
    }, wanted


if __name__ == "__main__":
    result = {}
    for family, options in FONTS.items():
        result[family], characters = build(family, options)
    result["version"] = VERSION
    result["characters"] = "".join(chr(code) for code in sorted(characters) if unicodedata.category(chr(code)) not in ("Cc", "Cf", "Zs"))
    (HERE.parent / "src" / "data" / "fonts.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
