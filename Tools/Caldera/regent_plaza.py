"""Cross-vaulted plinth for the Astral Regent. Local E/N/up, centimetres.

The four 16 m piers straddle the original N/S footpath and the west road.
The statue rests at +1600, independently of the patrol and ground meshes.
"""
from math import cos, sin, tau, pi
from sanctum import solid, arc

GROUP="CalderaRing"
X,Y=1380,1110
E,N=329,291
CROWNS=((-12600,15000),(9100,17800),(-14500,-12500))


def vault(s, side, across):
    half, offset=(X,Y) if across else (Y,X)

    def voussoir(t,u,inner,outer,depth,shift,stone):
        def profile(k):
            def point(a,r):
                x=(half-130+r)*cos(a)
                y=side*(offset+k+shift)
                z=498+(671+r*.78)*sin(a)
                return (x,y,z) if across else (y,x,z)
            return [point(t,inner),point(u,inner),point(u,outer),point(t,outer)]
        solid(s,GROUP,stone,profile(-depth/2),profile(depth/2))

    for j in range(24):
        t=pi*j/24
        u=pi*(j+1)/24
        voussoir(t,u,0,208,221,0,"basalt")
        voussoir(t+.002,u-.002,12,175,25,117,"ceramic" if j%3 else "sandstone")
        voussoir(t,u,5,21,24,136,"brass")
        voussoir(t+.012,u-.012,-9,0,76,0,"fault_cyan" if j%3==1 else "dark")
        voussoir(t,u,173,192,22,131,"patina")
        # A tapered spandrel sits between the stone arch and the deck.
        def wall(k):
            points=[]
            for a,r in ((t,False),(u,False),(u,True),(t,True)):
                x=(half-130+155)*cos(a)
                y=side*(offset+k)
                z=1416 if r else 480+(671+155*.78)*sin(a)
                points.append((x,y,z) if across else (y,x,z))
            return points
        solid(s,GROUP,"concrete_dark",wall(-85),wall(85))
    for j in range(1,8):
        a=j*pi/8
        voussoir(a-.025,a+.025,60,208 if j!=4 else 280,50,154,"brass")


def compass(s):
    # Flush, embedded arcs on the actual terrain. The edges roll with the dunes
    # instead of using a flat floor across four different elevations.
    from math import atan2
    terrain=s.survey.ground
    def point(r,a,lift):
        x,y=r*cos(a),r*sin(a)
        return x,y,terrain(E+x,N+y)+lift
    for m,r,b,step in (("dark",142,425,1.4),("brass",425,444,2.4),("patina",444,542,1.5),
                       ("ceramic",542,570,1.6),("brass",684,699,1.5),
                       ("basalt",1920,1980,1.4),("ceramic",1980,2080,1.6),
                       ("brass",2080,2100,1.8),("basalt",2100,2170,1.45)):
        count=192 if r>1000 else 96
        for i in range(count):
            a=tau*(i+.022)/count
            t=tau*(i+.978)/count
            for j in range(3 if b-r>120 else 1):
                u,v=(r+(b-r)*k/3 for k in (j,j+1)) if b-r>120 else (r,b)
                p=[point(u,a,step),point(v,a,step),point(v,t,step),point(u,t,step)]
                s.prism(GROUP,m,p,[(0,1,2),(0,2,3)])
    for i,(x,y) in enumerate(CROWNS):
        a=atan2(y-N,x-E)
        for j in range(5):
            r=239+j*106
            mat=("fault_amber","fault_cyan","sunset")[i] if j%2==0 else "brass"
            s.prism(GROUP,mat,[point(r,a-.11,4),point(r+88,a,4),point(r,a+.11,4),
                              point(r+38,a,4)],[(0,1,3),(1,2,3)])


def build(s):
    for x in (-X,X):
        for y in (-Y,Y):
            # Layered buttresses and exposed collars. The clear height along
            # each axis exceeds the height of the tallest rover.
            for lo,hi,w,b,m in ((-230,33,388,14,"basalt"),(33,74,360,7,"sandstone"),
                               (74,96,330,4,"brass"),(96,446,301,17,"concrete_dark"),
                               (446,492,340,7,"patina"),(492,512,352,4,"brass"),
                               (512,1280,260,14,"basalt"),(1280,1380,336,9,"steel")):
                s.box(GROUP,m,(x,y,(lo+hi)/2),(w,w,hi-lo),b)
            for dx in (-108,108):
                for dy in (-108,108):
                    s.cyl(GROUP,"ceramic",(x+dx,y+dy,95),(x+dx,y+dy,447),60,10)
                    s.cyl(GROUP,"patina",(x+dx,y+dy,514),(x+dx,y+dy,1295),47,10)
            for side in (-1,1):
                for at,dims in (((x+153*side,y,278),(12,61,305)),((x,y+153*side,278),(61,12,305))):
                    s.box(GROUP,"brass",at,dims,3)
                for at,dims in (((x+161*side,y,290),(6,12,187)),((x,y+161*side,290),(12,6,187))):
                    s.box(GROUP,"fault_amber",at,dims,1)
    for side in (-1,1):
        vault(s,side,True)
        vault(s,side,False)
    for z,w,d,h,m in ((1377,3090,2550,84,"basalt"),(1428,3164,2624,26,"brass"),
                      (1462,3110,2570,51,"patina"),(1504,3020,2530,44,"basalt")):
        s.box(GROUP,m,(0,0,z),(w,d,h),7)
    for radius,z,h,m in ((1300,1550,58,"concrete_dark"),(1248,1588,24,"brass")):
        s.cyl(GROUP,m,(0,0,z-h/2),(0,0,z+h/2),radius,64)
    for r,w,m in ((140,29,"fault_amber"),(192,35,"brass"),(430,30,"patina"),(476,16,"fault_cyan"),
                  (685,40,"brass"),(930,40,"eclipse")):
        arc(s,GROUP,m,(0,0,1325),r,r+w,38,count=64,floor=True)
    compass(s)
    assert all(abs(((a-E)**2+(b-N)**2)**.5-19583.13)<1 for a,b in CROWNS)
