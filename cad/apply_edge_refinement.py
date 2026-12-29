"""Apply checked local subtraction to the actual V33 base STLs in Blender."""
import bpy
from pathlib import Path
from shutil import copyfile
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"cad/exports/v33"
CUT=OUT/"edge-refinement"
b=bpy.ops
b.object.select_all(action="SELECT");b.object.delete(use_global=False)
def imp(p):
    b.wm.stl_import(filepath=str(p));return bpy.context.object
def op(obj,tool,operation):
    bpy.context.view_layer.objects.active=obj
    m=obj.modifiers.new(operation,"BOOLEAN"); m.operation=operation; m.solver="EXACT";m.object=tool
    m.use_hole_tolerant=True
    b.object.modifier_apply(modifier=m.name)
def export(obj,p):
    b.object.select_all(action="DESELECT")
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    b.wm.stl_export(filepath=str(p),export_selected_objects=True)
env=imp(CUT/"LowerEnvelope.stl")
cuts=[imp(CUT/f"GripCut{s}.stl") for s in [-1,1]]
for grip in ["KarlMedieval","Plain"]:
    for w in [3,4]:
        src=(OUT/"grip-study/KarlMedieval_RegularHex_DiceWireframeNamesBelow"/f"Base{w}.stl"
             if grip=="KarlMedieval" else OUT/f"Base_FlatBase_Hexagons_RegularHex{w}.stl")
        obj=imp(src)
        op(obj,env,"INTERSECT")
        for cut in cuts:op(obj,cut,"DIFFERENCE")
        dst=CUT/grip;dst.mkdir(exist_ok=True)
        export(obj,dst/f"Base{w}.stl")
        bpy.data.objects.remove(obj,do_unlink=True)
        lid=(OUT/"grip-study/KarlMedieval_RegularHex_DiceWireframeNamesBelow"/f"Lid{w}.stl"
             if grip=="KarlMedieval" else OUT/f"Lid_Hexagons_Hexagons_RegularHex_DiceWireframeNamesBelow{w}.stl")
        copyfile(lid,dst/f"Lid{w}.stl")
        print(grip,w,"complete",flush=True)
