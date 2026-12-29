"""Apply the single intrinsic tile-skin envelope to mechanically unchanged blanks."""
import bpy,bmesh,sys,json
from pathlib import Path
from mathutils import Matrix
ROOT=Path(__file__).resolve().parent.parent
OLD=ROOT/'cad/exports/v33/tile-patterns'
DIR=ROOT/'cad/exports/v33/tile-unwarped'
b=bpy.ops
b.object.select_all(action='SELECT');b.object.delete(use_global=False)
def imp(p):
    b.wm.stl_import(filepath=str(p));return bpy.context.object
def dup(o):
    n=o.copy();n.data=o.data.copy();bpy.context.collection.objects.link(n);return n
def delete(o):bpy.data.objects.remove(o,do_unlink=True)
def op(obj,tool,operation):
    bpy.context.view_layer.objects.active=obj
    m=obj.modifiers.new(operation,"BOOLEAN");m.operation=operation;m.solver="EXACT";m.object=tool;m.use_hole_tolerant=True
    b.object.modifier_apply(modifier=m.name)
def vol(o):
    bm=bmesh.new();bm.from_mesh(o.data);v=bm.calc_volume(signed=True);bm.free();return v
def export(obj,p):
    b.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    b.wm.stl_export(filepath=str(p),export_selected_objects=True)
def rotate_lid(o):o.data.transform(Matrix(((1,0,0,0),(0,-1,0,0),(0,0,-1,29.6),(0,0,0,1))))
opts=['Triangles','Rhombi','OctagonDiamond','Masonry','Herringbone']
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args:opts=[s for s in opts if s in args]
for kind in opts:
    folder=DIR/'tools'/kind
    tools={p.stem:imp(p) for p in folder.glob('*.stl')}
    for grip in ['KarlMedieval','Plain']:
        w=4;dest=DIR/'models'/kind/grip;dest.mkdir(exist_ok=True,parents=True)
        blank=OLD/'blanks'/grip
        base=imp(blank/f'Base{w}.stl');lid=imp(blank/f'Lid{w}.stl');rotate_lid(lid)
        op(base,tools['BaseRemove'],'DIFFERENCE');op(lid,tools['LidRemove'],'DIFFERENCE')
        print(kind,grip,'mating seam restored',flush=True)
        op(base,tools['UnifiedEnvelope'],'INTERSECT')
        print(kind,grip,'base wrap',flush=True)
        op(lid,tools['UnifiedEnvelope'],'INTERSECT')
        print(kind,grip,'lid wrap',flush=True)
        if grip=='KarlMedieval':
            collision=[]
            for lift in [0.,.5,2.]:
                test=dup(lid);test.location.z=lift;bpy.context.view_layer.update()
                op(test,base,'INTERSECT');collision.append([lift,abs(vol(test))]);delete(test)
            (dest/'assembly.json').write_text(json.dumps(collision));print(kind,'assembly overlap mm3',collision,flush=True)
        print(kind,grip,'volume',vol(base),vol(lid),flush=True)
        rotate_lid(lid);export(base,dest/'Base4.stl');export(lid,dest/'Lid4.stl')
        delete(base);delete(lid)
    for o in tools.values():delete(o)
