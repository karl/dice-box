"""All editable current compact calibrated dimensions, in millimetres.

Coordinate system: X along the seven dice, Z up from the print bed.
Lid is defined in its print orientation and flips about X when assembled.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Dimensions:
    d4_orientation: str = "flat-base"
    outside_pattern: str = "hexagons"
    top: str = "lorean"
    texture_cell: float = 5.5  # nominal across flats, fitted to whole circumference
    texture_width: float = 1.1
    texture_depth: float = 0.45
    seam_gap: float = 0.18  # vertical fit clearance, hidden in the V-groove
    seam_corner_relief: float = 0.06  # extra local vertical clearance at short ends
    seam_band_remove: float = 1.20
    seam_band_add: float = 0.95
    seam_extension: float = 1.20
    texture_bed_fade: float = 0.7
    texture_corner_cells: float = 1.4
    top_texture_depth: float = 0.45
    top_texture_edge_inset: float = 0.35
    top_texture_edge_fade: float = 0.7
    d4_flat_clearance: float = 0.65  # +0.25 per side after physical fit feedback
    d4_flat_tilt: bool = True  # triangular face rests on a slope, face toward D6 vertical
    d4_flat_drop: float = 0.0
    length: float = 180.0
    width: float = 33.0
    half_height: float = 14.8
    # Nominal corner bevel at the centre seam.
    corner: float = 2.5
    # Constant narrow outer profile; keep the calibrated internal register.
    compact_corners: bool = True
    register_corner: float = 4.03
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
    fit_target_height: float = 22.0

    def __post_init__(self):
        for value, choices in ((self.d4_orientation, ("point-down", "flat-base")),
                               (self.outside_pattern, ("none", "hexagons")),
                               (self.top, ("none", "hexagons", "lorean"))):
            if value not in choices:
                raise ValueError(f"{value!r} must be one of {choices}")

    @property
    def effective_seat_drops(self):
        return (self.d4_flat_drop, *self.seat_drops[1:]) if self.d4_orientation == "flat-base" else self.seat_drops

    @property
    def mouth_z(self): return self.half_height+self.lip_height
    @property
    def lid_plane(self): return 2*self.half_height-self.lid_roof
    @property
    def die_top(self): return self.lid_plane-self.headroom


    @property
    def fit_floor(self):
        return self.die_top-self.fit_target_height


def outer_profile_specs(p,lid):
    """Shared shell/texture section dimensions: z, X/Y inset, X/Y chamfer.

    The current design uses the selected 2.5 mm outer chamfer through the entire height.
    The original profile is retained only for reproducing the V25 study.
    """
    if lid and getattr(p,"narrow_bevel",False):
        # A single plane per edge, with equal horizontal and vertical inset.
        c=p.corner
        return [(0,p.length/2-p.roof_a,p.width/2-p.roof_b,getattr(p,"roof_corner",c),getattr(p,"roof_corner",c)),(c,0,0,c,c),(6.82,0,0,c,c),(10.8,0,0,c,c),(p.half_height,0,0,c,c)]
    start=(0,2.8625,2.717,5.51,5.23) if lid else (0,2.275,2.156,6.69,6.34)
    if lid and getattr(p,"study_style",None)=="aligned":
        # Match the roof width exactly to an integer number of regular
        # hexagon rows; preserve the bevel taper and mechanical datums.
        dy=p.width/2-p.roof_b
        start=(start[0],start[1],dy,start[3],start[4])
        shoulder_dy=2.171*dy/2.717
    else:shoulder_dy=2.171
    specs=[start,(.55,2.282,shoulder_dy,6.09,5.77),(2.71,0,0,8.37,7.94),
           (6.82,0,0,p.corner,p.corner),(p.half_height,0,0,p.corner,p.corner)]
    if p.compact_corners:
        # Constant corner width through the bevel keeps the original
        # face metric in the horizontal direction, avoiding the broad shoulder.
        specs=[(z,dx,dy,p.corner,p.corner) for z,dx,dy,_,_ in specs]
    return specs


REVISION = 28

def design_arguments(parser):
    default = Dimensions()
    parser.add_argument("--d4", choices=["point-down", "flat-base"], default=default.d4_orientation)
    parser.add_argument("--outside", choices=["none", "hexagons"], default=default.outside_pattern)
    parser.add_argument("--top", choices=["none", "hexagons", "lorean"], default=default.top)

def from_arguments(args):
    return Dimensions(d4_orientation=args.d4, outside_pattern=args.outside, top=args.top)

def slug(value):
    return "".join(part.capitalize() for part in value.split("-"))
