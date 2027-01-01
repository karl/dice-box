"""Independent fit-test holders with the same pocket tools as the full case.

Each measured die has its own pocket.
"""

from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from build123d import Pos, export_stl
from dice import make_seats
from geometry import box, solid, volume
from model import fit_mask
from parameters import Dimensions

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Holder:
    key: str
    name: str
    shape: object
    die: object


def make_holders(p, dice=None, tools=None):
    if dice is None or tools is None:
        dice, tools = make_seats(p)
    specs = [
        (0, "D4", "D4 - sloped flat face"),
        (1, "D6", "D6"),
        (2, "D8", "D8"),
        (3, "D10", "D10"),
        (4, "D100", "D100"),
        (5, "D12", "D12"),
        (6, "D20", "D20"),
    ]
    out = []
    for i, key, name in specs:
        z = p.fit_floor
        blank = box(60, 60, z, p.mouth_z, p.dice_centres[i])
        mask, _ = fit_mask(p, tools[i], blank, z)
        shape = solid(blank.intersect(mask).cut(tools[i]), name)
        bb = shape.bounding_box()
        transform = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -z)
        shape = transform * shape
        die = transform * dice[i]
        assert shape.is_valid and abs(shape.bounding_box().min.Z) < 1e-6
        assert volume(shape.intersect(die)) < 1e-5, name
        assert abs(shape.bounding_box().max.Z - (p.mouth_z - z)) < 1e-5
        shape.label = name
        out.append(Holder(key, name, shape, die))
    return out


def layout(holders, gap=7):
    """Centred two-row layout, with a 7 mm bounding-box gap."""
    out = []
    split = (len(holders) + 1) // 2
    rows = [r for r in (holders[:split], holders[split:]) if r]
    heights = [max(h.shape.bounding_box().size.Y for h in row) for row in rows]
    total_y = sum(heights) + gap * (len(rows) - 1)
    y = total_y / 2
    for row, height in zip(rows, heights):
        widths = [h.shape.bounding_box().size.X for h in row]
        x = -(sum(widths) + gap * (len(row) - 1)) / 2
        for h, w in zip(row, widths):
            transform = Pos(x + w / 2, y - height / 2, 0)
            out.append(Holder(h.key, h.name, transform * h.shape, transform * h.die))
            x += w + gap
        y -= height + gap
    return out


if __name__ == "__main__":
    from fit_package import package

    p = Dimensions()
    holders = make_holders(p)
    with TemporaryDirectory() as tmp:
        for h in holders:
            assert export_stl(
                h.shape,
                Path(tmp) / (h.key + ".stl"),
                tolerance=0.005,
                angular_tolerance=0.1,
            )
        package(tmp, holders)
