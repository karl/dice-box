"""Fixed-size exterior wraps and end panels. SVG coordinates are millimetres."""
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
from shapely import MultiLineString, affinity, build_area

CELTIC = {
    "braided-halls": "BraidedHalls",
    "tidal-ribbons": "TidalRibbons",
    "the-key-keeper": "TheKeyKeeper",
    "three-whirlpools": "ThreeWhirlpools",
    "rose-windows": "RoseWindows",
}


RUNES = {
    "oathstone": "Oathstone",
    "the-star-compass": "TheStarCompass",
    "vault-of-the-smith": "VaultOfTheSmith",
    "wyrm-tide": "WyrmTide",
    "the-rune-tree": "TheRuneTree",
}
ADVENTURES = {
    "crypt-of-the-hollow-king": "CryptOfTheHollowKing",
    "the-drowned-grotto": "TheDrownedGrotto",
    "the-minotaurs-maze": "TheMinotaursMaze",
    "smugglers-hollow": "SmugglersHollow",
    "the-apothecary": "TheApothecary",
}
TILINGS = {
    "tide-fans": "TideFans",
    "cairo-pentagons": "CairoPentagons",
    "truchet-ribbons": "TruchetRibbons",
    "fractured-basalt": "FracturedBasalt",
    "hemp-blossom": "HempBlossom",
    "moon-petals": "MoonPetals",
    "elven-lanterns": "ElvenLanterns",
    "serpent-braid": "SerpentBraid",
    "sunspire": "Sunspire",
    "shifting-shards": "ShiftingShards",
    "crystal-causeway": "CrystalCauseway",
    "astral-court": "AstralCourt",
    "woven-steel": "WovenSteel",
    "pinwheel-paving": "PinwheelPaving",
}

DRAGONS = {
    "wyrmhide": "Wyrmhide",
    "dragonspine": "Dragonspine",
    "storm-drake": "StormDrake",
    "ancient-hide": "AncientHide",
}

GROUPS = {
    "interlace": CELTIC,
    "runes": RUNES,
    "adventures": ADVENTURES,
    "tilings": TILINGS,
    "dragons": DRAGONS,
}
WRAPS = {slug: kind for group in GROUPS.values() for slug, kind in group.items()}
FOLDERS = {kind: folder for folder, group in GROUPS.items() for kind in group.values()}


@lru_cache(None)
def artwork(kind, panel):
    """Read the supplied single even-odd path of closed M…Z polylines."""
    directory = FOLDERS[kind]
    path = Path(__file__).parent / directory / f"{kind}-{panel}.svg"
    node, = ElementTree.parse(path).getroot()
    assert node.get("fill-rule") == "evenodd"
    rings = []
    for segment in node.get("d").strip().split("Z"):
        if segment:
            points = np.fromstring(segment.strip().removeprefix("M").replace(",", " "),
                                   sep=" ").reshape(-1, 2)
            assert np.array_equal(points[0], points[-1])
            rings.append(points)
    geometry = build_area(MultiLineString(rings))
    assert geometry.is_valid and not geometry.is_empty
    return geometry.simplify(.055, preserve_topology=True)


def wrap_fields(kind, extent, half_roof):
    # Artwork runs down the page towards the grip (-Y). Fold the same
    # drawing over both shoulders without re-scaling or re-tiling it.
    wrap = artwork(kind, "wrap")
    if kind == "Oathstone":
        # Close hairline gaps where the horizontal bars meet the diamonds.
        # Otherwise the sloped cutter walls can cross at the roof surface.
        wrap = wrap.buffer(.04, join_style=2).buffer(-.04, join_style=2)
    roof = affinity.scale(wrap, yfact=-1, origin=(0, 0))
    seam = -half_roof - extent/2
    ends = {}
    for face, panel, sign in [(4, "right", 1), (11, "left", -1)]:
        ends[face] = affinity.affine_transform(
            artwork(kind, panel), [sign, 0, 0, -1, 0, seam])
    return 1., -half_roof-extent, roof, {1: roof, 8: wrap, **ends}
