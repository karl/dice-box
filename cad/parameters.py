"""All editable current compact calibrated dimensions, in millimetres.

Coordinate system: X along the seven dice, Z up from the print bed.
Lid is defined in its print orientation and flips about X when assembled.
"""

from dataclasses import dataclass
from math import hypot, sqrt


@dataclass(frozen=True)
class Dimensions:
    texture_cell: float = 5.4
    texture_width: float = 1.2
    texture_depth: float = 0.45
    seam_gap: float = 0.18
    seam_corner_relief: float = 0.12
    seam_band_remove: float = 1.2
    seam_band_add: float = 1.10
    seam_tip_flat: float = 0.30
    seam_extension: float = 1.2
    texture_bed_fade: float = 0.7
    texture_corner_cells: float = 1.4
    top_texture_depth: float = 0.45
    top_texture_edge_inset: float = 0.35
    top_texture_edge_fade: float = 0.7
    d4_flat_clearance: float = 0.65
    length: float = 180.0
    width: float = 33.0
    half_height: float = 14.8
    corner: float = 1.75
    compact_corners: bool = True
    register_corner: float = 4.03
    lip_height: float = 1.2
    lip_inset: float = 1.55
    alignment_clearance: float = 0.3
    lip_tip_bevel: float = 0.3
    lid_entry_bevel: float = 0.41
    lid_roof: float = 2.8
    cavity_length: float = 161.0
    cavity_width: float = 25.0
    lid_stop_depth: float = 1.4
    headroom: float = 0.6
    seat_clearance: float = 0.55
    mouth_flare: float = 0.8
    flare_height: float = 0.8
    grip_depth: float = 1.568
    grip_engraving_depth: float = 0.8  # recess into the flat grip, mm
    grip_half_width: float = 25.553
    grip_start: float = 7.379
    grip_ramp_end: float = 8.947
    grip_break_width: float = 54.8
    magnet_length: float = 10.0
    magnet_thickness: float = 2.0
    magnet_clearance: float = 0.2  # vertical clearance; preserves pause heights
    base_magnet_xy_clearance: float = 0.15
    lid_magnet_xy_clearance: float = 0.10
    seat_lowering: float = 1.0
    magnet_x: float = 83.9
    magnet_y: float = 6.6
    base_magnet_roof: float = 0.4
    lid_magnet_roof: float = 0.6
    test_margin: float = 1.0
    test_taper_height: float = 3.0
    test_taper_slope: float = 0.88
    dice_heights: tuple = (17.2, 16.0, 15.2, 16.4, 16.4, 18.4, 20.0)
    dice_centres: tuple = (-70.8, -51.6, -29.1, -8.0, 15.1, 40.0, 66.8)
    width_reductions: tuple = (0.0, 1.8, 1.5, 1.5, 1.5, 0.5, 0.5)
    fit_target_height: float = 22.0
    long_columns: int = 33
    end_columns: int = 6
    match_rim_phase: bool = True
    free_roof_corner: bool = True
    roof_corner: float = 0.6064403456676017
    dice_names = ("D4", "D6", "D8", "D10", "Percentile", "D12", "D20")
    effective_seat_drops = (-1.0, 0.0, 0.0, -0.5, -0.5, 0.0, -0.9)

    @property
    def columns(self):
        return 2 * (self.long_columns + self.end_columns)

    @property
    def die_top(self):
        return self.lid_plane - self.headroom - self.seat_lowering

    @property
    def end_pitch(self):
        return (self.width - (2 - sqrt(2)) * self.corner) / self.end_columns

    @property
    def fit_floor(self):
        return self.lid_plane - self.headroom - self.fit_target_height

    @property
    def grip_side_run(self):
        """Horizontal run of the grip side bevel at the mating seam."""
        return 1.910

    @property
    def lid_plane(self):
        return 2 * self.half_height - self.lid_roof

    @property
    def long_pitch(self):
        return (self.length - (2 - sqrt(2)) * self.corner) / self.long_columns

    @property
    def mouth_z(self):
        return self.half_height + self.lip_height

    @property
    def rim_offset(self):
        return (
            self.roof_b - self.end_columns / 2 * self.roof_row
            if self.match_rim_phase
            else 0.0
        )

    @property
    def roof_a(self):
        return (self.long_columns / 2 - 0.25) * self.long_pitch

    @property
    def roof_b(self):
        return self.width / 2 - self.corner

    @property
    def roof_pitch(self):
        return self.long_pitch

    @property
    def roof_row(self):
        return sqrt(3) * self.roof_pitch / 2

    @property
    def roof_row_index(self):
        dz = self.upper_bevel_height
        actual = self.half_height - dz + hypot(dz, dz)
        shift = self.rim_offset * self.virtual_pitch / self.roof_pitch
        return round((actual + shift) / (sqrt(3) * self.virtual_pitch / 2) + 0.5)

    @property
    def upper_bevel_height(self):
        return self.corner

    @property
    def virtual_pitch(self):
        return (
            2 * (self.length + self.width) - 8 * self.corner + 4 * sqrt(2) * self.corner
        ) / self.columns


def outer_profile_specs(p, lid):
    c = p.corner
    if lid:
        return [
            (
                0,
                p.length / 2 - p.roof_a,
                p.width / 2 - p.roof_b,
                p.roof_corner,
                p.roof_corner,
            ),
            (c, 0, 0, c, c),
            (6.82, 0, 0, c, c),
            (10.8, 0, 0, c, c),
            (p.half_height, 0, 0, c, c),
        ]
    return [
        (0, 2.282 / 2.16 * 2.71, 2.171 / 2.16 * 2.71, c, c),
        (2.71, 0, 0, c, c),
        (6.82, 0, 0, c, c),
        (10.8, 0, 0, c, c),
        (p.half_height, 0, 0, c, c),
    ]

