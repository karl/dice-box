"""V30: single-plane, equal-width bevels. Keep planar roof regular."""
from dataclasses import dataclass
from math import sqrt, hypot
from bevel_layout import BevelStudy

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

STUDIES={
    "StandardEqual":NarrowBevelStudy(),
    "FineEqual":NarrowBevelStudy(long_columns=44,end_columns=8,corner=1.75,texture_width=.8,texture_cell=4.),
}
