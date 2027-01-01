"""Shade the unfolded CAD artwork before bevel and print compensation."""
import numpy as np
from matplotlib.font_manager import findfont
from PIL import Image, ImageDraw, ImageFont

from leviathan import field, sat
from selected_wireframe_mesh import ROOT


def shade(panel):
    z = field(panel).copy()
    if not panel:
        j,i = np.indices(z.shape)
        x,y = abs(i-528)/6, abs((j-282)/6-30.275)
        mask = np.maximum(y-7.42,x+.61*y-25.55)
        z = z*sat(mask) + .44*sat(1-mask)
        z[mask<-.7] = .19
    dy,dx = np.gradient(.9*z,1/6)
    length = np.sqrt(1+dx*dx+dy*dy)
    light = sat((.69*dx+.55*dy+.43)/length)
    gloss = sat((.41*dx+.34*dy+.84)/length)**32
    rgb = ([24,53,61]+light[:,:,None]*[87,146,150]+gloss[:,:,None]*[144,157,145])
    return Image.fromarray(np.uint8(np.clip((.33+.67*z[:,:,None])*rgb,0,255)))


if __name__ == '__main__':
    page = Image.new("RGB",(1358,704),"#f3f1e9")
    canvas = ImageDraw.Draw(page)
    font = lambda size: ImageFont.truetype(findfont('DejaVu Sans'),size)
    canvas.text((30,18),"Eldritch Leviathan",font=font(34),fill="#15373d")
    canvas.text((32,68),"Back wall  /  Lid  /  Front wall",font=font(19),fill="#285c62")
    page.paste(shade(0),(32,104))
    for panel, label, top in [(2,"Left end",104),(1,"Right end",396)]:
        canvas.text((1130,top),label,font=font(19),fill="#285c62")
        page.paste(shade(panel),(1130,top+34))
    page.save(ROOT/'renders/leviathan.png')
