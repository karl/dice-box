"""Regression checks for the intrinsic wrap and exported tool envelopes."""
import json
import numpy as np
from tile_unwarped import NEW, R, V, YTOP, setup_exact, NAMES
from selected_wireframe_mesh import read_tris,mesh_check
def test_metric():
    for kind in NAMES:
        U,s,phase,front,cx,cy=setup_exact(kind)
        # Uniform X metric at every level, including both upper bevel rims;
        # V is the actual facet arclength plus the flat roof width.
        for k in range(4):
            for i in (1,8):
                assert np.isclose(abs(U[k,i+1]-U[k,i])*s,np.linalg.norm(R[k,i+1]-R[k,i]),rtol=0,atol=1e-9)
        for k in range(3):
            a=phase+V[k]/s;b=phase+V[k+1]/s
            assert np.isclose((b-a)*s,np.linalg.norm(R[k+1,1,1:]-R[k,1,1:]),rtol=0,atol=1e-9)
        folder=NEW/'tools'/NAMES[kind];info=json.loads((folder/'seam.json').read_text())
        assert info['horizontal_scale']==info['vertical_scale']==info['roof_scale']
        assert info['long_fold_depth_error_mm']<1e-5
        assert mesh_check(read_tris(folder/'UnifiedEnvelope.stl'))==1
        print(kind, 'uniform unfolded scale',s,'fold continuity discrepancy',info['long_fold_depth_error_mm'])
if __name__=='__main__':test_metric()
