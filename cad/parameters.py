"""All editable V23 compact calibrated dimensions, in millimetres.

Coordinate system: X along the seven dice, Z up from the print bed.
Lid is defined in its print orientation and flips about X when assembled.
"""
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Dimensions:
    revision: int = 23
    honeycomb: bool = True
    texture_cell: float = 5.5  # nominal across flats, fitted to whole circumference
    texture_width: float = 1.1
    texture_depth: float = 0.45
    texture_seam_fade: float = 0.9
    texture_bed_fade: float = 0.7
    points_towards_d4: bool = True
    flip_d20: bool = True  # rotate D20 180 degrees about its vertical axis
    length: float = 180.0
    width: float = 33.0
    half_height: float = 14.8
    # Nominal corner bevel at the centre seam.
    corner: float = 4.03
    lip_height: float = 1.2
    lip_inset: float = 1.55
    alignment_clearance: float = 0.30  # per side
    lip_tip_bevel: float = 0.30
    lid_entry_bevel: float = 0.41
    lid_roof: float = 2.8
    cavity_length: float = 161.0
    cavity_width: float = 25.0
    lid_stop_depth: float = 1.4
    headroom: float = 0.6
    seat_clearance: float = 0.55
    mouth_flare: float = 0.80
    flare_height: float = 0.80
    grip_depth: float = 1.568
    grip_half_width: float = 25.553
    grip_start: float = 7.379
    grip_ramp_end: float = 8.947
    grip_break_width: float = 54.8
    magnet_length: float = 10.0
    magnet_thickness: float = 2.0
    magnet_clearance: float = 0.2
    magnet_x: float = 83.9
    magnet_y: float = 6.6
    base_magnet_roof: float = 0.4
    lid_magnet_roof: float = 0.6
    engraving_depth: float = 0.6
    engraving_scale: float = 0.80
    test_margin: float = 1.0
    test_taper_height: float = 3.0
    test_taper_slope: float = 0.88
    test_bridge_height: float = 0.8
    test_bridge_width: float = 4.0
    # Default dice are sized by their height while resting in the selected orientation.
    dice_names = ("D4", "D6", "D8", "D10", "Percentile", "D12", "D20")
    dice_heights: tuple[float,...] = (17.2, 16.0, 15.2, 16.4, 16.4, 18.4, 20.0)
    dice_centres: tuple[float,...] = (-70.8, -51.6, -29.1, -8.0, 15.1, 40.0, 66.8)
    # First physical fit feedback: total reduction of nominal maximum
    # horizontal span (not per side); apply uniformly to preserve facet angles.
    width_reductions: tuple[float,...] = (0.0, 1.8, 1.5, 1.5, 1.5, 0.5, 0.5)
    # The old bed reference was 8.2 mm for D4/D6/D8, 6.4 mm for the rest.
    # Actual D4 top: 21.5+8.2=29.7; D20: 22.5+6.4=28.9.
    # Relative to the target 27.8 mm (0.6 mm lid clearance), lower the
    # D4 by 1.9 and provisionally lower the resized D20 by 1.1.
    # Second physical fit: raise D10 (and matching percentile) 0.5 mm,
    # and D20 1.0 mm from the V19 seats. Drops are signed: negative raises.
    seat_drops: tuple[float,...] = (1.9, 0., 0., -0.5, -0.5, 0., 0.1)
    plain_d4: bool = True
    fit_target_height: float | None = 22.0
    test_ranges = ((-89, -15.5, 8.2), (-15.5, 89, 6.4))

    @property
    def mouth_z(self): return self.half_height+self.lip_height
    @property
    def lid_plane(self): return 2*self.half_height-self.lid_roof
    @property
    def die_top(self): return self.lid_plane-self.headroom


    @property
    def fit_floor(self):
        return None if self.fit_target_height is None else self.die_top-self.fit_target_height


# Keep previous parameter sets available for archived projects.
V22 = Dimensions(revision=22, honeycomb=False)
V21 = replace(V22, revision=21, dice_centres=(-69.8, -51.6, -29.1, -8.0, 15.1, 40.0, 66.8))
V20 = replace(V22, revision=20, length=208.9892, width=38.932, half_height=16.4,
                 lid_roof=4.4, cavity_length=179.22, cavity_width=32.86,
                 grip_start=8.979, grip_ramp_end=10.547, magnet_x=97.4395,
                 magnet_y=10.0, engraving_scale=1.0,
                 dice_centres=(-77, -53, -28, -3, 22.5, 48.5, 76))
V19 = replace(V20, revision=19, seat_drops=(1.9, 0., 0., 0., 0., 0., 1.1))
V18 = replace(V20, revision=18, flip_d20=False, seat_drops=V19.seat_drops)
V17 = replace(V20, revision=17, points_towards_d4=False, flip_d20=False, seat_drops=V19.seat_drops)
V16 = replace(V20, revision=16, points_towards_d4=False, flip_d20=False,width_reductions=(0.,)*7, seat_drops=(0.,)*7,
                 plain_d4=False, fit_target_height=None)

