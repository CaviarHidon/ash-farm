"""Periodic pavement wear data for the Unreal asphalt and concrete materials.

Run once with CPython and numpy and opencv. R = remaining aggregate
brightness, G = sand and dust coverage, B = surviving traffic paint.
No art sources or external image files are needed.
"""
from pathlib import Path
import cv2
import numpy as np



def create(n=2048):
    rng=np.random.default_rng(4787)
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n
    def noise(k,ratio=1):
        h=max(2,round(k*ratio))
        a=rng.standard_normal((h,k)).astype(np.float32)
        return cv2.remap(a,x*k,y*h,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    def clamp(a):
        return np.clip(a,0,1)
    def cells(count,bend):
        # Periodic nearest-neighbour margins taper into the asphalt. Several
        # non-aligned displacement wavelengths break the polygonal outlines.
        def shift():
            return bend*(noise(7)*.013+noise(22)*.0048+noise(69)*.0019+noise(192)*.00098)
        u,v=(x+shift())%1,(y+shift())%1
        side=round(count**.5)
        offsets=rng.uniform(.075,.925,(side,side,2)).astype(np.float32)
        u,v=u*side,v*side
        a,b=np.floor(u).astype(np.int32),np.floor(v).astype(np.int32)
        near=np.full_like(u,10)
        second=near.copy()
        for j in (-1,0,1):
            for i in (-1,0,1):
                sample=offsets[(b+j)%side,(a+i)%side]
                d=(sample[:,:,0]+(a+i-u))**2+(sample[:,:,1]+(b+j-v))**2
                d=d.astype(np.float32)
                second=np.minimum(second,np.maximum(near,d))
                near=np.minimum(near,d)
        return (np.sqrt(second)-np.sqrt(near))*(n/side)
    grit=noise(780)
    grit2=noise(268)+.56*grit
    load=noise(5)+noise(15)*.51+noise(55)*.28+.13*grit2
    d=cells(67,1.0)
    fine=cells(910,.42)
    split=clamp(1.7-d/(1.33+.99*clamp(load+.32)))*clamp(.85+load*.9)
    web=clamp(1.5-fine/(1.1+.35*clamp(grit)))*clamp(.12+1.15*(load-.45))
    fracture=np.maximum(split,web)
    flake=clamp((1.2-d/11)*clamp(load+.5)+.1*grit2)
    potholes=clamp(2.8*(load+.55*noise(24)+.25*grit2-2.11))
    aggregate=clamp(.84+.075*grit+.065*grit2+.047*noise(38)-.33*flake-.48*potholes)
    aggregate*=1-.91*fracture
    aggregate+=clamp(1-np.abs(d-4)/2)*clamp(load+.3)*.21
    gust=noise(4,2)+noise(7,3.4)*.55+.24*noise(18,4.7)+.12*grit2-.29*load
    sand=clamp((gust-.56)*.59)*.78+clamp(.08+.068*grit2+.06*load)
    sand*=1-.74*fracture
    paint=clamp(1.14-.47*grit2-.5*load-.86*flake-.88*sand)*(1-.99*fracture)
    return (np.stack([clamp(paint),clamp(sand),clamp(aggregate)],axis=2)*255).astype(np.uint8)


if __name__=="__main__":
    dest=Path(__file__).resolve().parents[3]/"ArtSource/Greyline/Textures/NY_spall.png"
    if not cv2.imwrite(str(dest),create()):
        raise IOError(dest)
    print("PAVEMENT_MASK_READY",dest)

