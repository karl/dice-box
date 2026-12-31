"""Render actual fitted inscription outlines for the font comparison."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch
import numpy as np
from grip import FONTS, outline

def render():
    fig, axes = plt.subplots(5, 2, figsize=(10, 7.3), layout="constrained")
    fig.patch.set_facecolor("#f5f1e8")
    for ax, key in zip(axes.flat, FONTS):
        ax.set_facecolor("#e6ded0")
        ax.set_xlim(-21, 21)
        ax.set_ylim(-6, 6)
        ax.set_aspect("equal")
        ax.set_title(key, fontsize=11, loc="left", color="#302c28")
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_xticks([])
        ax.set_yticks([])
        paths = []
        for polygon in outline("Karl", key).to_polygons():
            vertices = np.vstack([polygon, polygon[0]])
            codes = [MplPath.MOVETO] + [MplPath.LINETO] * (len(polygon) - 1) + [MplPath.CLOSEPOLY]
            paths.append(MplPath(vertices, codes))
        ax.add_patch(PathPatch(MplPath.make_compound_path(*paths), facecolor="#514b40", edgecolor="none"))
    fig.suptitle("Dice box grip fonts  |  Fitted engraving outlines", fontsize=16, color="#302c28")
    fig.savefig(Path(__file__).resolve().parents[1] / "renders/grip-fonts.png", dpi=150)
    plt.close(fig)

if __name__ == "__main__":
    render()
