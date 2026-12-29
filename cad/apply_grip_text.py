"""Blender helper: engrave a single pre-generated cutter in a plain STL."""
import sys,bpy
from pathlib import Path
b=bpy.ops
source,cutter,target=map(Path,sys.argv[sys.argv.index('--')+1:])
b.object.select_all(action='SELECT');b.object.delete(use_global=False)
b.wm.stl_import(filepath=str(source));obj=bpy.context.object
b.wm.stl_import(filepath=str(cutter));tool=bpy.context.object
bpy.context.view_layer.objects.active=obj
m=obj.modifiers.new('Personalised grip','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=tool;m.use_hole_tolerant=True
b.object.modifier_apply(modifier=m.name)
b.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
b.wm.stl_export(filepath=str(target),export_selected_objects=True)
