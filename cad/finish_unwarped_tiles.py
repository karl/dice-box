"""Validate, derive the other magnet variant, and package the corrected files."""
from pathlib import Path
import sys,json
from selected_wireframe_mesh import OUT
import verify_tile_options as verify
import complete_tile_variants as complete
import package_tile_options as pkg
DIR=OUT/'tile-unwarped'
OLD=OUT/'tile-patterns'
# The mechanical blank set is identical; reuse the original closed cavities.
blank=DIR/'blanks'
if not blank.exists():blank.symlink_to(OLD/'blanks',target_is_directory=True)
verify.DIR=complete.DIR=pkg.DIR=DIR
pkg.RELEASE_PREFIX='V33-Unwarped'
if __name__=='__main__':
    for name in sys.argv[1:]:
        for grip in ['KarlMedieval','Plain']:
            folder=DIR/'models'/name/grip
            for part in ['Base','Lid']:
                p=folder/f'{part}4.stl'
                if not p.exists():continue
                try:
                    if not p.with_suffix('.json').exists():verify.verify(p)
                    if not (folder/f'{part}3.json').exists():complete.swap(folder,part)
                except Exception as e:
                    print('FAILED',name,grip,part,repr(e),flush=True)
            for w in [4,3]:
                if all((folder/f'{part}{w}.json').exists() for part in ['Base','Lid']):
                    try:pkg.package(name,grip,w)
                    except Exception as e:print('FAILED PACKAGE',name,grip,w,repr(e),flush=True)
