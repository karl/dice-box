"""Build the current design from parameters, then package both magnet sizes."""
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import numpy as np
import trimesh
import manifold3d as mf
from build123d import export_stl
from parameters import Dimensions, REVISION, design_arguments, from_arguments, slug, hex_size_suffix, lid_interior_suffix
from model import make_base, make_lid, engraving_tools
from dice import make_seats
from texture import surface_mesh, top_cutter_mesh

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/f"cad/exports/v{REVISION}"

def manifold(vertices,faces):
    mesh=mf.Manifold(mf.Mesh(np.asarray(vertices,dtype=np.float32),np.asarray(faces,dtype=np.uint32)))
    if mesh.status()!=mf.Error.NoError or mesh.is_empty():
        raise ValueError(f"Invalid manifold: {mesh.status()}")
    return mesh

def load(path):
    m=trimesh.load_mesh(path)
    return manifold(m.vertices,m.faces)

def native(shape):
    with TemporaryDirectory() as d:
        path=Path(d)/"part.stl"
        assert export_stl(shape,path,tolerance=.005,angular_tolerance=.1)
        return load(path)

def save(m,path):
    assert not m.is_empty() and m.status()==mf.Error.NoError
    t=m.to_mesh()
    mesh=trimesh.Trimesh(t.vert_properties[:,:3],t.tri_verts,process=False)
    assert mesh.is_watertight
    path.parent.mkdir(parents=True,exist_ok=True)
    mesh.export(path)
    print(path.name,round(m.volume(),2),"mm³",flush=True)

def names(p):
    return ("Base_"+slug(p.d4_orientation)+"_"+slug(p.outside_pattern)+hex_size_suffix(p),
            "Lid_"+slug(p.top)+"_"+slug(p.outside_pattern)+hex_size_suffix(p)+lid_interior_suffix(p))

@lru_cache(maxsize=8)
def seats(p):
    return make_seats(p)

@lru_cache(maxsize=8)
def side(p,lid):
    v,f,_=surface_mesh(p,lid)
    return manifold(v,f)

@lru_cache(maxsize=4)
def smooth_base(p,w):
    return native(make_base(p,seats(p)[1],w))

@lru_cache(maxsize=4)
def smooth_lid(p,w):
    return native(make_lid(p,w))

def mesh_pair(p,width):
    """Current assembled geometry in print orientations, including the shaped join."""
    from seam import pair
    bp=replace(p,outside_pattern="none",top="none",lid_interior="none")
    lp=replace(p,outside_pattern="none",top="lorean" if p.top=="lorean" else "none",d4_orientation="point-down",lid_interior="none")
    tp=replace(p,d4_orientation="point-down",lid_interior="none")
    b=smooth_base(bp,width); l=smooth_lid(lp,width)
    if p.outside_pattern=="hexagons":
        b,l=pair(p,b,l)
        b=b^side(replace(tp,top="none"),False)
        l=l^side(replace(tp,top="hexagons" if p.top=="hexagons" else "none"),True)
    if p.top=="hexagons":
        l=l-manifold(*top_cutter_mesh(tp))
    if p.lid_interior!="none":
        from lid_interior import apply
        l=apply(l,p)
    return b,l

def build(p=Dimensions(),output=OUT):
    output=Path(output)
    base_name,lid_name=names(p)
    bp=replace(p,outside_pattern="none",top="none",lid_interior="none")
    for w in (3,4):
        b,l=mesh_pair(p,w)
        save(b,output/(base_name+str(w)+".stl"))
        save(l,output/(lid_name+str(w)+".stl"))
    for d,name in zip(seats(bp)[0],p.dice_names):
        save(native(d),output/(("D4_"+slug(p.d4_orientation)) if name=="D4" else name).__add__(".stl"))
    from package import package
    package(p,output)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    design_arguments(parser)
    build(from_arguments(parser.parse_args()))

