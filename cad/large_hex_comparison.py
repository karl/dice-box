"""Create a labelled fixed-scale comparison from the actual CAD renders."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent.parent
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",26)
out=Image.new("RGB",(1100,2*(640+50)),(242,244,244))
d=ImageDraw.Draw(out)
for i,(key,label) in enumerate((("StandardHex","Standard — nominal 4 mm cells"),("LargeHex","Large — nominal 6 mm cells"))):
    src=Image.open(ROOT/f"renders/V33-{key}-Overview.jpg")
    assert src.size==(1100,640)
    d.text((20,i*690+10),label,font=font,fill=(30,45,48))
    out.paste(src,(0,i*690+50))
out.save(ROOT/"renders/V33-HexSizeComparison.jpg",quality=92)
