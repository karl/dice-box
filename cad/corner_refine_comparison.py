"""Compare matched CAD renders of V30 and three V31 corner treatments."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
folder=Path(__file__).resolve().parents[1]/"renders"
fonts=Path("/usr/share/fonts/truetype/dejavu")
def font(size,bold=False):
    return ImageFont.truetype(str(fonts/("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),size)
items=[
    ("V30","V30 B · control","Original 1.75 mm bevel"),
    ("Balanced","V31 · balanced","2.0 mm roof corner; free midpoint"),
    ("Tapered","V31 · tapered","Locked pitch; 0.946 mm roof corner"),
    ("Locked","V31 · local relief","Locked pitch; small smooth corner cap"),
]
def compare(view,caption,width):
    gap=22;pad=25;top=78;label_h=78
    images=[]
    for key,_,_ in items:
        im=Image.open(folder/f"V31-{key}-{view}.jpg").convert("RGB")
        images.append(im.resize((width,round(im.height*width/im.width)),Image.Resampling.LANCZOS))
    h=images[0].height
    sheet=Image.new("RGB",(2*width+gap+2*pad,top+2*(label_h+h+gap)),"#f3f1ed")
    d=ImageDraw.Draw(sheet);d.text((pad,18),caption,font=font(38,True),fill="#181c21")
    for i,(_,label,sub) in enumerate(items):
        x=pad+(i%2)*(width+gap);y=top+(i//2)*(label_h+h+gap)
        d.text((x,y),label,font=font(28,True),fill="#181c21")
        d.text((x,y+38),sub,font=font(22),fill="#46525b")
        sheet.paste(images[i],(x,y+label_h))
    sheet.save(folder/f"V31-{view}-Comparison.jpg",quality=91,optimize=True)
compare("Corner","Upper corner · three new treatments",700)
compare("LongEnd","Long bevel approaching the corner",900)
