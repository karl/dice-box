"""V30: single-plane, equal-width bevels. Keep planar roof regular."""
from parameters import NarrowBevelStudy


STUDIES={
    "StandardEqual":NarrowBevelStudy(),
    "FineEqual":NarrowBevelStudy(long_columns=44,end_columns=8,corner=1.75,texture_width=.8,texture_cell=4.),
}
