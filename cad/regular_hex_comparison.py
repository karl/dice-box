"""Label the actual orthographic side/end renders at identical scale."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent.parent
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",28)
small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",22)
out=Image.new("RGB",(1370,650),(242,244,244))
draw=ImageDraw.Draw(out)
for i,(key,label) in enumerate((("LargeHex","Earlier LargeHex — 30 long columns"),
                                 ("RegularHex","Refined RegularHex — 33 long columns"))):
    y=325*i
    draw.text((20,y+9),label,font=font,fill=(30,45,48))
    draw.text((20,y+48),"Long side",font=small,fill=(30,45,48))
    draw.text((1120,y+48),"End",font=small,fill=(30,45,48))
    for view,x,size in (("Side",0,(1100,250)),("End",1120,(250,250))):
        src=Image.open(ROOT/f"renders/V33-{key}-{view}.jpg").convert("RGB")
        assert src.size==size
        out.paste(src,(x,y+75))
out.save(ROOT/"renders/V33-RegularHex-Comparison.jpg",quality=93)
