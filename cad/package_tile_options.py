"""Create Bambu A1 mini two-plate projects from verified tile STL pairs."""
import sys,json,xml.etree.ElementTree as ET
from zipfile import ZipFile,ZIP_DEFLATED
import numpy as np
from selected_wireframe_mesh import ROOT,OUT,mesh_check
sys.path.insert(0,str(ROOT))
import packagev16 as common
common.ROOT=ROOT;common.base_design="Base";common.design="Lid"
DIR=OUT/'tile-patterns'
RELEASE_PREFIX='V33'
def mesh_xml(src,v,f):
    r=ET.fromstring(src);r.set("xmlns:BambuStudio","http://schemas.bambulab.com/package/2021")
    mesh=r.find(".//"+common.tag("mesh"));vv=mesh.find(common.tag("vertices"));ff=mesh.find(common.tag("triangles"));vv.clear();ff.clear()
    for x,y,z in v:ET.SubElement(vv,common.tag("vertex"),dict(x=format(x,".17g"),y=format(y,".17g"),z=format(z,".17g")))
    for a,b,c in f:ET.SubElement(ff,common.tag("triangle"),dict(v1=str(a),v2=str(b),v3=str(c)))
    return common.xml(r)
def stable(v,f):
    # The plate rotation can introduce a float32-collinear sliver. Shift
    # only an affected vertex by at most 0.15 micrometres, maintaining z bed.
    def good(ff):
        t=v[ff].astype(np.float32)
        return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]).any(1)
    bad=np.flatnonzero(~good(f))
    if not len(bad):return v
    adj={}
    for i,face in enumerate(f):
        for j in face:adj.setdefault(j,[]).append(i)
    for _ in range(12):
        bad=np.flatnonzero(~good(f))
        if not len(bad):return v
        for i in bad:
            if good(f[i:i+1])[0]:continue
            fixed=False
            for j in f[i]:
                old=v[j].copy();ff=f[adj[j]];previous=np.sum(~good(ff))
                for delta in [.000035,-.000035,.00008,-.00008,.00015,-.00015]:
                    for a in [2,0,1]:
                        if a==2 and min(abs(old[2]-v[:,2].min()),abs(old[2]-v[:,2].max()))<.001:continue
                        v[j]=old;v[j,a]+=delta
                        if good(f[i:i+1])[0] and np.sum(~good(ff))<previous:fixed=True;break
                    if fixed:break
                if fixed:break
                v[j]=old
    assert good(f).all()
    return v
def package(kind,grip,w,*,personal_text=None,filename_slug=None,template=None):
    folder=DIR/'models'/kind/grip
    assert all((folder/f'{part}{w}.json').exists() for part in ('Base','Lid'))
    prefix="DiceBox_V33_GripKarlMedieval" if grip=="KarlMedieval" else "DiceBox_V33_FlatBase_Hexagons_Hexagons"
    src=ROOT/'projects'/f'{prefix}_RegularHex_DiceWireframeNamesBelow_BedBevelGripAngle_10x{w}x2.3mf'
    if template is not None:src=template
    label=filename_slug if filename_slug else ('Karl' if grip=='KarlMedieval' else 'Plain')
    target=ROOT/'projects'/f'{RELEASE_PREFIX}-{kind}-{label}-10x{w}x2.3mf'
    with ZipFile(src) as z:data={n:z.read(n) for n in z.namelist()}
    r=ET.fromstring(data['3D/3dmodel.model']);r.set('xmlns:BambuStudio','http://schemas.bambulab.com/package/2021')
    common.source_meta(r,'Title',f'V33 {kind} – {personal_text if personal_text is not None else grip}, 10×{w}×2 magnets')
    common.source_meta(r,'Description',f'V33 {kind} wrap; regular roof; selected named wireframes; existing magnet pauses. Prototype, inspect sliced preview.')
    items=r.findall('.//'+common.tag('item'))
    conf=ET.fromstring(data['Metadata/model_settings.config'])
    pics=[];labels=[]
    for i,part in enumerate(('Base','Lid')):
        v,f,half=common.geom_for(part,w,False,mesh_dir=folder)
        v=stable(v,f)
        assert mesh_check(v[f].astype(np.float32))==5
        data[f'3D/Objects/object_{i+2}.model']=mesh_xml(data[f'3D/Objects/object_{i+2}.model'],v,f)
        tr=items[i].get('transform').split();tr[-1]=str(half[2]);items[i].set('transform',' '.join(tr))
        lab=f'{part} - {kind} - 10 x {w} x 2 mm';labels.append(lab)
        if personal_text is not None:lab+=f' - {personal_text}'
        for md in conf.findall('object')[i].findall('.//metadata'):
            if md.get('key')=='name':md.set('value',lab)
        for md in conf.findall('plate')[i].findall('metadata'):
            if md.get('key')=='plater_name':md.set('value',lab)
        pic=common.plate_render(v,f);pics.append(pic)
        for key in ('plate','plate_no_light','top'):data[f'Metadata/{key}_{i+1}.png']=common.png(pic)
        tr=np.array(list(map(float,tr)));placed=v@tr[:9].reshape(3,3)+tr[9:];placed[:,0]-=216*i
        assert placed[:,:2].min()>0 and placed[:,:2].max()<180 and abs(placed[:,2].min())<1e-5
    data['3D/3dmodel.model']=common.xml(r);data['Metadata/model_settings.config']=common.xml(conf)
    cover=common.cover(pics,labels)
    for n,sz in (("thumbnail_3mf",(180,240)),("thumbnail_middle",(510,680)),("thumbnail_small",(141,188))):
        data[f'Auxiliaries/.thumbnails/{n}.png']=common.png(cover.resize(sz))
    with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=6) as z:
        for k,b in data.items():z.writestr(k,b)
    with ZipFile(src) as old, ZipFile(target) as z:
        assert z.testzip() is None
        for name in ['Metadata/project_settings.config','Metadata/custom_gcode_per_layer.xml']:assert old.read(name)==z.read(name)
        ps=ET.fromstring(z.read('Metadata/custom_gcode_per_layer.xml'))
        assert np.allclose([float(t.get('top_z')) for t in ps.findall('.//layer')],[15.8,13.0])
        for i in (2,3):
            obj=ET.fromstring(z.read(f'3D/Objects/object_{i}.model'))
            v=np.array([[float(a.get(k)) for k in ('x','y','z')] for a in obj.findall('.//{*}vertex')],dtype=np.float32)
            f=np.array([[int(a.get(k)) for k in ('v1','v2','v3')] for a in obj.findall('.//{*}triangle')])
            assert mesh_check(v[f])==5
    print(target.name,'two plates, closed meshes, profile and magnet pauses verified',flush=True)
    return target
if __name__=='__main__':
    for folder in sorted((DIR/'models').glob('*/*')):
        kind,grip=folder.parent.name,folder.name
        if sys.argv[1:] and kind not in sys.argv[1:]:continue
        for w in (4,3):
            if all((folder/f'{p}{w}.json').exists() for p in ('Base','Lid')):
                try:package(kind,grip,w)
                except Exception as ex:print('FAILED',kind,grip,w,repr(ex),flush=True)
