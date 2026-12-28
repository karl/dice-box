"""Lay out matched CAD renders without changing their geometry."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
folder=Path(__file__).resolve().parents[1]/"renders"
fontdir=Path("/usr/share/fonts/truetype/dejavu")
def font(name,size):return ImageFont.truetype(str(fontdir/name),size)
heading=font("DejaVuSans-Bold.ttf",38)
label=font("DejaVuSans-Bold.ttf",29)
small=font("DejaVuSans.ttf",22)
variants=[
    ("AlignedStandard","A · Continuous, standard","2.5 mm bevel · 5.25 mm wall pitch"),
    ("AlignedFine","B · Continuous, fine","1.75 mm bevel · 4.03 mm wall pitch"),
    ("Framed","C · Smooth frame","2.5 mm bevel · 5.25 mm wall pitch"),
]
W=700;gap=20;pad=26
im=Image.new("RGB",(3*W+2*gap+2*pad,780),"#f3f1ed");d=ImageDraw.Draw(im)
d.text((pad,21),"V29 · Corner comparison",font=heading,fill="#181c21")
for i,(key,title,sub) in enumerate(variants):
    x=pad+i*(W+gap)
    d.text((x,85),title,font=label,fill="#181c21")
    d.text((x,126),sub,font=small,fill="#46525b")
    img=Image.open(folder/f"V29-{key}-Corner.jpg").convert("RGB")
    img=img.resize((W,round(img.height*W/img.width)),Image.Resampling.LANCZOS)
    im.paste(img,(x,163))
im.save(folder/"V29-Corner-Comparison.jpg",quality=91,optimize=True)
W=1400;pad=28
im=Image.new("RGB",(W+2*pad,4*325+102),"#f3f1ed");d=ImageDraw.Draw(im)
d.text((pad,18),"Roof comparison · regular hexagons",font=heading,fill="#181c21")
items=[("V27-SquareStudy-Roof.jpg","V27 · Previous square-corner study","Distorted transition cells at the ends")] + [
    (f"V29-{key}-Roof.jpg",title,sub) for key,title,sub in variants]
for i,(file,title,sub) in enumerate(items):
    y=80+i*325
    d.text((pad,y),title,font=label,fill="#181c21")
    d.text((pad+750,y+3),sub,font=small,fill="#46525b")
    pic=Image.open(folder/file).convert("RGB")
    # Identical image widths; crop only empty background above and below.
    pic=pic.resize((W,round(pic.height*W/pic.width)),Image.Resampling.LANCZOS)
    h=275;top=(pic.height-h)//2
    # Leave background around the entire bevel and side edges.
    pic=pic.crop((0,top,W,top+h))
    im.paste(pic,(pad,y+43))
im.save(folder/"V29-Roof-Comparison.jpg",quality=91,optimize=True)
