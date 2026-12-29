"""High-contrast plan view of the exact CAD engraving sections, not a photo."""
from pathlib import Path
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
from shapely.geometry import Polygon
from dice_motif_study import DESIGNS,KEYS,parts

labels=("A  Heritage — original source icons","B  Oversized polyhedral wireframes",
        "C  Bold face-number emblems","D  Inverse-relief facets","E  Hexagonal dice seals")
fig,axes=plt.subplots(5,1,figsize=(15,11.2),facecolor="#f5f7f7")
for ax,key,label in zip(axes,KEYS,labels):
    # 161 x 25 mm flat roof; dark means the actual 0.4 mm-deep recess.
    ax.add_patch(Rectangle((-80.5,-12.5),161,25,facecolor="#daebea",edgecolor="#7a999b",linewidth=.8))
    s=DESIGNS[key]()
    for g in sorted(parts(s),key=lambda g:Polygon(g.exterior).area,reverse=True):
        ax.fill(*np.asarray(g.exterior.coords).T,c="#24494c",linewidth=0)
        for h in g.interiors:ax.fill(*np.asarray(h.coords).T,c="#daebea",linewidth=0)
    ax.set(xlim=(-81,81),ylim=(-13,13),aspect="equal")
    ax.axis("off")
    ax.set_title(label,loc="left",fontsize=15,fontweight="bold",color="#24494c",pad=5)
fig.suptitle("V33 lid interior • five dice motif alternatives",fontsize=22,fontweight="bold",color="#172e31",y=.992)
fig.text(.5,.008,"Plan view at a common scale  |  Dark areas = 0.4 mm recessed engraving",ha="center",color="#355b5e",fontsize=12)
fig.tight_layout(rect=(.025,.025,.975,.965),h_pad=1)
fig.savefig(Path(__file__).resolve().parent.parent/"renders"/"V33-DiceMotifPlan.jpg",dpi=125,facecolor=fig.get_facecolor())
