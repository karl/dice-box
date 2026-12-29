"""Generate a slow-start two-plate project and a standalone lid from V33."""
import io, json, sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image, ImageOps

PROFILE = 'Metadata/project_settings.config'
MODEL = '3D/3dmodel.model'
PAUSE = 'Metadata/custom_gcode_per_layer.xml'
CONF = 'Metadata/model_settings.config'
SPEEDS = dict(initial_layer_speed='25', initial_layer_infill_speed='40')

def xml(node):
    return ET.tostring(node, encoding='utf-8', xml_declaration=True)

def isolate_lid(data):
    root = ET.fromstring(data[MODEL])
    ET.register_namespace('',root.tag[1:].split('}')[0])
    ET.register_namespace('p','http://schemas.microsoft.com/3dmanufacturing/production/2015/06')
    root.set('xmlns:BambuStudio','http://schemas.bambulab.com/package/2021')
    for key in ('resources','build'):
        section = root.find('{*}'+key)
        assert len(section)==2
        section.remove(section[0])
    item=section[0]
    assert item.get('objectid')=='4'
    t=item.get('transform').split()
    assert t[9]=='306'
    t[9]='90'
    item.set('transform',' '.join(t))
    for node in root.findall('{*}metadata'):
        if node.get('name')=='Title': node.text='V33 lid only, 25/40 mm/s first layer'
        if node.get('name')=='Description': node.text='Labelled wireframe lid. Magnet pause at 13.0 mm.'
    data[MODEL]=xml(root)
    del data['3D/Objects/object_2.model']
    rel='3D/_rels/3dmodel.model.rels'
    data[rel]=b'\n'.join(line for line in data[rel].splitlines() if b'object_2.model' not in line)
    conf=ET.fromstring(data[CONF])
    for key in ('object','plate'):
        conf.remove(conf.find(key))
    for md in conf.find('plate').findall('metadata'):
        if md.get('key')=='plater_id': md.set('value','1')
        md.set('value',md.get('value').replace('_2.png','_1.png'))
    data[CONF]=xml(conf)
    pauses=ET.fromstring(data[PAUSE])
    pauses.remove(pauses.find('plate'))
    pauses.find('plate/plate_info').set('id','1')
    data[PAUSE]=xml(pauses)
    cut='Metadata/cut_information.xml'
    obj=ET.fromstring(data[cut])
    obj.remove(obj[0])
    obj[0].set('id','1')
    data[cut]=xml(obj)
    for name in ('plate','plate_no_light','top'):
        data[f'Metadata/{name}_1.png']=data.pop(f'Metadata/{name}_2.png')
    lid=Image.open(io.BytesIO(data['Metadata/plate_1.png']))
    for key in data:
        if key.startswith('Auxiliaries/.thumbnails/'):
            buf=io.BytesIO()
            ImageOps.pad(lid,Image.open(io.BytesIO(data[key])).size).save(buf,'PNG')
            data[key]=buf.getvalue()

def generate(src, folder):
    with ZipFile(src) as z:
        original={k:z.read(k) for k in z.namelist()}
    profile=json.loads(original[PROFILE])
    assert profile['layer_height']==profile['initial_layer_print_height']=='0.2'
    assert profile['printer_model']=='Bambu Lab A1 mini'
    width=src.stem.split('_')[-1]
    grip='Karl' if 'GripKarl' in src.name else 'Plain'
    for single in (False,True):
        data=original.copy()
        settings=dict(profile,**SPEEDS)
        if single:
            isolate_lid(data)
            for key in ('wipe_tower_x','wipe_tower_y'):
                settings[key]=settings[key][:1]
        data[PROFILE]=json.dumps(settings,indent=4,ensure_ascii=False).encode()
        stem=grip+'-Lid' if single else grip
        dest=folder/f'V33-{stem}-{width}-SlowStart.3mf'
        with ZipFile(dest,'w',ZIP_DEFLATED) as z:
            for k,b in data.items(): z.writestr(k,b)
        with ZipFile(dest) as z:
            assert z.testzip() is None
            assert json.loads(z.read(PROFILE))==settings
            for k in z.namelist():
                if k.endswith(('.model','.xml','.rels')) or k==CONF: ET.fromstring(z.read(k))
                if k.startswith('3D/Objects/') or (not single and k!=PROFILE):
                    assert z.read(k)==original[k]
            assert [l.get('top_z') for l in ET.fromstring(z.read(PAUSE)).iter('layer')]==(['13.0'] if single else ['15.8','13.0'])
            assert len(ET.fromstring(z.read(CONF)).findall('plate'))==(1 if single else 2)
        print(dest)

if __name__=='__main__':
    for path in sys.argv[1:]:
        source=Path(path)
        generate(source,source.parent)
