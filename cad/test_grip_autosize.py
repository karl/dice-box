"""Lettering uses proportional height/width fit and the same seam centre."""
from build_tile_blanks import letters,P
from selected_wireframe_mesh import polys,rings
from personalize_grip import dimensions,slug_for
import numpy as np
def test_grip_autosizing():
    results={}
    for text in ['I','Karl','Alexandria','A long character name']:
        g=letters(text);w,h=dimensions(g);v=np.vstack([r for p in polys(g) for r in rings(p)])
        assert w<=38+1e-7 and h<=9.4+1e-7
        assert abs(w-38)<1e-6 or abs(h-9.4)<1e-6
        assert np.allclose((v.min(0)+v.max(0))/2,[0,P.half_height],atol=1e-6)
        results[text]=(float(w),float(h));print(text,f'{w:.2f} x {h:.2f} mm')
    assert results['I'][1]>results['A long character name'][1]
    assert slug_for('A B')!=slug_for('A-B')
def test_independent_options():
    from unittest.mock import patch
    from build_tile_options import build_options
    from personalize_grip import CHOICES
    from pathlib import Path
    assert len(build_options("all","",3))==len(CHOICES)==6
    assert len(build_options("all","Karl",4))==6
    project=Path(__file__)
    with patch("personalize_grip.personalize",return_value=project) as cut:
        for pattern in CHOICES:
            assert build_options(pattern,"Example",3)==[project]
            cut.assert_called_with("Example",pattern,3)
        assert len(build_options("all","Another name",4))==6
        assert cut.call_count==12
if __name__=='__main__':
    test_grip_autosizing()
    test_independent_options()

