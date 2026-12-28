"""V31 corner experiments: balanced diagonal and pitch-locked miter cap."""
from parameters import CornerRefine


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
