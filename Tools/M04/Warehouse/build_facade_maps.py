"""Generate exterior PBR maps and brick only, without rewriting the sign atlas.

Run with Python, NumPy, Pillow and OpenCV. All noise and grooves wrap at the
tile boundary. Each relief field is independent of the pigment field.
"""
import cv2
import numpy as np

from ny_surface_maps import OUT, masonry, save


SIZE = 1024
Y,X = np.indices((SIZE,SIZE),dtype="f")


def _noise(r, cols, rows=None, warp_x=0, warp_y=0):
    rows = cols if rows is None else rows
    field = r.standard_normal((rows,cols),dtype="f")
    return cv2.remap(field, (X+warp_x)*(cols/SIZE), (Y+warp_y)*(rows/SIZE),
                     cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)


def _coat(rgb, grain, oxide=0):
    # A bounded pigment range avoids islands of white in the low mips.
    base = np.array(rgb,dtype="f")
    return base+grain.clip(-43,34)[:,:,None]+np.asarray(oxide)[...,None]*(12.,-3.,-9.)


def cast():
    """Form-cast cement with bugholes, thin shrinkage lines and aggregate."""
    r = np.random.default_rng(18044)
    grit,paste,cloud = (_noise(r,n) for n in (1024,116,15))
    seams = _noise(r,9,6,warp_x=4*paste,warp_y=2*paste)
    cracks = np.maximum(0,1-abs(seams)*37)*np.clip(-cloud*.7+.06,0,1)
    stone = _noise(r,360)
    void = np.clip((stone+.35*grit+.22*cloud-1.41)*1.55,0,1)
    forms = _noise(r,253,8,warp_x=.6*paste)
    grain = 4.4*cloud+5*paste+4.2*stone+6*grit+2.4*forms-32*void-25*cracks
    height = .078*grit+.19*paste+.11*stone+.07*forms-.83*void-.46*cracks
    save("Face_cast",_coat((161,154,141),grain),height,
         251-75*void-33*cracks,204+12*paste+7*stone+21*void,void*0)


def stone():
    """Fine sediment bands and recessed veins in cut brownstone."""
    r = np.random.default_rng(15093)
    grit,pores,grains,bed = (_noise(r,n) for n in (1024,384,68,7))
    warp = bed*7+grains*.5+pores*.24
    sediment = _noise(r,10,90,warp_y=warp)
    bands = _noise(r,27,386,warp_y=warp)
    plane = _noise(r,4,17,warp_y=warp+.84*bands)
    veins = np.clip(1-abs(plane)*11,0,1)*np.clip(.5+sediment*.54,0,1)
    pits = np.clip((pores+.27*grains-1.19)*1.8,0,1)
    grain = 6*grit+4*grains+5*sediment+4*bands+4*bed-20*pits-24*veins
    height = .097*grit+.155*grains+.17*sediment+.142*bands-.63*veins-.54*pits
    save("Face_stone",_coat((127,85,51),grain),height,
         249-29*veins-56*pits,213+14*grains+7*grit+14*sediment,pits*0)


def metal():
    """Rolled steel with dragged scratches and islands of matte oxide."""
    r = np.random.default_rng(437)
    grain,flower,patch = (_noise(r,n) for n in (1024,76,20))
    roll = _noise(r,29,570,warp_y=.18*flower)
    lines = _noise(r,13,640,warp_y=1.3*patch+.13*flower)
    scrape = np.maximum(0,1-abs(lines-.93)*6)*np.clip(flower*.72+.2,0,1)
    corrosion = _noise(r,288)+.7*flower+.52*patch
    oxide = np.clip((corrosion+.28*grain-1.34)*1.53,0,1)
    haze = _noise(r,91,8)
    colour = _coat((156,163,164),3*grain+4*roll+3*patch+4*haze+9*scrape-27*oxide,oxide)
    height = .033*grain+.059*roll+.11*flower-.19*scrape+.31*oxide
    save("Face_metal",colour,height,251-28*oxide-11*scrape,
         104+14*flower+8*haze+13*roll+78*oxide-18*scrape,
         211-121*oxide+7*grain)


def timber():
    """Vertical staves for NY. The station uses the rotated grain on its siding."""
    r = np.random.default_rng(789)
    grit,swirl,weather = (_noise(r,n) for n in (1024,9,46))
    knot = _noise(r,12,6)
    offset = 2.6*swirl+np.tanh(knot*2.8)*2.8+.33*weather
    grain = _noise(r,310,14,warp_x=offset)
    fibres = _noise(r,610,51,warp_x=offset)
    check = np.clip((grain-.28*fibres+.39*weather-1.58)*2.1,0,1)
    u = X+.22*weather+.16*grit
    joint = np.clip((2.43-abs((u+64)%128-64))*.54,0,1)
    board = r.uniform(-7.5,7.5,8).astype("f")[np.floor(u/128).astype(int)%8]
    colour = _coat((97,76,58),board+6*grain+6*fibres+6*swirl+4*grit-28*check-33*joint)
    height = .043*grit+.123*grain+.107*fibres-.52*check-1.12*joint
    save("Face_timber",colour,height,247-51*check-84*joint,
         180+15*swirl+12*grain+22*check+36*joint,grain*0)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    for build in (masonry,cast,stone,metal,timber):
        build()
        print("FACADE_MAPS",build.__name__,flush=True)
