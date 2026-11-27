"""Source-level colour direction and lightweight material lighting.

All operations are deterministic. Skin, hair, white paper and outline colours
are deliberately excluded from the palette lift. No per-frame grain is added.
"""
import colorsys
import numpy as np
from PIL import Image

PALETTE = dict(
    grass=(75,174,95), grass2=(46,143,81), grassdk=(25,86,65),
    leaf=(31,127,88), water=(40,174,206), sky=(98,192,236),
    bark=(108,69,49), wood=(161,101,55),
    wall=(241,228,205), wall2=(214,197,168),
    floor=(189,143,102), floor2=(153,108,79),
    nightsky=(30,45,88), nightwall=(57,75,117), nightfloor=(45,57,87),
    cloth=(224,77,91), cloth2=(36,158,177),
    red=(224,66,83), yellow=(245,185,43), green=(48,167,105),
    blue=(54,131,216), purple=(143,89,204), brain=(232,143,165),
)

def mix(a,b,t):
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))

def fabric(col):
    """Lift coloured fabric while retaining black, white and neutral clothing."""
    h,s,v=colorsys.rgb_to_hsv(*(c/255 for c in col))
    if s < .12 or v < .20:
        return col
    s=min(.80,s+(.90-s)*.18)
    v=min(.92,v+.035)
    return tuple(round(c*255) for c in colorsys.hsv_to_rgb(h,s,v))

def direct_themes(themes, base):
    for name,theme in themes.items():
        pal=dict(base,**theme['palette'])
        # Minimal retains its cream stage; pastel retains its softer identity.
        strength={'sketch':1.,'pastel':.40,'pixel':.72,'minimal':.85,
                  'chibi':.70,'toon':.45,'blob':.45,'doodle':.10}.get(name, 1.)
        for key,value in PALETTE.items():
            if name=='minimal' and key not in ('red','yellow','blue','purple','green','cloth','cloth2'):
                continue
            pal[key]=mix(pal[key],value,strength)
        theme['palette']=pal
        theme['shirts']=[fabric(c) for c in theme['shirts']]
        theme['pants']=[fabric(c) for c in theme['pants']]

def surface(image, bounds, colour, strength=.065):
    """Soft top-to-bottom illumination for large background planes.

    Uses a one-pixel-wide ramp, expanded by Pillow, instead of allocating
    several full-size floating-point arrays. Called only during cached scenery.
    """
    x0,y0,x1,y1=map(int,bounds)
    x0,y0=max(0,x0),max(0,y0)
    x1,y1=min(image.width,x1),min(image.height,y1)
    if x1<=x0 or y1<=y0:
        return
    c=np.asarray(colour[:3],dtype=np.float32)
    if max(c)<32:
        return
    top=c+(255-c)*strength
    bottom=c*(1-strength)
    ramp=np.linspace(top,bottom,y1-y0).clip(0,255).astype('uint8')[:,None,:]
    image.paste(Image.fromarray(ramp).resize((x1-x0,y1-y0)),(x0,y0))
