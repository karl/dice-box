"""Derive magnet widths from the same verified exterior, replacing only sealed cavities."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from selected_wireframe_mesh import OUT,read_tris,write_tris,mesh_check,volume
from verify_tile_options import verify,cleanup
from pathlib import Path
import json,sys
DIR=OUT/'tile-patterns'
def shells(t):
    v,iv=np.unique(t.reshape(-1,3),axis=0,return_inverse=True);f=iv.reshape(-1,3)
    e=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
    _,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),len(v))),directed=False)
    return [t[lab[f[:,0]]==i] for i in np.unique(lab)]
def swap(folder,part):
    source=read_tris(folder/f'{part}4.stl')
    dst=read_tris(DIR/'blanks'/folder.name/f'{part}3.stl')
    ext=[x for x in shells(source) if volume(x)>0];cav=[x for x in shells(dst) if volume(x)<0]
    assert len(ext)==1 and len(cav)==4
    new=np.concatenate(ext+cav)
    assert mesh_check(new)==5
    p=folder/f'{part}3.stl';write_tris(p,new);verify(p)
if __name__=='__main__':
    for name in sys.argv[1:]:
        for grip in ('KarlMedieval','Plain'):
            folder=DIR/'models-straight'/name/grip
            for part in ('Base','Lid'):
                p=folder/f'{part}4.stl'
                if not p.exists():continue
                try:
                    if not p.with_suffix(".json").exists():verify(p)
                    if not (folder/f"{part}3.json").exists():swap(folder,part)
                except Exception as ex:print('FAILED',p,repr(ex),flush=True)
