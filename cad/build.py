"""Build one A1 mini project with a matched base and lid."""

import argparse
from wraps import WRAPS
import hashlib
import re

from grip import FONTS
from package import ROOT, package

PATTERNS = {
    "regular-hex": "RegularHex",
    "triangles": "Triangles",
    "rhombi": "Rhombi",
    "octagon-diamond": "OctagonDiamond",
    "masonry": "Masonry",
    "herringbone": "Herringbone",
    "draconic-armour": "DraconicArmour",
    "arcane-lattice": "ArcaneLattice",
    "chainmail-raised": "ChainmailRaised",
    "chainmail-diagonal": "ChainmailDiagonal",
    "woodland-weave": "WoodlandWeave",
    **WRAPS,
    "raised-wyrmhide": "RaisedWyrmhide",
    "ancient-dragon": "AncientDragon",
    "basilisk-hide": "BasiliskHide",
    "eldritch-tentacles": "EldritchTentacles",
    "eldritch-leviathan": "EldritchLeviathan",
    "phoenix-feathers": "PhoenixFeathers",
    "forged-mithril": "ForgedMithril",
    "obsidian-shards": "ObsidianShards",
    "molten-earth": "MoltenEarth",
    "smooth": "Smooth",
}


def build(pattern="regular-hex", magnet_width=4, text="", font="Medieval"):
    if magnet_width not in (3, 4) or font not in FONTS:
        raise ValueError("Unsupported magnet width or font")
    kind = PATTERNS[pattern]
    folder = ROOT / "projects"
    label = ""
    if text:
        folder = folder / "custom"
        slug = re.sub("[^a-zA-Z0-9]+", "-", text).strip("-")[:30] or "Text"
        label = f"-{slug}-{font}-{hashlib.sha256(text.encode()).hexdigest()[:8]}"
    folder.mkdir(exist_ok=True, parents=True)
    return package(
        kind,
        magnet_width,
        text,
        font,
        folder / f"{kind}-10x{magnet_width}x2{label}.3mf",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pattern", choices=PATTERNS, default="regular-hex")
    parser.add_argument("--magnet-width", type=int, choices=(3, 4), default=4)
    parser.add_argument("--text", "--name", default="", help="Omit for a plain grip")
    parser.add_argument("--font", choices=FONTS, default="Medieval")
    try:
        build(**vars(parser.parse_args()))
    except ValueError as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()

