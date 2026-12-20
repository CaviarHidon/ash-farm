"""Generate the two PBR surfaces used by the city detail meshes.

Run from the project root in a Python with numpy, Pillow and OpenCV.
All lettering and relief are generated at authoring time. No input images.
"""
from pathlib import Path
from functools import lru_cache
import os

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[3]/"ArtSource/Greyline/Textures"
FONTS = Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"


def field(r,n,p):
    block = r.standard_normal((n//p,n//p),dtype=np.float32)
    a = np.arange(n,dtype=np.float32)/p
    return cv2.remap(block,*np.meshgrid(a,a),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)


def save(slug,colour,height,occlusion,roughness,metallic):
    dx = np.roll(height,1,1)-np.roll(height,-1,1)
    dy = np.roll(height,1,0)-np.roll(height,-1,0)
    normal = np.dstack((dx,dy,np.ones_like(dx)))
    normal *= 127/np.linalg.norm(normal,axis=2)[:,:,None]
    for key,data in (("color",colour),("normaldx",normal+128),
                     ("orm",np.dstack((occlusion,roughness,metallic)))):
        path = OUT/(slug+"_"+key+".jpg")
        Image.fromarray(data.clip(0,255).astype("uint8")).save(path,quality=96,subsampling=0)


def masonry():
    # Eight 220 mm stretchers and 32 courses of 75 mm per tile. These
    # dimensions must agree with the moulded courses and UVs in ny_architecture.
    r = np.random.default_rng(4212)
    n = 1024
    y,x = np.indices((n,n),dtype='f')
    sand,pores,flaking,base = [field(r,n,p) for p in (1,2,8,64)]
    a = y + pores*.31 + .13*sand + .44*flaking
    i = np.floor(a/32).astype(int)
    b = x+(i%2)*64+field(r,n,4)*.5+.18*sand+base*.68
    j = np.floor(b/128).astype(int)
    edge = np.minimum(16-abs(a%32-16),.74*(64-abs(b%128-64)))
    edge -= np.clip((pores*.55-flaking-1.47)*1.75,0,4.3)
    lip = np.clip((edge-.92)/2.18,0,1)
    depth = lip*lip*(3-2*lip)
    tint = r.normal(size=(32,8,3)).astype('f')[i%32,j%8]
    # Keep variation on the bricks themselves. A bright patch of efflorescence
    # on this small repeat would form a visible grid across multi-storey walls.
    red = np.array((155,105,80),dtype='f') + tint*(5,4,3)+tint[:,:,:1]*9
    cement = np.array((144,135,119),dtype='f')
    dust = np.maximum(base+flaking*.37+pores*.27-.36,0)
    cloud = np.clip(.67*field(r,n,128)+.31*flaking+pores*.19+base*.39-1.08,0,1)
    # Wrapped soot runs, broken clay inclusions and exposed joint sand.
    streak = cv2.remap(r.standard_normal((6,192),dtype='f'),x*(192/n),y*(6/n),
                       cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    pits = ((pores+.34*sand+.47*base-1.32)*1.49).clip(0,1)
    chip = ((-pores+.76*flaking+base*.45-1.71)*1.31).clip(0,1)*depth
    colour = cement+(red-cement)*depth[:,:,None]
    colour += (4*base+2*streak+8*pores+5*flaking+8*sand+5*dust-19*pits-16*chip)[:,:,None]
    colour += (np.array((202,197,169))-colour)*cloud[:,:,None]*.2
    # A deep recess with a softly rounded arris. Keep peaks finite so steep
    # normals don't sparkle on brick sides or on a distant grazing view.
    height = depth*(1.92+.14*tint[:,:,0])+.065*sand+.13*pores+.23*flaking-.34*chip-.27*pits
    height = .59*height+.41*(np.roll(height,1,1)+np.roll(height,-1,1)+
                            np.roll(height,1,0)+np.roll(height,-1,0))*.25
    save("NY_brick",colour,height,163+depth*87-34*pits-27*chip,
         201+flaking*11+pores*9+chip*22+24*(1-depth),depth*0)


@lru_cache(None)
def font(name,size):
    return ImageFont.truetype(str(FONTS/name),size)


def atlas():
    r = np.random.default_rng(174)
    n = 2048
    canvas = Image.new("RGB",(n,n),(47,43,39))
    d = ImageDraw.Draw(canvas)
    def box(x,y,w,h,c,stroke=None,l=1):
        d.rectangle((x,y,x+w-1,y+h-1),fill=c,outline=stroke,width=l)
    def mark(x,y,txt,size,colour,face="ARIALNB.TTF",anchor="mm"):
        d.text((x,y),txt,font=font(face,size),fill=colour,anchor=anchor)
    def ring(x,y,radius,c,t=3):
        d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=c,width=t)
    def pin(x,y):
        d.ellipse((x-5,y-4,x+5,y+6),fill="#201C19")
        d.ellipse((x-4,y-4,x+4,y+3),fill="#948777")
        d.line((x-2,y+2,x+2,y-2),"#3B302B",2)
    white,black,yellow="#F0E3C3","#232425","#E8B363"
    shops = (("LAUNDRY","WASH  /  DRY","327078"),("PROVISIONS","FOOD DEPOT","974D30"),
             ("PHARMACY","MEDICAL AID","376659"),("RADIO","FIELD REPAIR","384951"),
             ("CANTEEN","HOT MEALS","844030"),("BOOKS","PUBLIC ARCHIVE","5C4638"),
             ("LODGING","NIGHT DESK","335561"),("SOCIAL CLUB","OPEN  7  DAYS","81453B"),
             ("NURSERY","SEED BANK","4A654A"),("WATER","FILTER  /  REFILL","2D5D68"))
    for i,(word,tag,c) in enumerate(shops):
        x,y = i%2*1024,i//2*144
        box(x,y,1024,144,"#"+c)
        box(x+15,y+14,994,116,None,white,2)
        box(x+25,y+22,119,100,white)
        mark(x+85,y+67,"%02d"%(i+1),79,"#"+c,"impact.ttf")
        mark(x+442,y+65,word,93 if len(word)<9 else 83,white,"impact.ttf")
        box(x+741,y+23,3,96,white)
        mark(x+874,y+43,"N Y   /   S E C T O R",19,white,"consolab.ttf")
        mark(x+874,y+80,tag,31,white)
        for k in range(7):
            u = x+776+k*29
            d.polygon([(u,y+112),(u+15,y+112),(u+21,y+103),(u+6,y+103)],yellow)
        for a in (24,999):
            for b in (22,121):
                pin(x+a,y+b)
        for _ in range(22):
            u,v = x+int(r.integers(5,969)),y+int(r.integers(10,128))
            d.line((u,v,u+int(r.integers(6,47)),v+int(r.integers(-6,6))),"#604638",int(r.integers(1,4)))
    for i in range(8):
        x,y = 512*(i%4),720+i//4*352
        frame = ("#705444","#616459","#584641","#776B5A")[i%4]
        box(x,y,512,352,frame)
        for j in range(2):
            a = x+8+j*249
            box(a,y+6,246,342,"#332E2B","#948572",3)
            for k in (0,1):
                u = a+10+k*116
                for v,h in ((y+14,95),(y+118,212)):
                    for q in range(h):
                        g = q/h
                        value = int((10+35*g**.8)*r.choice((.91,1.,1.03)))+(i%3)*6
                        d.line((u,v+q,u+108,v+q),(value-3,value+4,value+10),1)
                    if r.random()<.37:
                        for q in range(0,int(r.uniform(.21,.98)*h),10):
                            box(u,v+q,109,8,"#6B6559" if i%2 else "#4E504A")
                            box(u,v+q,109,1,"#A09A8E")
                    elif r.random()<.35:
                        for m in range(3):
                            box(u+10*m,v,9,h,("#534D43","#857769","#675B49")[m])
                    if r.random()<.52:
                        top = [(u+int(t*108/10),v+int(h*r.uniform(.02,.73))) for t in range(11)]
                        d.polygon([(u,v+h)]+top+[(u+108,v+h)],"#141918")
                        d.line(top,"#808382",1)
                        for t in (3,7):
                            p,q = top[t]
                            d.line((p,q,p+6,q-16,p-2,max(v,q-27),p+7,v),"#B2AE98",1)
                    box(u+1,v,107,6,"#1B1C1C")
                    box(u-3,v,3,h,"#A29783")
                    box(u,v+h,110,2,"#AFA28A")
                box(u-5,y+109,116,8,frame)
            if (i+j)%4==1:
                for q in (0,84):
                    d.polygon([(a,y+192+q),(a+244,y+126+q),(a+244,y+176+q),(a,y+242+q)],"#816249")
                    d.line((a,y+192+q,a+244,y+126+q),"#BE9971",3)
                    for b in (15,223):
                        pin(a+b,y+215+q-b*.27)
        box(x,y+338,512,10,"#998B79")
    # Civil-defence prints, inspection stickers, service panels and ribbed steel.
    for i,(word,sub,c) in enumerate((("EVAC","ROUTE   04","#AA4228"),("WATER","RATIONS","#34636A"),
                                    ("SHELTER","LEVEL   01","#4B5548"),("RELAY","88.4  MHz","#98552E"))):
        x,y = i*320,1424
        box(x,y,320,480,"#D5C39F")
        box(x+13,y+11,294,458,None,c,4)
        box(x+23,y+22,274,45,c)
        mark(x+160,y+43,"CIVIL    DEFENCE",26,white,"consolab.ttf")
        mark(x+160,y+115,word,74,c,"impact.ttf")
        ring(x+160,y+236,75,c,6)
        if i==0:
            d.polygon([(x+a,y+b) for a,b in [(103,220),(165,220),(165,192),(219,234),(165,278),(165,250),(103,250)]],c)
        elif i==1:
            d.ellipse((x+123,y+213,x+197,y+285),fill=c)
            d.polygon([(x+124,y+242),(x+160,y+177),(x+196,y+242)],c)
        elif i==2:
            d.line([(x+115,y+230),(x+160,y+194),(x+205,y+230)],c,18)
            box(x+129,y+226,62,46,c)
            box(x+150,y+242,20,34,"#D5C39F")
        else:
            for q in (15,32,50):
                ring(x+160,y+218,q,c,5)
            box(x+155,y+216,10,69,c)
        mark(x+160,y+350,sub,45,c,"impact.ttf")
        for q in range(5):
            box(x+35,y+392+q*10,int(r.integers(140,245)),4,black)
    x,y = 1280,1424
    box(x,y,320,480,"#6E7065")
    box(x+12,y+12,296,455,"#394B4A","#A7A28B",5)
    box(x+26,y+29,268,171,"#1C2020","#72685B",5)
    for j in range(2):
        a,b=x+98+j*125,y+110
        d.ellipse((a-54,b-54,a+54,b+54),fill="#DAC998",outline=black,width=6)
        for k in range(23):
            t = k*.19-3.65
            d.line((a+39*np.cos(t),b+39*np.sin(t),a+46*np.cos(t),b+46*np.sin(t)),black,3)
        d.line((a,b,a+36-j*57,b-19),"#9E2313",6)
    box(x+31,y+219,258,56,yellow)
    mark(x+162,y+244,"HIGH  VOLTAGE",32,black)
    for j in range(9):
        box(x+53,y+302+j*14,213,8,black)
        box(x+53,y+310+j*14,213,2,"#989681")
    for u in (26,294):
        for v in (25,451):
            pin(x+u,y+v)
    x=1600
    for j in range(20):
        box(x,y+j*24,448,24,"#625C53")
        box(x,y+j*24+1,448,15,"#8A8475")
        box(x,y+j*24+2,448,3,"#AA9C83")
        box(x,y+j*24+19,448,5,"#342D2A")
    box(0,1904,2048,144,"#302D2B")
    for i in range(24):
        a=i*86
        d.polygon([(a-12,2034),(a+34,2034),(a+98,1916),(a+52,1916)],yellow)
    for i in range(8):
        x=i*256
        box(x+7,1910,242,130,black)
        box(x+14,1918,228,114,"#34494C","#D0BD97",3)
        mark(x+129,1962,("17B","52A","94","04","113","226","83C","15")[i],71,white,"ARIALNB.TTF")
        mark(x+129,2011,"BLK   /   NY",18,yellow,"consolab.ttf")
    colour = np.array(canvas,dtype='f')
    grit,pits,paint,stain = [field(r,n,p) for p in (1,4,18,80)]
    score = cv2.resize(r.standard_normal((14,n//3),dtype="f"),(n,n))
    worn = ((pits*.79+paint*.62+stain*.43+grit*.45+score*.31-1.2)*2.8).clip(0,1)
    worn[720:1424] *= .46
    colour += (np.array([99,68,48])-colour)*worn[:,:,None]
    colour += (grit*9+stain*10+paint*5+pits*5+score*6)[:,:,None]
    recess = colour[:,:,0]*.005+grit*.04+pits*.07-worn*.36
    roughness = 163+pits*14+worn*37
    roughness[720:1424] -= 48
    save("NY_print",colour,recess,240+grit*6-worn*29,roughness,35+worn*61)


if __name__=="__main__":
    masonry()
    atlas()
