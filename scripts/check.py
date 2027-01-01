"""Verify the built fonts. Exits non-zero on the first broken promise of the build."""
import tomllib
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent


def shape(path, text, features=None):
    face = hb.Face(hb.Blob.from_file_path(str(path)))
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    order = TTFont(path).getGlyphOrder()
    return [order[i.codepoint] for i in buf.glyph_infos], [p.x_advance for p in buf.glyph_positions]


def main():
    seen = 0
    for config_path in sorted((ROOT / "config").glob("*.toml")):
        config = tomllib.loads(config_path.read_text())
        paths = sorted((ROOT / "fonts" / config_path.stem).glob("*.ttf"))
        assert len(paths) == len(config["files"]), f"{config_path.stem}: missing fonts"
        for path in paths:
            seen += 1
            font = TTFont(path)
            name = font["name"]
            assert name.getDebugName(1) == config["family"], path.name
            for i in (1, 3, 4, 6):
                assert "Inter" not in name.getDebugName(i), f"{path.name}: name {i}"
            assert name.getDebugName(7) is None, f"{path.name}: upstream trademark left"
            assert "Rasmus Andersson" in name.getDebugName(9), f"{path.name}: designer credit"
            assert font["OS/2"].achVendID == "DVRN", path.name
            assert path.with_suffix(".woff2").exists(), path.name
            if config_path.stem == "mono":
                widths = {w for w, _ in font["hmtx"].metrics.values() if w}
                assert len(widths) == 1, f"{path.name}: advance widths {widths}"
            else:
                assert [a.axisTag for a in font["fvar"].axes] == ["wght"], path.name
                assert len(font["fvar"].instances) == 9, path.name
                glyphs, _ = shape(path, "lIG0")
                original, _ = shape(ROOT / config["source"] / "InterVariable.ttf", "lIG0")
                assert all(a != b for a, b in zip(glyphs, original)), f"{path.name}: {glyphs}"
                _, widths = shape(path, "0123456789", {"tnum": True})
                assert len(set(widths)) == 1, f"{path.name}: tnum widths {widths}"
    print(f"ok: {seen} fonts")


if __name__ == "__main__":
    main()
