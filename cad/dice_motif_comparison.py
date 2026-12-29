"""Matched CAD render comparison of the five dice design alternatives."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent.parent/"renders"
keys=("DiceHeritage","DiceWireframe","DiceFaceNumbers","DiceCarved","DiceHexSeals")
labels=("A   Heritage — original source icons","B   Oversized polyhedral wireframes","C   Bold face-number emblems","D   Inverse-relief facets","E   Hexagonal dice seals")
out=Image.new("RGB",(1500,420*len(keys)),(24,28,32))
draw=ImageDraw.Draw(out)
font=ImageFont.truetype("DejaVuSans.ttf",36)
sub=ImageFont.truetype("DejaVuSans.ttf",22)
for i,(key,label) in enumerate(zip(keys,labels)):
    y=i*420
    draw.text((30,y+12),label,font=font,fill=(246,246,246))
    draw.text((1470,y+21),"V33 • 0.4 mm recessed engraving",font=sub,anchor="ra",fill=(193,201,204))
    img=Image.open(R/f"V33-Interior-{key}.jpg")
    assert img.size==(1500,350)
    out.paste(img,(0,y+62))
out.save(R/"V33-DiceMotifComparison.jpg",quality=94)
