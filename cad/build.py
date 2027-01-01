"""Build one A1 mini project with a matched base and lid."""

import argparse
import hashlib
import re
from math import isfinite
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

from parameters import Dimensions
from wraps import WRAPS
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
    "briarwood": "Briarwood",
    "moon-grove": "MoonGrove",
    "oakfall": "Oakfall",
    "silverleaf": "Silverleaf",
    "deepforge": "Deepforge",
    "astral-ward": "AstralWard",
    "serpent-knot": "SerpentKnot",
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


DICE = ("d4", "d6", "d8", "d10", "d100", "d12", "d20")


def configuration(url=None, **overrides):
    """Decode locally. Never fetch a URL or derive output paths from it."""
    query = parse_qs(urlsplit(url).query, keep_blank_values=True) if url else {}

    def option(key, default):
        if overrides.get(key) is not None:
            return overrides[key]
        values = query.get(key, [default])
        if len(values) != 1:
            raise ValueError(f"Duplicate {key} in URL")
        return values[0]

    pattern = option("pattern", "RegularHex")
    if pattern == "Chainmail":
        pattern = "ChainmailRaised"
    pattern = {v: k for k, v in PATTERNS.items()}.get(pattern, pattern)
    if pattern not in PATTERNS:
        raise ValueError(f"Unknown pattern: {pattern}")
    sizes = []
    for die, default in zip(DICE, Dimensions.dice_heights):
        try:
            size = float(option(die, default))
            if not isfinite(size) or size <= 0:
                raise ValueError
        except ValueError:
            raise ValueError(f"{die.upper()} must be a positive measurement in mm") from None
        sizes.append(size)
    if min(sizes) < 0.01 or max(sizes) >= Dimensions.length:
        raise ValueError("Measurements are outside the fixed box dimensions")
    return dict(pattern=pattern, text=option("text", ""), font=option("font", "Medieval"),
                magnet_width=int(option("magnet_width", 4)), dice_heights=tuple(sizes))


def build(pattern="regular-hex", magnet_width=4, text="", font="Medieval",
          dice_heights=Dimensions.dice_heights, output=None):
    if magnet_width not in (3, 4) or font not in FONTS:
        raise ValueError("Unsupported magnet width or font")
    kind = PATTERNS[pattern]
    folder = ROOT / "projects"
    label = ""
    if text:
        folder = folder / "custom"
        slug = re.sub("[^a-zA-Z0-9]+", "-", text).strip("-")[:30] or "Text"
        label = f"-{slug}-{font}-{hashlib.sha256(text.encode()).hexdigest()[:8]}"
    if len(dice_heights) != len(DICE):
        raise ValueError("Expected seven measurements")
    if dice_heights != Dimensions.dice_heights:
        folder = ROOT / "projects/custom"
        label += "-" + "-".join(map(str, dice_heights))
    target = Path(output) if output else folder / f"{kind}-10x{magnet_width}x2{label}.3mf"
    target.parent.mkdir(exist_ok=True, parents=True)
    return package(
        kind,
        magnet_width,
        text,
        font,
        target, Dimensions(dice_heights=dice_heights),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", help="Quoted configurator link")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--pattern", choices=PATTERNS)
    parser.add_argument("--magnet-width", type=int, choices=(3, 4))
    parser.add_argument("--text", "--name")
    parser.add_argument("--font", choices=FONTS)
    for die in DICE:
        parser.add_argument("--" + die, type=float, metavar="MM")
    args = vars(parser.parse_args())
    output = args.pop("output")
    if args["url"] and not urlsplit(args["url"]).scheme in ("http", "https"):
        parser.error("Expected a full configurator URL")
    if args["url"] and output is None:
        output = Path("dice-box.3mf")
    try:
        print(build(**configuration(**args), output=output))
    except ValueError as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()

