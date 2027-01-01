"""Draw the README images from the built fonts. Text becomes paths, so GitHub renders it as is."""
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "img"
THEMES = {"light": ("#ffffff", "#000000"), "dark": ("#000000", "#ffffff")}
SANS = "fonts/sans/InscribeSans-Variable.ttf"
DISPLAY = "fonts/display/InscribeDisplay-Variable.ttf"
MONO = "fonts/mono/InscribeMono-Regular.ttf"
MONO_BOLD = "fonts/mono/InscribeMono-Bold.ttf"
_cache = {}


def load(path):
    if path not in _cache:
        face = hb.Face(hb.Blob.from_file_path(str(ROOT / path)))
        _cache[path] = (face, TTFont(ROOT / path))
    return _cache[path]


def text(path, string, x, y, size, fill, wght=None, anchor="start"):
    face, font = load(path)
    location = {"wght": wght} if wght and "fvar" in font else {}
    hbfont = hb.Font(face)
    hbfont.set_variations(location)
    buf = hb.Buffer()
    buf.add_str(string)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf)
    glyphs, order = font.getGlyphSet(location=location), font.getGlyphOrder()
    scale = size / font["head"].unitsPerEm
    advance, paths = 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(glyphs, lambda v: f"{v:.0f}")
        glyphs[order[info.codepoint]].draw(pen)
        if d := pen.getCommands():
            paths.append(f'<path transform="translate({advance + pos.x_offset} {pos.y_offset})" d="{d}"/>')
        advance += pos.x_advance
    if anchor == "middle":
        x -= advance * scale / 2
    return (f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({scale:.5f} {-scale:.5f})">'
            + "".join(paths) + "</g>")


def save(name, height, draw):
    for theme, (bg, ink) in THEMES.items():
        body = "".join(draw(ink))
        (OUT / f"{name}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="{height}" '
            f'viewBox="0 0 1280 {height}"><rect width="1280" height="{height}" fill="{bg}"/>{body}</svg>\n')


def header(name, title):
    save(name, 320, lambda ink: [text(DISPLAY, title, 640, 206, 128, ink, 700, "middle")])


def weights(name, path, steps, sample):
    def draw(ink):
        for i, (w, label) in enumerate(steps):
            y = 70 + i * 74
            file = MONO_BOLD if path == MONO and w >= 700 else path
            yield text(SANS, f"{label}  {w}", 40, y, 20, ink)
            yield text(file, sample, 280, y, 46, ink, w)
    save(name, 40 + len(steps) * 74, draw)


def changes(name, ours, theirs, rows):
    def draw(ink):
        yield text(SANS, "Original", 420, 50, 20, ink, anchor="middle")
        yield text(SANS, "Inscribe", 900, 50, 20, ink, anchor="middle")
        for i, (label, sample) in enumerate(rows):
            y = 170 + i * 140
            yield text(SANS, label, 40, y - 30, 20, ink)
            yield text(theirs, sample, 420, y, 104, ink, 400, "middle")
            yield text(ours, sample, 900, y, 104, ink, 400, "middle")
    save(name, 100 + len(rows) * 140, draw)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    header("header", "Inscribe")
    for family in ("Sans", "Display", "Mono"):
        header(f"header-{family.lower()}", f"Inscribe {family}")

    def overview(ink):
        rows = [("Sans", SANS, 500, "Text that stays clear at any size"),
                ("Display", DISPLAY, 800, "Headlines with presence"),
                ("Mono", MONO, None, "fn main() -> 0O 1lI {}")]
        for i, (label, path, w, sample) in enumerate(rows):
            y = 100 + i * 130
            yield text(SANS, label, 40, y - 10, 22, ink)
            yield text(path, sample, 220, y, 60, ink, w)
    save("overview", 420, overview)

    steps = [(100, "Thin"), (300, "Light"), (400, "Regular"), (500, "Medium"),
             (700, "Bold"), (900, "Black")]
    weights("weights-sans", SANS, steps, "Giant Illustrations, 0469")
    weights("weights-display", DISPLAY, steps, "Giant Illustrations, 0469")
    weights("weights-mono", MONO, [(400, "Regular"), (700, "Bold")], "if (G0 != O9) { l1I(); }")

    rows = [("Tailed l", "Illegal"), ("Serifed I", "III"), ("Spurred G", "GGG"),
            ("Open digits", "4 6 9"), ("Slashed zero", "100")]
    changes("changes-sans", SANS, "sources/inter/InterVariable.ttf", rows)
    # Upstream at opsz 32 is not a file on disk, so Display compares against the text cut.
    changes("changes-mono", MONO, "sources/inter-mono/InterMono-Regular.ttf",
            [("Spurred G", "GGG"), ("Open digits", "4 6 9")])


if __name__ == "__main__":
    main()
