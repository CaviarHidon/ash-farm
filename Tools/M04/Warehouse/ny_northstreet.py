"""Brooklyn reserve frontage and the district trades, in the unturned shop frame."""
from math import cos, hypot, sin, tau

import ny_housing
from ny_trades import NAMES


def local(lot):
    return lot is not None and ny_housing.farm_neighbourhood(lot)


# Small cut-metal pictograms on the new trades. Coordinates are in tenths
# of the enamel square, y upwards. Separate runs keep counters hollow.
_MARKS = {
    "BAKERY": ("40 48", "46 17 19", "43 14 16", "46 77 79", "43 74 76"),
    "COFFEE": ("16 66 63 52 32 22 16", "66 86 85 64", "11 81", "49 47"),
    "MILL": ("11 77", "17 71", "44 61 31 44", "44 26 05", "44 62 83"),
    "PRESERVES": ("17 77 72 61 21 12 17", "08 88", "15 75", "13 73"),
    "ICE HOUSE": ("40 48", "17 71", "11 77", "64 84", "04 24"),
    "TAILOR": ("24 02 11 23 24 78", "54 72 61 43 54 18"),
    "COBBLER": ("18 48 45 63 83 81 11 18", "13 63", "36 56"),
    "BARBER": ("17 77 71 11 17", "13 57", "15 37", "31 75", "51 73"),
    "CLOCKS": ("01 07 18 78 87 81 70 10 01", "47 44 63"),
    "OPTICS": ("04 25 34 32 11 02 04", "54 65 84 82 71 52 54", "34 54"),
    "CYCLES": ("03 24 33 21 01 03", "53 64 83 81 61 53", "13 36 53 65 57"),
    "TIRES": ("14 26 47 66 74 62 41 22 14", "04 84", "40 48", "11 77"),
    "BATTERIES": ("17 77 71 11 17", "38 58", "55 35 44 54 33"),
    "WELDING": ("05 34 32 41 71 77 37 34", "55 75", "13 02", "16 08"),
    "TOOLS": ("01 45 48 67 56 65 76 85 54 21 01",),
    "POTTERY": ("28 68 65 84 62 61 21 22 04 25 28", "25 65"),
    "LOOM": ("17 77 71 11 17", "31 37", "51 57", "15 75", "13 73"),
    "CARPENTRY": ("01 56 78 87 65 10 01", "35 32", "53 56"),
    "PAINT": ("17 77 74 14 17", "74 84 82 42 40"),
    "GLASS": ("08 88 44 08", "44 41", "21 61", "26 66"),
    "POST": ("16 76 71 11 16 43 76",),
    "PRINT": ("16 76 72 12 16", "26 28 68 66", "23 63 60 20 23"),
    "MAPS": ("01 07 38 56 87 81 50 32 01", "32 38", "50 56"),
    "PHOTO": ("06 26 38 58 66 86 81 01 06", "24 45 64 42 24"),
    "NEWS": ("27 77 71 11 16", "27 21", "45 65", "43 63"),
    "PIANOS": ("07 87 81 01 07", "21 27", "41 47", "61 67"),
    "RECORDS": ("03 06 28 68 86 82 60 20 03", "24 46 64 42 24"),
    "CINEMA": ("17 77 71 11 17", "36 64 32 36"),
    "BOXING": ("21 51 54 75 77 58 28 17 15 24 21", "23 53", "45 65"),
    "FITNESS": ("04 84", "22 26", "13 15", "62 66", "73 75"),
    "DENTAL": ("48 28 17 30 44 60 77 68 48",),
    "VET": ("13 41 73 45 13", "16 17", "37 38", "57 58", "76 77"),
    "BATHS": ("06 86 72 12 06", "16 18 38 37", "21 20", "61 60"),
    "CLASSROOM": ("41 12 17 46 77 72 41 46",),
    "CHAPEL": ("11 14 47 74 71 11", "31 34 54 51", "46 49", "38 58"),
    "HONEY": ("04 27 67 84 61 21 04", "24 45 64 43 24"),
    "COMPOST": ("11 47 77 74 41 11 55",),
    "PUMPS": ("48 14 12 31 51 72 74 48", "35 33 42"),
    "WEATHER": ("10 70", "40 48", "17 77 63 23 17", "47 44"),
    "SOLAR": ("12 26 66 72 12", "14 74", "41 46", "28 68"),
}


def sign(d, style, x, y, z, length):
    """Each lettering run sits clear of both the backing and rolled tin rim."""
    name = NAMES[style]
    land = ("oxblood","grease","dark","rust","painted","ink","olive","dark")[(style-10)//5]
    end = length*.5
    def patch(mat, depth, pts):
        d.surface(mat,[(x+a,y-depth,z+b) for a,b in pts],[tuple(range(len(pts)))])
    # Five distinct die-cut ends and a sector-specific porcelain finish.
    inset,clip = ((0,0),(.13,.13),(.22,.32),(.11,.31),(.26,.17))[style%5]
    if clip:
        rim = [(end-inset,-.365),(end,clip-.365),(end,.365-clip),(end-inset,.365)]
        patch(land,0,rim+[(-a,b) for a,b in reversed(rim)])
    else:
        patch(land,0,[(-end,-.365),(end,-.365),(end,.365),(-end,.365)])
    k = .048
    for path in _MARKS[name]:
        pts = [(k*(int(p[0])-4)-end+.51,k*(int(p[1])-4)) for p in path.split()]
        for (a,b),(u,v) in zip(pts,pts[1:]):
            scale = .022/hypot(u-a,v-b)
            dx,dy = (u-a)*scale,(v-b)*scale
            patch("paper",.012,[(a-dx+dy,b-dy-dx),(u+dx+dy,v+dy-dx),
                                (u+dx-dy,v+dy+dx),(a-dx-dy,b-dy+dx)])
    patch("brass",.011,[(a-end,b) for a,b in ((.86,-.27),(.9,-.27),(.9,.27),(.86,.27))])
    d.sign("enamel",name,(x+.34,y-.019,z),min(.444,(length-1.32)/len(name)))


class _Front:
    """Coordinates along the wall, distance out, height from grade."""
    def __init__(self,d,x,front):
        self.d,self.x,self.y = d,x,front

    def at(self,u,v,z):
        return self.x+u,self.y-v,z

    def box(self,mat,u,v,z,w,depth,h,bevel=0):
        self.d.block(mat,self.at(u,v,z),(w,depth,h),bevel=bevel)

    def tie(self,mat,a,b,width):
        self.d.beam(mat,self.at(*a),self.at(*b),width)

    def pipe(self,mat,a,b,r,n=10):
        self.d.tube(mat,self.at(*a),self.at(*b),r,n)

    def sheet(self,mat,pts):
        face = tuple(range(len(pts)))
        self.d.surface(mat,[self.at(*p) for p in pts],[face,face[::-1]])

    def lettering(self,mat,txt,u,v,z,size,side="front"):
        self.d.sign(mat,txt,self.at(u,v,z),size,side)


def _blade(f,u,style,colour):
    """Suspended double-sided signs read down the Q station approach."""
    letters = {0:"WASH",1:"FOOD",2:"RX",6:"ROOMS",9:"WATER"}[style]
    height = .56*len(letters)+.32
    bottom = 3.09
    top = bottom+height
    f.box("face_steel",u,.17,top-.41,.32,.35,1.95)
    for z in (top+.31,top-1.14):
        f.tie("rust",(u,.13,z),(u,1.96,z),.104)
        for k in (-1,1):
            f.box("brass",u+k*.1,.34,z,.05,.056,.09)
    f.tie("face_steel",(u,.32,top-.62),(u,1.21,top+.32),.075)
    for v in (1.13,1.76):
        f.pipe("steel",(u,v,top+.31),(u,v,top),.033)
    f.box("face_steel",u,1.437,top-height/2,.226,.91,height,.032)
    for side,face in ((-1,"left"),(1,"right")):
        f.box(colour,u+side*.116,1.437,top-height/2,.041,.827,height-.12)
        for i,letter in enumerate(letters):
            f.lettering("paper",letter,u+side*.154,1.437,top-.44-i*.56,.427,face)
    for i in range(2*len(letters)):
        f.pipe("warm" if (style+i)%4 else "ink",
               (u,1.891,top-.29-i*.28),(u,1.934,top-.29-i*.28),.037,8)


def _canvas(f,left,right,colour,style):
    """A patched extension on the bent original awning, outside the main board."""
    count = round((right-left)/.39)
    def edge(t):
        return (left+(right-left)*t,2.07+.062*sin(t*8),2.777-.118*sin(t*tau/2))
    for i in range(count):
        a,b = i/count,(i+1)/count
        u,v,h = edge(a)
        x,y,z = edge(b)
        mat = "canvas" if i%3==style%3 else colour
        f.sheet(mat,[(u,1.16,3.035),(u,v,h),(x,y,z),(x,1.16,3.035)])
        drop = .086 if i==count-2 else .167
        f.sheet(mat,[(u,v,h),(u,v+.017,h-drop),((u+x)/2,(v+y)/2+.03,(h+z)/2-drop-.041),
                     (x,y+.017,z-drop),(x,y,z)])
        f.tie("face_steel",(u,v-.014,h-.015),(x,y-.014,z-.015),.027)
    for t in (0,1):
        end = edge(t)
        f.tie("rust",(end[0],.16,3.43),end,.046)
        f.tie("zinc",(end[0],.09,2.69),end,.038)
        f.pipe("brass",end,(end[0],end[1]+.064,end[2]),.048)


def _bin(f,u,v,z,stock):
    """Local relief crates have open corners and individual slats."""
    f.box("wood",u,v,z+.042,.894,.632,.084)
    for side in (-1,1):
        for x in (-.4,.4):
            f.box("face_wood",u+x,v+.249*side,z+.205,.063,.07,.41)
        for height in (.15,.31):
            f.box("face_wood",u,v+.308*side,z+height,.876,.05,.106)
            f.box("wood",u+.443*side,v,z+height,.045,.65,.106)
    f.box("paper",u+.16,v+.346,z+.31,.236,.021,.094)
    f.box("ink",u+.16,v+.36,z+.31,.174,.01,.034)
    if stock=="cans":
        for i in (-1,0,1):
            for j in (-1,1):
                x,y = u+i*.209,v+j*.106
                f.pipe("steel",(x,y,z+.091),(x,y,z+.447),.101)
                f.pipe("oxblood" if i!=j else "olive",(x,y,z+.118),(x,y,z+.426),.104)
                f.pipe("face_zinc",(x,y,z+.447),(x,y,z+.462),.107)
    if stock=="linen":
        for j in range(5):
            f.box("olive" if j==3 else "canvas",u+.025*sin(j),v,z+.14+j*.096,
                  .695,.411,.103,.042)


def _refill(f,u):
    """Two filter columns share a manifold, meter and low fill spout."""
    for i in (-1,1):
        x=u+i*.361
        f.pipe("painted",(x,.64,.12),(x,.64,1.82),.303,16)
        for z in (.12,.38,1.42,1.81):
            f.pipe("face_steel",(x,.64,z),(x,.64,z+.062),.323,16)
        f.pipe("rust",(x,.64,1.85),(x,.64,2.14),.065)
        f.box("paper",x,.947,1.23,.26,.027,.21)
        f.lettering("ink","A" if i<0 else "B",x,.976,1.23,.146)
    f.pipe("rust",(u-.43,.64,2.14),(u+.43,.64,2.14),.07)
    f.pipe("steel",(u,.64,2.14),(u,1.113,2.14),.068)
    f.pipe("brass",(u,1.113,2.14),(u,1.113,.84),.05)
    f.pipe("face_steel",(u,1.056,1.73),(u,1.24,1.73),.187,18)
    f.pipe("enamel",(u,1.24,1.73),(u,1.25,1.73),.16,18)
    for i in range(-4,5):
        def tick(r):
            return u+sin(i*.566)*r,1.267,1.73+cos(i*.566)*r
        f.tie("ink",tick(.113),tick(.14),.012)
    f.tie("oxblood",tick(0),(u-.098,1.269,1.791),.021)
    f.pipe("brass",(u,1.113,.84),(u,1.331,.84),.055)
    f.pipe("brass",(u,1.331,.84),(u,1.331,.73),.049)
    f.box("dark",u,1.297,.173,.739,.48,.135)
    for i in range(-4,5):
        f.box("face_zinc",u+.076*i,1.297,.245,.033,.43,.023)


def _bulletin(f,u,style):
    """Service board fixed below the boarded light, above the dusty kick rail."""
    mat = ("painted","oxblood","olive","dark","rust")[style%5]
    f.box("face_wood",u,.18,.513,1.326,.136,.534,.039)
    f.box(mat,u,.256,.514,1.282,.022,.47)
    f.lettering("paper","BK  /  %02d"%(style+1),u,.282,.57,.171)
    for side in (-1,1):
        f.box("brass",u+.585*side,.271,.5,.036,.025,.339)
    for i in (-2,-1,0,1,2):
        f.box("old_paint" if i<=0 else "grease",u+.197*i,.274,.4,.157,.018,.041)


def shop(d,lot,kind,style,x,front,w,blown):
    f = _Front(d,x,front)
    jamb = w/2-min(w*.15,2.45)
    if jamb>3.54:
        _bulletin(f,-blown*(jamb+2.17)/2,style)
    if lot not in ((12,-8),(13,-8),(12,-7)) or kind!="row" or style not in (0,1,2,6,9):
        return
    colour = {0:"painted",1:"oxblood",2:"olive",6:"dark",9:"patina"}[style]
    # Corner mount stays on the solid pier, beyond the upper pane returns.
    _blade(f,blown*(w/2-.483),style,colour)
    side = 1 if style in (0,2,9) else -1
    lo,hi = sorted((side*3.13,side*min(w*.414,7.94)))
    if hi-lo>1.2:
        _canvas(f,lo,hi,colour,style)
    if style==9:
        _refill(f,-6.07)
        f.box("dark",-6.07,.38,2.439,2.65,.077,.36)
        f.lettering("enamel","REFILL   /   8 L",-6.07,.435,2.439,.212)
    elif style in (0,1):
        u=side*(jamb-.94)
        _bin(f,u,.77,.091,"cans" if style==1 else "linen")
        _bin(f,u-side*1.03,.721,.091,None)
        _bin(f,u-side*1.03,.721,.501,"linen" if style==0 else "cans")
    elif style==6:
        # A sprung parcel bank for the rooms above. Keep the blast side clear.
        for i in range(5):
            u = -2.93-.389*i
            f.box("face_steel",u,.49,.453,.37,.42,.716,.031)
            for z in (.303,.629):
                f.box("painted" if i!=3 else "rust",u,.707,z,.315,.029,.285)
                f.box("paper",u,.729,z+.06,.203,.017,.056)
                f.box("brass",u+.091,.741,z-.052,.046,.043,.051)
        _bin(f,-5.39,.724,.091,"linen")
    elif style==2:
        for i in range(2):
            u=3.31+i*.936
            f.box("olive",u,.683,.468,.884,.643,.742,.037)
            f.box("face_steel",u,.683,.815,.917,.692,.106)
            for w,h in ((.32,.104),(.104,.32)):
                f.box("paper",u,1.019,.474,w,.012,h)


def salvage(scene,district):
    """The fourth North Street lot is a cellar. No intact rooms or utility lights."""
    for home in ny_housing.inventory()[0][13,-7]:
        if not home.ruined:
            continue
        d = district(scene,home.x,home.y)
        d.orient(home.x,home.y,home.yaw)
        f = _Front(d,home.x,home.y-.46*home.h)
        for s in (-1,1):
            f.tie("rust",(s*1.641,.087,.12),(s*1.641,.087,1.581),.082)
            f.tie("rust",(s*1.641,.087,.799),(s*1.641,-.49,.135),.069)
        f.box("face_wood",0,.157,1.109,3.794,.073,.647)
        f.box("dark",0,.21,1.11,3.519,.055,.523)
        f.lettering("paper","NORTH ST   /   UNSAFE",0,.255,1.119,.19)
        for j in range(-6,7):
            f.tie("old_paint",(j*.257-.062,.194,.535),(j*.257+.056,.194,.672),.086)
        f.box("rust",0,.135,.612,3.636,.063,.224)
        for i in (0,1):
            _bin(f,2.89+i*.952,-.141,.155,None)
