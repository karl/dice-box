"""Matched before/after sheets using actual rendered CAD geometry."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

folder=Path(__file__).resolve().parents[1]/"renders"
fonts=Path("/usr/share/fonts/truetype/dejavu")
def font(size,bold=False):
    return ImageFont.truetype(str(fonts/("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),size)
title=font(38,True);heading=font(28,True);detail=font(22)
items=[
  ("A-V29","A · V29","3.376 mm top inset · 2.5 mm corner"),
  ("A-V30","A · V30","2.5 mm top inset · 2.5 mm corner"),
  ("B-V29","B · V29","2.934 mm top inset · 1.75 mm corner"),
  ("B-V30","B · V30","1.75 mm top inset · 1.75 mm corner"),
]
def compare(view,caption,width,crop=None):
    gap=22;pad=25;top=78;label_h=78
    images=[]
    for key,_,_ in items:
        im=Image.open(folder/f"V30-{key}-{view}.jpg").convert("RGB")
        if crop:im=im.crop((0,0,im.width,crop))
        images.append(im.resize((width,round(im.height*width/im.width)),Image.Resampling.LANCZOS))
    h=images[0].height
    sheet=Image.new("RGB",(2*width+gap+2*pad,top+2*(label_h+h+gap)),"#f3f1ed")
    d=ImageDraw.Draw(sheet);d.text((pad,18),caption,font=title,fill="#181c21")
    for i,(_,label,sub) in enumerate(items):
        x=pad+(i%2)*(width+gap);y=top+(i//2)*(label_h+h+gap)
        d.text((x,y),label,font=heading,fill="#181c21")
        d.text((x,y+38),sub,font=detail,fill="#46525b")
        sheet.paste(images[i],(x,y+label_h))
    sheet.save(folder/f"V30-{view}-Comparison.jpg",quality=91,optimize=True)

compare("LongBevel","Long bevel · before and after",1000,crop=413)
compare("Corner","Corner · before and after",700)
