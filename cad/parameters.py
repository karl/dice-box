"""All editable current compact calibrated dimensions, in millimetres.

Coordinate system: X along the seven dice, Z up from the print bed.
Lid is defined in its print orientation and flips about X when assembled.
"""
from dataclasses import dataclass
from math import sqrt, hypot

# Historical style keys remain stable for reproducing their files.
DEFAULT_LID_INTERIOR = "wireframe-names-below"
LID_INTERIOR_KEYS = {
    "none": "", "wireframe": "DiceWireframeSelected",
    "wireframe-refined": "DiceWireframeRefined",
    "wireframe-names-below": "DiceWireframeNamesBelow",
    "wireframe-names-inset": "DiceWireframeNamesInset",
    "wireframe-names-side": "DiceWireframeNamesSide",
    "wireframe-original": "DiceWireframe", "heritage": "DiceHeritage",
    "face-numbers": "DiceFaceNumbers", "carved": "DiceCarved",
    "hex-seals": "DiceHexSeals", "dice-motifs": "DiceMotifs",
    "celtic": "CelticKnotwork", "topography": "Topography",
}


@dataclass(frozen=True)
class LegacyDimensions:
    lid_interior: str = "none"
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
        if self.lid_interior not in LID_INTERIOR_KEYS:
            raise ValueError(f"Unknown lid interior: {self.lid_interior}")
        for value, choices in ((self.d4_orientation, ("point-down", "flat-base")),
                               (self.outside_pattern, ("none", "hexagons")),
                               (self.top, ("none", "hexagons", "lorean"))):
            if value not in choices:
                raise ValueError(f"{value!r} must be one of {choices}")

    @property
    def grip_side_run(self):
        """Horizontal run of the grip side bevel at the mating seam."""
        return 1.910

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


@dataclass(frozen=True)
class BevelStudy(LegacyDimensions):
    study_style: str = "aligned"
    long_columns: int = 34
    end_columns: int = 6
    corner: float = 2.5
    top: str = "hexagons"
    seam_corner_relief: float = .12

    @property
    def columns(self):return 2*(self.long_columns+self.end_columns)
    @property
    def virtual_pitch(self):
        return (2*(self.length+self.width)-8*self.corner+4*sqrt(2)*self.corner)/self.columns
    @property
    def roof_a(self):return self.length/2-2.8625
    @property
    def roof_pitch(self):return self.roof_a/(self.long_columns/2+.25)
    @property
    def roof_row(self):return sqrt(3)*self.roof_pitch/2
    @property
    def roof_b(self):return self.end_columns/2*self.roof_row
    @property
    def roof_row_index(self):
        # Match a full cell-centre row at the roof while preserving the
        # unchanged z metric next to the mating seam.
        dz=2.71
        inset=self.width/2-self.roof_b if self.study_style=="aligned" else 2.717
        actual=self.half_height-dz+hypot(dz,inset)
        return round(actual/(sqrt(3)*self.virtual_pitch/2)+.5)
    @property
    def long_pitch(self):return (self.length-(2-sqrt(2))*self.corner)/self.long_columns
    @property
    def end_pitch(self):return (self.width-(2-sqrt(2))*self.corner)/self.end_columns

@dataclass(frozen=True)
class NarrowBevelStudy(BevelStudy):
    narrow_bevel: bool = True
    match_rim_phase: bool = True

    @property
    def upper_bevel_height(self):return self.corner
    @property
    def roof_a(self):return self.length/2-self.corner
    @property
    def roof_b(self):return self.width/2-self.corner
    @property
    def rim_offset(self):
        return self.roof_b-self.end_columns/2*self.roof_row if self.match_rim_phase else 0.
    @property
    def roof_row_index(self):
        dz=self.upper_bevel_height
        actual=self.half_height-dz+hypot(dz,dz)
        shift=self.rim_offset*self.virtual_pitch/self.roof_pitch
        return round((actual+shift)/(sqrt(3)*self.virtual_pitch/2)+.5)

@dataclass(frozen=True)
class CornerRefine(NarrowBevelStudy):
    free_roof_corner: bool = True
    roof_corner: float = 2.0
    lock_long_pitch: bool = False
    corner_cap: bool = False
    # Dimensions of the triangular corner relief, in print orientation.
    cap_run: float = 4.0
    cap_slope: float = 1.7
    cap_fade: float = .6

    @property
    def roof_a(self):
        if self.lock_long_pitch:
            return (self.long_columns/2-.25)*self.long_pitch
        return super().roof_a

    @property
    def roof_pitch(self):
        return self.long_pitch if self.lock_long_pitch else super().roof_pitch

@dataclass(frozen=True)
class V32Dimensions(CornerRefine):
    """V32 production default: the approved V31 tapered fine honeycomb."""
    long_columns: int = 44
    end_columns: int = 8
    corner: float = 1.75
    texture_cell: float = 4.
    texture_width: float = .8
    roof_corner: float = .946
    lock_long_pitch: bool = True


@dataclass(frozen=True)
class StandardHexDimensions(V32Dimensions):
    """V33: raise the D4 and D20 seating planes 1 mm after physical fit feedback."""
    d4_flat_drop: float = -1.0
    seat_drops: tuple[float,...] = (.9,0.,0.,-.5,-.5,0.,-.9)

    @property
    def measured_seat_raise(self):
        # Physical dice sat ~1 mm lower than intended in the V32 seats.
        # Keep their calibrated XY profiles; this is used only to model
        # the observed top-height offset in lid-clearance verification.
        return (1.,0.,0.,0.,0.,0.,1.)


@dataclass(frozen=True)
class LargeHexDimensions(StandardHexDimensions):
    """Optional ~1.5x honeycomb; same box and calibrated interior.

    Even counts retain phase on all four roof edges. Six end columns
    are slightly narrower than the thirty long-face columns to fit the
    fixed 33 mm width without an undersized or visibly warped corner.
    The roof diagonal bevel is retuned to the same developed-height
    criterion as the approved tapered fine design.
    """
    long_columns: int = 30
    end_columns: int = 6
    texture_cell: float = 6.
    texture_width: float = 1.2
    roof_corner: float = .47085332011143954


@dataclass(frozen=True)
class RegularHexDimensions(LargeHexDimensions):
    """Refined larger cells: let the bottom row crop, not stretch.

    An odd 33-column long face and six-column end face fit the developed
    wall height almost exactly. The regular roof lattice is phase-shifted
    by half a pitch for the odd long count; all four edges still align.
    """
    lid_interior: str = DEFAULT_LID_INTERIOR
    long_columns: int = 33
    texture_cell: float = 5.4
    roof_corner: float = 1.75*sqrt(2) - (90-(33/2-.25)*(180-(2-sqrt(2))*1.75)/33)


def lid_interior_suffix(p):
    key=LID_INTERIOR_KEYS[p.lid_interior]
    return "_"+key if key else ""


def hex_size_suffix(p):
    if isinstance(p, RegularHexDimensions):return "_RegularHex"
    return "_LargeHex" if isinstance(p, LargeHexDimensions) else ""


# One shared default for every current CAD/CLI entry point. Historical
# profiles keep their names, dimensions, and output suffixes.
DEFAULT_HEX_SIZE = "regular"
HEX_SIZE_DIMENSIONS = {
    "standard": StandardHexDimensions,
    "large": LargeHexDimensions,
    "regular": RegularHexDimensions,
}
HEX_SIZE_CHOICES = tuple(HEX_SIZE_DIMENSIONS)
Dimensions = HEX_SIZE_DIMENSIONS[DEFAULT_HEX_SIZE]


def dimensions_for_hex_size(size=DEFAULT_HEX_SIZE, **kwargs):
    return HEX_SIZE_DIMENSIONS[size](**kwargs)


def outer_profile_specs(p,lid):
    """Shared shell/texture section dimensions: z, X/Y inset, X/Y chamfer.

    The current lid uses the selected tapered diagonal bevel. Historical
    profiles remain available to reproduce earlier studies.
    """
    if lid and getattr(p,"narrow_bevel",False):
        # A single plane per edge; tapered studies set the roof insets and corner.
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


REVISION = 33
# Default font when optional personalised grip lettering is requested.
DEFAULT_GRIP_FONT = "Medieval"

def design_arguments(parser):
    default = Dimensions()
    parser.add_argument("--d4", choices=["point-down", "flat-base"], default=default.d4_orientation)
    parser.add_argument("--outside", choices=["none", "hexagons"], default=default.outside_pattern)
    parser.add_argument("--top", choices=["none", "hexagons", "lorean"], default=default.top)
    parser.add_argument("--hex-size", choices=HEX_SIZE_CHOICES, default=DEFAULT_HEX_SIZE)
    parser.add_argument("--lid-interior", choices=LID_INTERIOR_KEYS, default=None,
                        help="interior pattern; RegularHex defaults to wireframe names below (A), historical sizes to none")

def from_arguments(args):
    kw={} if args.lid_interior is None else {"lid_interior":args.lid_interior}
    return dimensions_for_hex_size(args.hex_size, d4_orientation=args.d4, outside_pattern=args.outside, top=args.top, **kw)

def slug(value):
    return "".join(part.capitalize() for part in value.split("-"))

