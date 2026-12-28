"""V31 corner experiments: balanced diagonal and pitch-locked miter cap."""
from dataclasses import dataclass
from narrow_bevel import NarrowBevelStudy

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

STUDIES={
    "BalancedFine":CornerRefine(long_columns=44,end_columns=8,corner=1.75,texture_width=.8,texture_cell=4.),
    "TaperedFine":CornerRefine(long_columns=44,end_columns=8,corner=1.75,texture_width=.8,texture_cell=4.,
                              roof_corner=.946,lock_long_pitch=True),
    "LockedFine":CornerRefine(long_columns=44,end_columns=8,corner=1.75,texture_width=.8,texture_cell=4.,
                             roof_corner=1.75,lock_long_pitch=True,corner_cap=True),
}


def cap_normal_offset(p,sx,sy):
    from math import sqrt
    norm=sqrt(2+p.cap_slope**2)
    return (sx/norm,sy/norm,-p.cap_slope/norm),(p.roof_a+p.roof_b-p.cap_run)/norm


def cap_factor(p,x,y,z):
    """Texture fades to smooth analytical surface near only the four upper corners."""
    threshold=p.roof_a+p.roof_b-p.cap_run
    distance=threshold+p.cap_slope*z-abs(x)-abs(y)
    return max(0.,min(1.,distance/p.cap_fade))
