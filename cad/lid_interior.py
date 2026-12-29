"""Shared current lid-interior selection; legacy blank components are preserved."""
from parameters import LID_INTERIOR_KEYS
import interior_patterns as ip

def section(p):
    key=LID_INTERIOR_KEYS[p.lid_interior]
    if not key:return None
    from dice_motif_study import study
    with study():return ip.section_for(key)

def apply(lid,p):
    s=section(p)
    return lid if s is None else ip.cut_lid(lid,s,p)

def restored_blank(lid,p):
    """Validate the intended recess and restore its volume for legacy cavity checks."""
    s=section(p)
    if s is None:return lid
    floor=p.lid_roof-ip.DEPTH
    for z in (floor+.015,floor+ip.DEPTH/2,p.lid_roof-.015):
        assert (lid.slice(z)^s).area()<.002,"engraving is not empty"
    assert (s-lid.slice(floor-.015)).area()<.002,"engraving backing lost"
    blank=lid+s.extrude(ip.DEPTH).translate((0,0,floor))
    check=ip.cut_lid(blank,s,p)
    assert (check-lid).volume()+(lid-check).volume()<.006
    return blank
