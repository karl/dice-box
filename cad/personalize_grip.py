"""Personalize the recessed grip of a checked V33 plain exterior.

The lettering is single-line, centred across the mating seam, with the
approved MedievalSharp font and 0.4 mm depth. It is proportional-fit to a
38 x 9.4 mm area; only the grip is cut. Reuse the already verified plain
STLs, rather than rebuilding the pattern, dice seats or magnet geometry.
"""
from pathlib import Path
import argparse,hashlib,re,subprocess,tempfile,json
import numpy as np
from build123d import Compound,export_stl
from build_tile_blanks import letters,name_tools
from selected_wireframe_mesh import ROOT,OUT,read_tris,write_tris,rings,polys,mesh_check,volume
from verify_tile_options import cleanup,cavities
from build_tile_options import PATTERNS
import package_tile_options as package
CHOICES={'regular-hex':'RegularHex',**{a:b[1] for a,b in PATTERNS.items()}}
def dimensions(g):
    v=np.vstack([r for p in polys(g) for r in rings(p)])
    return v.max(0)-v.min(0)
def slug_for(text):
    stem=re.sub(r'[^A-Za-z0-9]+','-',text).strip('-')[:34] or 'Text'
    return stem+'-'+hashlib.sha256(text.encode('utf-8')).hexdigest()[:8]
def get_source(kind,w):
    if kind=='RegularHex':
        plain=OUT/'edge-refinement'/'Plain'
        slow=ROOT/'projects'/f'V33-Plain-10x{w}x2-SlowStart.3mf'
        template=slow if slow.exists() else ROOT/'projects'/f'DiceBox_V33_FlatBase_Hexagons_Hexagons_RegularHex_DiceWireframeNamesBelow_BedBevelGripAngle_10x{w}x2.3mf'
    else:
        plain=OUT/'tile-unwarped'/'models'/kind/'Plain'
        template=ROOT/'projects'/f'V33-Unwarped-{kind}-Plain-10x{w}x2.3mf'
    if not template.is_file() or not all((plain/f'{p}{w}.stl').is_file() for p in ('Base','Lid')):
        raise FileNotFoundError(f'Install the checked plain models for {kind}, {w} mm magnets first.')
    return plain,template
def personalize(text,pattern,w,*,blender='blender'):
    kind=CHOICES[pattern];plain,template=get_source(kind,w)
    outline=letters(text);width,height=dimensions(outline)
    assert width<=38+1e-7 and height<=9.4+1e-7
    print(f'Grip text: {width:.2f} x {height:.2f} mm (0.40 mm deep)',flush=True)
    if height<4.0:print('Warning: this long label may be too fine for a 0.4 mm nozzle; inspect the layer preview.',flush=True)
    slug=slug_for(text);work=OUT/'tile-custom'/slug;dest=work/'models'/kind/'KarlMedieval'
    dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for part in ('Base','Lid'):
            source=plain/f'{part}{w}.stl';target=dest/source.name
            cutter=Path(tmp)/f'{part}.stl'
            assert export_stl(Compound(children=name_tools(outline,part=='Lid')),cutter,tolerance=.005,angular_tolerance=.1)
            subprocess.run([blender,'-b','-t','2','--python',str(ROOT/'cad/apply_grip_text.py'),'--',str(source),str(cutter),str(target)],check=True)
            old,raw=read_tris(source),read_tris(target)
            new=cleanup(raw)
            assert mesh_check(new)==5
            assert np.allclose(old.min((0,1)),new.min((0,1)),atol=.001)
            assert np.allclose(old.max((0,1)),new.max((0,1)),atol=.001)
            assert np.allclose(cavities(old),cavities(new),atol=.004)
            removed=volume(old)-volume(new)
            assert 0<removed<150
            assert abs(volume(new)-volume(raw))<.01
            write_tris(target,new)
            (target.with_suffix('.json')).write_text(json.dumps({'grip':text,'width_mm':float(width),'height_mm':float(height),'material_removed_mm3':removed,'closed_shells':5,'magnet_cavities_unchanged':True},indent=2))
    package.DIR=work;package.RELEASE_PREFIX='V33-Custom'
    return package.package(kind,'KarlMedieval',w,personal_text=text,filename_slug=slug,template=template)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--text',required=True)
    parser.add_argument('--pattern',choices=CHOICES,default='regular-hex')
    parser.add_argument('--magnet-width',type=int,choices=(3,4),default=4)
    p=parser.parse_args();personalize(p.text,p.pattern,p.magnet_width)
