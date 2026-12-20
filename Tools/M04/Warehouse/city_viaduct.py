"""Street-level fittings on the existing elevated railway bents.

X runs along the railway and positive Y faces the outside curb. A pier owns
its own local origin at the centre of the steel shaft on top of its pedestal.
All exposed faces use existing street materials. No collision or new lights.
"""
from math import cos, sin, tau

import lost_city
import ny_access
import ny_transit as rail


def _rivet(m, p, axis, radius=.031, mat="dark"):
    """Low six-sided head. The hidden back sits just inside the strap."""
    x,y,z = p
    a,b = axis
    verts = [(x-a*.002-b*radius*cos(i*tau/6),y-b*.002+a*radius*cos(i*tau/6),
              z+radius*sin(i*tau/6)) for i in range(6)]
    verts.append((x+a*radius*.56,y+b*radius*.56,z))
    m.surface(mat,verts,[(i,(i+1)%6,6) for i in range(6)])


def _shoe(city):
    # The bed joint follows the 1.61 by 1.11 m concrete block. The same
    # casting sits on a low grout bed where the pier starts at road level.
    m = city.model("ViaductShoe")
    m.block("concrete_dark",(0,0,.014),(1.53,1.026,.068),bevel=.012)
    m.block("dark",(0,0,.078),(1.481,.993,.067))
    m.block("steel",(0,0,.129),(1.404,.953,.047))
    for s in (-1,1):
        # Small triangular stiffeners between the base and the shaft. Their
        # cut tips and turned edges show when looking down onto the shoe.
        for t in (-1,1):
            profile = [(.314,.149),(.456,.149),(.456,.204),(.341,.464),(.314,.464)]
            verts = [(s*x,t*y,z) for x in (.357,.402) for y,z in profile]
            faces = [(4,3,2,1,0),tuple(range(5))]
            faces.extend((i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5))
            m.surface("rust" if t==-1 else "steel",verts,
                      faces if s*t>0 else [f[::-1] for f in faces])
        # Exposed studs stand proud of the hex nuts. Offset the centre nuts
        # from the corners and keep the outer passage clear for the downpipe.
        for y in (-.361,0,.361):
            x = s*.632
            m.tube("rust",(x,y,.149),(x,y,.174),.061,8)
            m.tube("steel",(x,y,.17),(x,y,.225),.046,6)
            m.tube("dark",(x,y,.223),(x,y,.252 if s<0 else .241),.025,6)
        # Heel plate and first line of rivets facing approaching traffic.
        m.block("steel",(s*.546,0,.281),(.035,.515,.264))
        for y in (-.179,.179):
            for z in (.211,.35):
                _rivet(m,(s*.563,y,z),(s,0))

    # Reflective enamel fragments on the approach faces of the concrete
    # pedestal only. Keep the metal edge and four worn screw heads.
    m = city.model("ViaductMarker")
    for s in (-1,1):
        m.block("steel",(s*.807,0,-.479),(.023,.432,.597))
        m.block("dark",(s*.821,0,-.479),(.009,.399,.554))
        for i in range(3):
            z = -.709+i*.141
            pts = [(s*.827,y,z+dz) for y,dz in
                   ((-.187,0),(.187,.112),(.187,.193),(-.187,.081))]
            m.surface("old_paint" if i<2 else "ochre",pts,
                      [(0,1,2,3) if s>0 else (3,2,1,0)])
        for t in (-1,1):
            for z in (-.219,-.737):
                _rivet(m,(s*.827,t*.158,z),(s,0),.013,"steel")


def _shaft(city):
    # Four angle irons turn the corners of the existing 1.07 x .67 box.
    # Only the straight length is stretched. Rivet heads keep their size.
    m = city.model("ViaductAngles")
    for s in (-1,1):
        for t in (-1,1):
            m.block("steel",(s*.55,t*.287,.5),(.042,.171,1))
            m.block("dark",(s*.496,t*.35,.5),(.115,.042,1))
        m.block("dark",(0,s*.341,.5),(.063,.026,1))

    m = city.model("ViaductBatten")
    for s in (-1,1):
        # Strap the two flanges and the centre seam. A shorter strap
        # bridges the return, with a mismatched replacement on one face.
        m.block("steel",(0,s*.372,0),(1.16,.048,.236))
        m.block("rust" if s<0 else "steel",(s*.577,0,0),(.044,.771,.234))
        for t in (-1,1):
            for z in (-.061,.061):
                _rivet(m,(t*.481,s*.396,z),(0,s))
                _rivet(m,(s*.599,t*.275,z),(s,0))
            _rivet(m,(0,s*.396,t*.064),(0,s),.023)

    m = city.model("ViaductKnee")
    # Existing RailCap bottom flange is 1.6405 m below the rail. A spreader
    # plate immediately underneath connects it to all four column angles.
    m.block("steel",(0,0,-1.671),(1.235,.799,.086))
    m.block("dark",(0,0,-1.741),(1.184,.763,.064))
    # Existing diagonal is 54 cm wide. The two gussets meet it on either
    # side and return onto the inner face of the shaft.
    for s in (-1,1):
        plate = [(-.332,-3.682),(-1.105,-2.977),(-1.08,-2.505),
                 (-.411,-2.633),(-.332,-2.731)]
        pts = [(s*x,y,z) for x in (.262,.311) for y,z in plate]
        faces = [tuple(range(5)),(9,8,7,6,5)]
        faces.extend((i,5+i,5+(i+1)%5,(i+1)%5) for i in range(5))
        m.surface("rust",pts,faces if s>0 else [f[::-1] for f in faces])
        m.block("steel",(s*.302,-.367,-3.172),(.184,.086,.989))
        for y,z in ((-.478,-3.326),(-.669,-3.173),(-.86,-3.02),(-.99,-2.708)):
            _rivet(m,(s*.311,y,z),(s,0),.041,"steel")
        for z in (-3.534,-3.101,-2.759):
            _rivet(m,(s*.353,-.41,z),(0,-1),.033)


def _drain(city):
    # One leader on the platform side of each station. The bowl attaches
    # beneath the deck at rail + .51. Its offset clears the transverse cap
    # and the original station bearing, then returns close to the shaft.
    m = city.model("ViaductHopper")
    m.block("dark",(.972,.458,.458),(.451,.432,.113))
    m.block("steel",(.972,.458,.36),(.299,.316,.097))
    m.tube("rust",(.972,.458,.328),(.972,.458,.12),.114)
    line = ((.972,.458,.145),(.972,.458,-1.811),(.88,.458,-1.961),
            (.309,.458,-2.256),(.213,.458,-2.407))
    for a,b in zip(line,line[1:]):
        m.tube("dark",a,b,.074)
    m.block("rust",(.768,.345,-1.185),(.468,.273,.098))
    for x,z in ((.972,-1.185),(.972,-1.80),(.213,-2.41)):
        m.tube("steel",(x,.458,z-.064),(x,.458,z+.064),.097)
    m.tube("rust",line[2],line[1],.084)
    m.tube("steel",line[4],line[3],.085)

    m = city.model("ViaductLeader")
    m.tube("dark",(.213,.458,0),(.213,.458,1),.072)
    for z in (.108,.482,.856):
        m.block("rust",(.213,.371,z),(.235,.095,.014))
        m.tube("steel",(.213,.458,z-.005),(.213,.458,z+.005),.087)

    m = city.model("ViaductBoot")
    m.tube("rust",(.213,.458,.103),(.213,.458,.713),.093)
    m.tube("steel",(.213,.458,.649),(.213,.458,.737),.107)
    m.tube("dark",(.213,.458,-.013),(.213,.458,.186),.114)
    m.block("steel",(.213,.369,.397),(.228,.111,.099))
    m.tube("dark",(.213,.458,.356),(.213,.458,.438),.102)


class _Bent:
    """Read the original column offsets, including the Broadway exceptions."""
    def __init__(self):
        self.columns = []
        self.pads = {}

    def block(self, mat, p, size):
        if mat=="rust":
            self.columns.append(p[:2])
        elif mat=="concrete_dark":
            self.pads[p[:2]] = p[2]+size[2]/2

    def beam(self,*args):
        pass


def _parked(stops):
    """Some wrecks are already hard against a leg. Keep detail above them."""
    cars = []

    class Survey(ny_access._Surveyor):
        def surface(self,mat,verts,faces):
            # ny_autos' low floor pan is the only full-length rubber shell.
            # Expand it by the overhang of the steel bumpers and door trim.
            if mat!="rubber" or len(verts)<12 or max(p[2] for p in verts)>.45:
                return
            x,y,_ = zip(*verts)
            if max(max(x)-min(x),max(y)-min(y))<4:
                return
            x,y,_ = zip(*(self.point(p) for p in verts))
            cars.append((min(x)-.23,max(x)+.23,min(y)-.23,max(y)+.23))

    lost_city._streets(Survey(None,"NY_Streets"),*rail.network(),set(stops))
    lost_city._breakdown(Survey(None,"NY_Bridges"))
    return cars


def build(city):
    _shoe(city)
    _shaft(city)
    _drain(city)
    streets = {((a+c)/2,(b+d)/2) for (a,b),(c,d) in rail.network()[2]}
    streets.difference_update(index for a,b,_ in rail.BRIDGES.values()
                              for index,_ in rail._bays((a,b)))
    streets.difference_update(index for path in rail.TUNNELS.values()
                              for index,_ in rail._bays(path))
    stops = {s.index:s for s in rail._stops()}
    cars = _parked(stops)
    for code,path in rail.LINES.items():
        for index,horizontal in rail._bays(path):
            if index not in streets:
                continue
            h = rail.rail_height(code,index)
            station = stops.get(index)
            frame = _Bent()
            rail._pier(frame,index,h,horizontal,False,station,False)
            x0,y0 = rail.metres(index)
            for x,y in frame.columns:
                side = 1 if (y-y0 if horizontal else x-x0)>0 else -1
                yaw = (0 if horizontal else -90)+(180 if side<0 else 0)
                base = frame.pads.get((x,y),0)
                parked = any(a-.85<x<b+.85 and c-.85<y<d+.85 for a,b,c,d in cars)
                def put(name,z,reach,length=1):
                    city.place("Viaduct"+name,(x,y,z),yaw,(1,1,length),reach)
                if not parked:
                    put("Shoe",base,29)
                    if base and (station or int(sum(index))%2):
                        put("Marker",base,42)
                foot = 1.83 if parked else base+.136
                run = h-1.742-foot
                put("Angles",foot,58,run)
                put("Knee",h,51)
                # Leave room for the brace at the head of the pier. At the
                # lowest tier the only batten sits below the gusset.
                count = max(1,round((run-1.75)/2.14))
                end = max(foot+.41,h-3.926)
                for i in range(count):
                    put("Batten",foot+.41+(end-foot-.41)*(i+.5)/count,38)
                if station and side==station.side and not parked:
                    put("Hopper",h,57)
                    put("Leader",base+.694,57,h-2.408-base-.694)
                    put("Boot",base,57)
