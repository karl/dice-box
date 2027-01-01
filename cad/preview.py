"""Draw a lid comparison directly from the printable meshes."""

from textwrap import fill

import numpy as np
from textures import TEXTURES
from build import PATTERNS, ROOT
from fantasy_patterns import PATTERNS as FANTASY
from matplotlib.font_manager import findfont
from PIL import Image, ImageDraw, ImageFont
from selected_wireframe_mesh import read_tris


def render():
    rows = list(PATTERNS.items()) + [("inside", "RegularHex")]
    image = Image.new("RGB", (2800, 490 * len(rows) + 70), "#f3f1e9")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(findfont("DejaVu Sans"), 43)
    for i, (label, kind) in enumerate(rows):
        y = 280 + i * 490
        title = {"TheMinotaursMaze": "The Minotaur’s Maze", "SmugglersHollow": "Smuggler’s Hollow",
                 "CryptOfTheHollowKing": "Crypt of the Hollow King"}.get(kind, label.replace("-", " ").capitalize())
        draw.multiline_text(
            (56, y),
            fill(title, width=15),
            fill="#1a3c42",
            font=font,
            anchor="lm",
        )
        t = read_tris(ROOT / "cad/models" / kind / "Lid4.stl").astype(float)
        if label != "inside":
            t[:, :, 1:] *= -1
        normals = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        normals /= np.linalg.norm(normals, axis=1)[:, None]
        facing = np.flatnonzero(normals[:, 2] > 0)
        pts = t[:, :, :2] * [12.5, -12.5] + [1600, y]
        ordered = facing[np.argsort(t[facing, :, 2].mean(1))]
        if kind == "ChainmailRaised":
            # Project the ring shadows onto the 0.4 mm lower floor before
            # drawing the ring tops, leaving the exposed background untinted.
            tops = ordered[np.all(abs(t[ordered, :, 2]) < 1e-5, axis=1)]
            ordered = ordered[~np.isin(ordered, tops)]
        for j in ordered:
            light = max(0, normals[j] @ [-0.55, 0.56, 0.62])
            shade = 0.42 + 0.8 * light
            # Down-looking orthographic views cannot see vertical groove
            # walls; approximate ambient occlusion at the recessed floor.
            if kind != "ChainmailRaised" and kind in FANTASY.values() and abs(t[j, :, 2].mean() + .4) < .025:
                shade *= .52
            if kind in ("RaisedWyrmhide", "AncientDragon") or kind in TEXTURES:
                shade *= 1 - .38 * min(.8, -t[j, :, 2].mean())
            if label == "inside" and t[j, :, 2].max() < 2.75:
                shade *= 0.38
            draw.polygon(
                list(map(tuple, pts[j])),
                fill=tuple(int(c * shade) for c in (46, 124, 130)),
            )
        if kind == "ChainmailRaised":
            for offset, shade in [((4.44, 4.52), .55), ((0, 0), .916)]:
                for j in tops:
                    draw.polygon(list(map(tuple, pts[j] + offset)),
                                 fill=tuple(int(c * shade) for c in (46, 124, 130)))
    target = ROOT / "renders/exteriors.png"
    target.parent.mkdir(exist_ok=True)
    image.resize((1400, image.height // 2), Image.Resampling.LANCZOS).save(target)


if __name__ == "__main__":
    render()

