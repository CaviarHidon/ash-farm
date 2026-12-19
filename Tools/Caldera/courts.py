"""Twin courts. Both towers have a walk-through north-south axis; ramps meet the existing grade."""
from math import cos, sin, tau, degrees
from station_geometry import Station

# Local cm: east, north, terrace top, radius, south end distance/height, north end distance/height.
SITES = [(9100,17800,1170,1400,3250,90,2820,820),(-14500,-12500,1960,1170,2970,1130,4020,76)]


def axis_height(index, north):
    _,n,z,r,south,sz,back,bz = SITES[index]
    end,low = (back,bz) if north>n else (south,sz)
    delta=abs(north-n)
    if delta>end:
        return -20000
    return z+(low-z)*max(0.,(delta-r)/(end-r))


def build():
    s=Station()
    for index,(x,y,z,r,south,sz,back,bz) in enumerate(SITES):
        name="CourtForge" if index else "CourtLens"
        alloy,light=("rust","amber_arc") if index else ("painted","aether")
        def ring(rad,width,h,depth,mat,n=80):
            for j in range(n):
                p=[]
                for k in (j,j+1):
                    a=tau*k/n
                    for rr in (rad,rad+width):
                        p.append((x+rr*cos(a),y+rr*sin(a),z+h))
                s.prism(name,mat,p+[(e,b,t-depth) for e,b,t in p],
                        [(0,1,3,2),(6,7,5,4),(0,4,5,1),(1,5,7,3),(3,7,6,2),(2,6,4,0)])
        s.cyl(name,"basalt",(x,y,-300),(x,y,z-5),r,80)
        s.cyl(name,"shop_floor" if not index else "steel",(x,y,z-6),(x,y,z-1.5),r-5,80)
        for rad,w,h,d,m in ((r-10,25,-71,36,"brass"),(r-9,20,-180,26,alloy),
                            (r-164,161,0,20,"eclipse"),(r-176,9,.5,6,"brass"),
                            (r-135,7,1,6,light),(260,16,0,7,"brass"),(231,6,0,6,light)):
            ring(rad,w,h,d,m)
        for i in range(48):
            a=tau*i/48
            long=i%4==0
            length=96 if long else 48
            s.box(name,"brass" if long else alloy,(x+(r-73)*cos(a),y+(r-73)*sin(a),z+.5),
                  (length,19 if long else 10,1.6),0,(0,0,degrees(a)))
            if long:
                p=(x+(r-79)*cos(a),y+(r-79)*sin(a))
                s.cyl(name,"dark",(*p,-350),(*p,z-45),84,8)
        s.cyl(name,alloy,(x,y,z-8),(x,y,z),224,32)
        if index:
            # Heat rings alternate with wider refractory bands.
            for i in range(3):
                ring(369+i*236,95,-.7,5,"concrete_dark")
                ring(370+i*236,6,.1,6,"brass")
            for i in range(8):
                a=tau*(i+.5)/8
                s.beam(name,"rust",(x+295*cos(a),y+295*sin(a),z-.3),
                       (x+980*cos(a),y+980*sin(a),z-.3),12,2)
        else:
            # Meridian lines and three precomputed observation cells.
            for i in range(12):
                a=tau*i/12
                s.beam(name,"brass",(x+285*cos(a),y+285*sin(a),z-.2),
                       (x+1190*cos(a),y+1190*sin(a),z-.2),6,1.6)
            for u,v in ((-665,-384),(665,-384),(0,768)):
                s.cyl(name,"dark",(x+u,y+v,z-8),(x+u,y+v,z+.4),223,20)
                s.cyl(name,"patina",(x+u,y+v,z-7),(x+u,y+v,z+1.2),201,20)
        # Through ramps. Their centreline is free of steps and props, including the console.
        for sign,end,low in ((-1,south,sz),(1,back,bz)):
            a,b=y+sign*r,y+sign*end
            def lane(u,v,top,depth,m):
                p=[(x+side,yy,h+top) for yy,h in ((a,z),(b,low)) for side in (u,v)]
                if sign<0:
                    p=p[2:]+p[:2]
                s.prism(name,m,p+[(e,f,t-depth) for e,f,t in p],
                        [(0,1,3,2),(6,7,5,4),(0,4,5,1),(1,5,7,3),(3,7,6,2),(2,6,4,0)])
            s.box(name,"basalt",(x,a-sign*34,z-27),(398,70,54),1)
            lane(-200,200,0,70,"concrete_dark")
            lane(-123,123,1,8,"tread")
            for side in (-1,1):
                c=side*176
                lane(c-20,c+20,14,20,alloy)
                lane(c-4,c+4,15,5,light)
            count=max(4,round((end-r)/296))
            for i in range(1,count):
                t=i/count
                yy=a+(b-a)*t
                h=z+t*(low-z)
                for side in (-1,1):
                    xx=x+side*191
                    s.box(name,"basalt",(xx,yy,(h-330)/2),(50,64,h+330),4)
                    s.box(name,"dark",(xx,yy,h+42),(28,42,104),4)
                    s.box(name,light,(xx,yy,h+87),(29,44,12),2)
    return s
