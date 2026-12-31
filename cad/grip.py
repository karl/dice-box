"""Cut a centred inscription across the assembled grip."""

from pathlib import Path

import manifold3d as mf
import numpy as np
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.ft2font import FT2Font
from matplotlib.textpath import TextPath

FONTS = {
    "Medieval": ("medievalsharp/MedievalSharp.ttf", 0.12),
    "Serif": (None, 0),
    "Almendra": ("almendra/Almendra-BoldItalic.ttf", 0.10),
    "Uncial": ("uncialantiqua/UncialAntiqua-Regular.ttf", 0.08),
    "Pirata": ("pirataone/PirataOne-Regular.ttf", 0.08),
    "CinzelDecorative": ("cinzeldecorative/CinzelDecorative-Bold.ttf", 0.08),
    "GermaniaOne": ("germaniaone/GermaniaOne-Regular.ttf", 0.08),
    "Metamorphous": ("metamorphous/Metamorphous-Regular.ttf", 0.10),
    "CaesarDressing": ("caesardressing/CaesarDressing-Regular.ttf", 0.08),
    "AlegreyaSC": ("alegreyasc/AlegreyaSC-Bold.ttf", 0.08),
}


def outline(text, font):
    if not text.strip() or len(text) > 30 or not text.isprintable():
        raise ValueError(
            "Use 1–30 printable characters or omit --text for a plain grip."
        )
    path, weight = FONTS[font]
    face = (
        str(Path(__file__).parent / "fonts" / path)
        if path
        else findfont(FontProperties(family="DejaVu Serif", weight="bold"))
    )
    glyphs = FT2Font(face).get_charmap()
    if any(ord(c) not in glyphs for c in text):
        raise ValueError("This font does not contain all the requested characters.")
    paths = TextPath(
        (0, 0), text, size=10, prop=FontProperties(fname=face)
    ).to_polygons()

    def fit(shape):
        if shape.is_empty():
            raise ValueError("Text has no engravable outlines.")
        x, y, r, t = shape.bounds()
        scale = min(38 / (r - x), 9.4 / (t - y))
        return shape.translate((-(x + r) / 2, -(y + t) / 2)).scale((scale, scale))

    # TrueType outer contours are clockwise. Manifold uses positive winding.
    shape = fit(mf.CrossSection([q[::-1].copy() for q in paths]))
    return fit(shape.offset(weight)) if weight else shape


def engrave(v, f, text, font, lid):
    from parameters import Dimensions

    p = Dimensions()
    face_y = -p.width / 2 + p.grip_depth
    cutter = (
        outline(text, font)
        .extrude(2)
        .rotate((90, 0, 0))
        .translate((0, face_y + p.grip_engraving_depth, p.half_height))
    )
    if lid:
        cutter = cutter.rotate((180, 0, 0)).translate((0, 0, 2 * p.half_height))
    body = mf.Manifold(mf.Mesh64(v, f.astype(np.uint64)))
    result = body - cutter
    if (
        result.status() != mf.Error.NoError
        or not 0 < body.volume() - result.volume() < 38 * 9.4 * (p.grip_engraving_depth + 0.01)
    ):
        raise ValueError(f"Grip cut failed for {font}, {result.status()}")
    mesh = result.to_mesh64()
    return mesh.vert_properties[:, :3].copy(), mesh.tri_verts

