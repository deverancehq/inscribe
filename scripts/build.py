"""Build every family in config/ from its untouched originals into fonts/."""
import shutil
import tomllib
from pathlib import Path

from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
VENDOR_ID = "DVRN"
URL = "https://deverance.com"
WEIGHTS = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium",
           600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
COPYRIGHT = ("Copyright 2027 Deverance. Copyright 2016 The Inter Project Authors "
             "(https://github.com/rsms/inter).")
MONO_COPYRIGHT = " Copyright 2026 The Inter Mono Project Authors."
DESIGNERS = "Rasmus Andersson; Deverance"
MONO_DESIGNERS = ("Rasmus Andersson; Claude (an AI model made by Anthropic), "
                  "monospaced adaptation; Deverance")
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at https://openfontlicense.org")


def freeze(font, tags):
    """Make the alternates of the given features the default glyphs, by remapping cmap."""
    gsub = font["GSUB"].table
    wanted = {r.FeatureTag for r in gsub.FeatureList.FeatureRecord} & set(tags)
    if missing := set(tags) - wanted:
        raise SystemExit(f"features not in font: {sorted(missing)}")
    indices = sorted({i for r in gsub.FeatureList.FeatureRecord if r.FeatureTag in wanted
                      for i in r.Feature.LookupListIndex})
    frozen = {}  # original glyph -> glyph it becomes
    for i in indices:
        mapping = {}
        for table in gsub.LookupList.Lookup[i].SubTable:
            table = getattr(table, "ExtSubTable", table)
            if table.LookupType != 1:
                raise SystemExit(f"lookup {i} is not a single substitution")
            mapping.update(table.mapping)
        for g in font.getGlyphOrder():
            x = frozen.get(g, g)
            if x in mapping:
                frozen[g] = mapping[x]
        for cmap in font["cmap"].tables:
            if hasattr(cmap, "cmap"):
                cmap.cmap = {cp: mapping.get(g, g) for cp, g in cmap.cmap.items()}
    # Teach the other substitutions (tnum and friends) about the new default glyphs.
    for i, lookup in enumerate(gsub.LookupList.Lookup):
        if i in indices:
            continue
        for table in lookup.SubTable:
            table = getattr(table, "ExtSubTable", table)
            if table.LookupType == 1:
                table.mapping.update({frozen[g]: frozen.get(h, h)
                                      for g, h in table.mapping.items() if g in frozen})


def set_names(font, family, style, version, mono):
    name = font["name"]
    name.names = [r for r in name.names if r.nameID > 25]
    compact = family.replace(" ", "")
    ps = f"{compact}-{style.replace(' ', '')}"
    major, minor, patch = (int(x) for x in version.split("."))
    revision = f"{major}.{minor}{patch:02d}"
    records = {
        0: COPYRIGHT + (MONO_COPYRIGHT if mono else ""),
        1: family,
        2: style,
        3: f"{revision};{VENDOR_ID};{ps}",
        4: family if style == "Regular" else f"{family} {style}",
        5: f"Version {revision};{version}",
        6: ps,
        8: "Deverance",
        9: MONO_DESIGNERS if mono else DESIGNERS,
        11: URL,
        13: LICENSE,
        14: "https://openfontlicense.org",
    }
    if "fvar" in font:
        records |= {16: family, 17: style,
                    25: compact + ("Italic" if "Italic" in style else "")}
    for name_id, value in records.items():
        name.setName(value, name_id, 3, 1, 0x409)
    font["head"].fontRevision = float(revision)
    font["OS/2"].achVendID = VENDOR_ID


def set_instances(font, family, italic):
    """Named weights and STAT: the originals' ones do not survive pinning opsz."""
    name, fvar = font["name"], font["fvar"]
    fvar.instances = []
    for weight, label in WEIGHTS.items():
        style = label if not italic else ("Italic" if label == "Regular" else f"{label} Italic")
        instance = NamedInstance()
        instance.coordinates = {"wght": weight}
        instance.subfamilyNameID = name.addName(style)
        instance.postscriptNameID = name.addName(f"{family}-{style}".replace(" ", ""))
        fvar.instances.append(instance)
    values = [dict(value=w, name=label) for w, label in WEIGHTS.items()]
    values[3].update(flags=0x2, linkedValue=700)
    ital = (dict(value=1, name="Italic") if italic
            else dict(value=0, name="Roman", flags=0x2, linkedValue=1))
    buildStatTable(font, [dict(tag="wght", name="Weight", values=values),
                          dict(tag="ital", name="Italic", values=[ital])])


def build(config, version, out):
    mono = config["source"].endswith("mono")
    folder = out / config["family"].replace("Inscribe ", "").lower()
    folder.mkdir(parents=True)
    for source, style in config["files"].items():
        font = TTFont(ROOT / config["source"] / source, recalcTimestamp=False)
        if "opsz" in config:
            font = instancer.instantiateVariableFont(font, {"opsz": config["opsz"]})
        freeze(font, config["features"])
        set_names(font, config["family"], style, version, mono)
        if "fvar" in font:
            set_instances(font, config["family"].replace(" ", ""), "Italic" in style)
        font["name"].removeUnusedNames(font)
        if "DSIG" in font:
            del font["DSIG"]
        stem = config["family"].replace(" ", "") + "-" + (
            style.replace(" ", "") if mono else
            ("Italic-Variable" if style == "Italic" else "Variable"))
        font.save(folder / f"{stem}.ttf")
        font.flavor = "woff2"
        font.save(folder / f"{stem}.woff2")
        print("built", stem)


def main():
    version = (ROOT / "version.txt").read_text().strip()
    out = ROOT / "fonts"
    shutil.rmtree(out, ignore_errors=True)
    for path in sorted((ROOT / "config").glob("*.toml")):
        build(tomllib.loads(path.read_text()), version, out)
    shutil.copy(ROOT / "OFL.txt", out)


if __name__ == "__main__":
    main()
