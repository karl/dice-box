"""Compose the two matched actual CAD detail renders for the README."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parents[1]/"renders"
font="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
bold="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
im=Image.new("RGB",(1240,700),"#f6f5f0")
d=ImageDraw.Draw(im)
for i,(key,title) in enumerate((("DiceWireframe","Original B"),("DiceWireframeRefined","Revised B — default"))):
    x=12+i*614
    d.text((x+300,26),title,anchor="mt",fill="#193a3d",font=ImageFont.truetype(bold,30))
    im.paste(Image.open(root/f"V33-D12-{key}.jpg").convert("RGB"),(x,67))
d.text((620,678),"D12 • Same scale, engraving depth and camera",anchor="mm",fill="#193a3d",font=ImageFont.truetype(font,19))
im.save(root/"V33-D12-WireframeComparison.jpg",quality=93)
