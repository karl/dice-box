"""Stack actual fixed-scale grip renders for direct typeface comparison."""
from pathlib import Path
import os
from parameters import DEFAULT_HEX_SIZE, dimensions_for_hex_size, hex_size_suffix
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent.parent
suffix=hex_size_suffix(dimensions_for_hex_size(os.environ.get("GRIP_HEX_SIZE",DEFAULT_HEX_SIZE)))
items=[
    ("Serif","A  DejaVu Serif Bold — centred original"),
    ("Almendra","B  Almendra Bold Italic — medieval calligraphy"),
    ("Uncial","C  Uncial Antiqua — Celtic manuscript"),
    ("Medieval","D  MedievalSharp — angular fantasy"),
    ("Pirata","E  Pirata One — gothic blackletter"),
]
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",28)
width=1100
row=380
sheet=Image.new("RGB",(width,row*len(items)),(242,244,244))
d=ImageDraw.Draw(sheet)
for i,(key,label) in enumerate(items):
    src=Image.open(ROOT/f"renders/V33-Grip{key}{suffix}.jpg").convert("RGB")
    assert src.size==(1100,560)
    # Consistent crop around the actual grip; no font-size rescaling.
    sheet.paste(src.crop((0,110,1100,440)),(0,row*i+46))
    d.text((20,row*i+7),label,font=font,fill=(30,45,48))
sheet.save(ROOT/f"renders/V33-GripFontComparison{suffix}.jpg",quality=92)

