"""Selectable V33 exterior tile build — unwarped roof / upper bevel revision.

Run from repository root with the normal CAD environment and Blender 4.2+.
Choose pattern and name independently; checked plain meshes are reused for
fast personalisation. Use --rebuild to regenerate alternative tile geometry.
"""
from pathlib import Path
import argparse,subprocess,sys
ROOT=Path(__file__).resolve().parent.parent
PATTERNS={'triangles':('A','Triangles'),'rhombi':('B','Rhombi'),
          'octagon-diamond':('C','OctagonDiamond'),'masonry':('D','Masonry'),
          'herringbone':('E','Herringbone')}
def run(*args):subprocess.run(args,cwd=ROOT,check=True)
def rebuild(chosen, reuse_blanks=False):
    """Regenerate the release matrix for the selected alternative patterns."""
    if not reuse_blanks:run(sys.executable,'cad/build_tile_blanks.py')
    for k,name in chosen:
        run(sys.executable,'cad/tile_unwarped.py','--pattern',k)
        folder=ROOT/'cad/exports/v33/tile-unwarped/models'/name
        for pth in folder.glob('*/*.json'):pth.unlink()
        run('blender','-b','--python','cad/apply_unwarped_tiles.py','--',name)
        run(sys.executable,'cad/finish_unwarped_tiles.py',name)
        # Only repair base beds that failed the strict digital check. The
        # repair replaces the 0.003 mm bottom tessellation, not the pattern.
        if not all((folder/g/'Base4.json').exists() for g in ['KarlMedieval','Plain']):
            run('blender','-b','--python','cad/repair_unwarped_bed.py','--',name)
            run(sys.executable,'cad/finish_unwarped_tiles.py',name)
        for grip in ['KarlMedieval','Plain']:
            for part in ['Base','Lid']:
                for w in [3,4]:assert (folder/grip/f'{part}{w}.json').exists()
        for grip in ['Karl','Plain']:
            for w in [3,4]:assert (ROOT/'projects'/f'V33-Unwarped-{name}-{grip}-10x{w}x2.3mf').exists()

def build_options(pattern='regular-hex', text='Karl', magnet_width=4):
    """Select the independent exterior, grip label, and magnet size."""
    from personalize_grip import CHOICES, get_source, personalize
    choices = list(CHOICES) if pattern == 'all' else [pattern]
    projects=[]
    for key in choices:
        kind=CHOICES[key]
        if not text.strip():
            project=get_source(kind,magnet_width)[1]
        elif text == 'Karl':
            if key == 'regular-hex':
                project=ROOT/'projects'/f'V33-Karl-10x{magnet_width}x2-SlowStart.3mf'
                if not project.exists():
                    project=ROOT/'projects'/f'DiceBox_V33_GripKarlMedieval_RegularHex_DiceWireframeNamesBelow_BedBevelGripAngle_10x{magnet_width}x2.3mf'
            else:
                project=ROOT/'projects'/f'V33-Unwarped-{kind}-Karl-10x{magnet_width}x2.3mf'
        else:
            project=personalize(text,key,magnet_width)
        if not project.is_file():
            raise FileNotFoundError(project)
        print(project,flush=True)
        projects.append(project)
    return projects

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pattern',choices=['regular-hex',*PATTERNS,'all'],default='regular-hex')
    p.add_argument('--text','--name',dest='text',default='Karl',help='Grip name; use an empty string for a plain grip (default: Karl).')
    p.add_argument('--magnet-width',type=int,choices=(3,4),default=4)
    p.add_argument('--rebuild',action='store_true',help='Regenerate selected alternative pattern geometry before personalising.')
    p.add_argument('--reuse-blanks',action='store_true',help='Reuse the mechanical blanks during --rebuild.')
    a=p.parse_args()
    if a.reuse_blanks and not a.rebuild:
        p.error('--reuse-blanks requires --rebuild')
    if a.rebuild:
        if a.pattern=='regular-hex':
            p.error('RegularHex uses the existing standard CAD/edge-refinement pipeline; omit --rebuild to personalise it.')
        chosen=list(PATTERNS.values()) if a.pattern=='all' else [PATTERNS[a.pattern]]
        rebuild(chosen,a.reuse_blanks)
    build_options(a.pattern,a.text,a.magnet_width)
