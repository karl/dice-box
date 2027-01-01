"""Render the full lid artwork before bed and bevel compensation."""
import numpy as np
from PIL import Image
from grove import GROVE
from textures import texture
from selected_wireframe_mesh import ROOT


def render(kind):
    x, y = np.meshgrid(np.arange(-522,523)/6, np.arange(-89,90)/6)
    z = texture(kind, x, y)*GROVE[kind]
    dy, dx = np.gradient(z, 1/6)
    light = (.58+.67*dx+.65*dy)/np.sqrt(1+dx*dx+dy*dy)
    value = np.clip(.28+.68*light+.27*z,0,1)
    pixels = (value[:,:,None]*[182,219,203]).astype('uint8')
    for folder in (ROOT/'site/public', ROOT/'docs'):
        folder.mkdir(parents=True, exist_ok=True)
        Image.fromarray(pixels).save(folder/f'{kind}-lid.png')


if __name__ == '__main__':
    for kind in GROVE:
        render(kind)
