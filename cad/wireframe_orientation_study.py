"""Mix-and-match V33 dice engraving angle study, 3 options per die.

A = current refined V33 projection. B/C are new candidate orientations.
No default, geometry or 3MF is selected or changed by running this study.
"""
from pathlib import Path
import json
import math
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation, Slerp
from scipy.optimize import linprog
from wireframe_geometry import canonical_vertices, project_edges

NAMES=("D4","D6","D8","D10","D100","D12","D20")
CENTRES=(-70.8,-51.6,-29.1,-8.0,15.1,40.0,66.8)
ALPHABET="ABC"
Q=math.degrees(math.atan(1/math.sqrt(2)))
D12_FACE=math.degrees(math.atan(2/(1+math.sqrt(5))))
OPTIONS=(
    ((20,12,192),(-45,Q,30),(0,0,45)),
    ((25,-29,20),(45,-Q,30),(20,-38,0)),
    ((26,16,15),(45,-Q,-30),(0,0,0)),
    ((18,62,-13),(0,72,90),(0,0,0)),
    ((32,69,18),(0,0,18),(0,72,0)),
    ((0,D12_FACE,-18),(0,0,0),(0,20,18)),
    ((21,12,10),(0,0,0),(-135,Q,-127.76124390703504)),
)
LABELS=(
    ("Tilted","Point-on","Edge-on"),
    ("Tilted","Isometric","Low angle"),
    ("Tilted","Face-on","Point-on"),
    ("Tilted","Upright kite","Pole-on"),
    ("Tilted","Pole-on","Sideways kite"),
    ("Face-on","Edge-on","Tilted"),
    ("Tilted","Edge-on","Face-on"),
)
RECOMMENDED="BBCBBAB"
SELECTED="ACMAACA"
D8_BLEND=.65

def blended_d8():
    """Shortest view interpolation, considering octahedral symmetry."""
    a,b=Rotation.from_euler("xyz",OPTIONS[2][:2],degrees=True)
    equiv=b*Rotation.create_group("O")
    closest=equiv[(a.inv()*equiv).magnitude().argmin()]
    return tuple(Slerp([0,1],Rotation.concatenate([a,closest]))(D8_BLEND).as_euler("xyz",degrees=True))

def selection_angles(selection):
    selection=validate_selection(selection)
    return tuple(blended_d8() if c=="M" else OPTIONS[i][ALPHABET.index(c)]
                 for i,c in enumerate(selection))
STROKE=.9
DEPTH=.4

def validate_selection(s):
    s=s.upper()
    if len(s)!=7 or any(c not in ALPHABET and not (i==2 and c=="M") for i,c in enumerate(s)):
        raise ValueError("Choose seven letters A/B/C in D4, D6, D8, D10, D100, D12, D20 order (M is D8 blend only).")
    return s

def projected(i,j):
    return project_edges(canonical_vertices()[i], OPTIONS[i][j], 13.4 if i==0 else 16.6,17.1)

def min_inradius(faces):
    radii=[]
    for poly in faces:
        eq=ConvexHull(poly).equations
        result=linprog([0,0,-1],A_ub=np.c_[eq[:,:2],np.ones(len(eq))],
                       b_ub=-eq[:,2],bounds=[(None,None),(None,None),(0,None)],method="highs")
        radii.append(result.x[2])
    return min(radii)

def combined_wireframe(selection):
    """Return actual CAD engraving geometry, with the V33 cleanup and stroke."""
    from dice_motif_study import place, clean, true_projection, STROKE
    from interior_patterns import stroke
    angles=selection_angles(selection)
    return place([clean(stroke(true_projection(v,a,
                                                13.4 if i==0 else 16.6,17.1)[1],STROKE),
                        min_hole=.50)
                  for i,(v,a) in enumerate(zip(canonical_vertices(),angles))])

def svg_path(segments):
    def fmt(x):
        return f"{x:.2f}".rstrip("0").rstrip(".") or "0"
    return " ".join(f"M{fmt(a[0])},{fmt(-a[1])}L{fmt(b[0])},{fmt(-b[1])}" for a,b in segments)

def preview_data():
    return [[{"label":LABELS[i][j],"path":svg_path(projected(i,j)[1])}
             for j in range(3)] for i in range(7)]

def render():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    root=Path(__file__).resolve().parent.parent
    fig=plt.figure(figsize=(10.2,12.8),facecolor="#f7f8f8")
    gs=fig.add_gridspec(8,4,width_ratios=(.57,1,1,1),height_ratios=[1]*7+[1.15],
                        left=.055,right=.975,top=.885,bottom=.04,hspace=.32,wspace=.12)
    fig.text(.065,.962,"Dice lid • orientation study",fontsize=26,weight="bold",color="#173337")
    fig.text(.065,.928,"A = current V33   |   B/C = alternative views   |   green = recommended",fontsize=12,color="#385a5c")
    for j,c in enumerate(ALPHABET):
        fig.text([.32,.585,.84][j],.899,c,ha="center",fontsize=15,weight="bold",color="#173337")
    for i,name in enumerate(NAMES):
        lab=fig.add_subplot(gs[i,0]);lab.axis("off")
        lab.text(.06,.5,name,fontsize=19,weight="bold",color="#173337",va="center")
        for j,c in enumerate(ALPHABET):
            ax=fig.add_subplot(gs[i,j+1])
            rec=c==RECOMMENDED[i]
            if rec:
                ax.add_patch(Rectangle((-10.5,-10.5),21,21,facecolor="#e1f1e9",edgecolor="#3f8a62",linewidth=1.2,zorder=-2))
            for seg in projected(i,j)[1]:
                ax.plot(*seg.T,color="#21474b",lw=3.0,solid_capstyle="round")
            ax.set(aspect="equal",xlim=(-11.2,11.2),ylim=(-11.2,11.2))
            ax.set_title(LABELS[i][j],fontsize=10.5,color="#285a3d" if rec else "#42595a",pad=2,weight="bold" if rec else "normal")
            ax.axis("off")
    ax=fig.add_subplot(gs[7,:]);ax.set(xlim=(-83,83),ylim=(-14,14),aspect="equal");ax.axis("off")
    ax.add_patch(Rectangle((-80.5,-12.5),161,25,facecolor="#e3eeeb",edgecolor="#88a7a5",lw=1.3))
    for i,c in enumerate(RECOMMENDED):
        for seg in projected(i,ALPHABET.index(c))[1]:
            ax.plot(seg[:,0]+CENTRES[i],seg[:,1],color="#21474b",lw=1.7,solid_capstyle="round")
    ax.set_title("Recommended combination:  "+" · ".join(RECOMMENDED),fontsize=13,weight="bold",color="#173337",pad=10)
    fig.savefig(root/"renders"/"V33-WireframeOrientationStudy.jpg",dpi=180)
    plt.close(fig)

if __name__=="__main__":
    render()
    print(json.dumps(preview_data(),separators=(",",":")))
