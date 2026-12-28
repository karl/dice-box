"""Compose the identical-angle CAD renders into one comparison sheet."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[1]
folder=root/"renders"
font_dir=Path("/usr/share/fonts/truetype/dejavu")
def font(name, size):
    return ImageFont.truetype(str(font_dir/name),size)

W=780; gap=18; side=28; total=W*3+gap*2+side*2
H=1170
im=Image.new("RGB",(total,H),"#f3f1ed")
d=ImageDraw.Draw(im)
title=font("DejaVuSans-Bold.ttf",43)
label=font("DejaVuSans-Bold.ttf",28)
small=font("DejaVuSans.ttf",23)
d.text((side,25),"Dice box · Corner chamfer comparison",font=title,fill="#181c21")
d.text((side,86),"Same scale, camera, colours and 5.5 mm nominal honeycomb",font=small,fill="#46525b")
for i,(slug,heading,subtitle) in enumerate((
    ("4p03","4.03 mm · V25","Wide shoulder; original corner"),
    ("2p5","2.5 mm","Reduced chamfer; softer edge"),
    ("1p5","1.5 mm","Minimal chamfer; sharper edge")
)):
    x=side+i*(W+gap)
    d.text((x,140),heading,font=label,fill="#181c21")
    d.text((x,178),subtitle,font=small,fill="#46525b")
    details=Image.open(folder/f"CornerStudy-{slug}-Detail.jpg").convert("RGB")
    details=details.resize((W,650),Image.Resampling.LANCZOS)
    im.paste(details,(x,217))
    full=Image.open(folder/f"CornerStudy-{slug}-Full.jpg").convert("RGB")
    full=full.resize((W,368),Image.Resampling.LANCZOS)
    # Crop the full image's vertical margins only; the geometry remains at the same scale.
    full=full.crop((0,50,W,320))
    im.paste(full,(x,878))
im.save(folder/"CornerStudy-Comparison.jpg",quality=92,optimize=True)
