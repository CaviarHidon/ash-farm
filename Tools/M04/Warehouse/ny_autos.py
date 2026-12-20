"""Burned medallion sedans for the street and evacuation meshes.

The proportions of a New York Crown Victoria are shortened to fit the old
4.5 m footprint. Local +X is the nose, including on rotated residential lots.
All geometry goes through District so access and collision surveys still work.
"""
from math import cos, radians, sin, tau


def wreck(d, x, y, horizontal, paint, twist, medallion):
    def point(u,v,z):
        return (x+u,y+v,z) if horizontal else (x-v,y+u,z)

    def panel(material,*corners):
        d.surface(material,[point(*q) for q in corners],[tuple(range(len(corners)))])

    def band(material,lo,hi):
        """Join two counter-clockwise rings without redundant end caps."""
        n = len(lo)
        d.surface(material,[point(*q) for q in lo+hi],
                  [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])

    def side_panel(material,side,profile,v=.894):
        # A counter-clockwise profile in the XZ plane faces the right curb.
        if side>0:
            profile = profile[::-1]
        panel(material,*[(u,side*v,z) for u,z in profile])

    def fascia(material,end,u,profile):
        if end<0:
            profile = profile[::-1]
        panel(material,*[(u,v,z) for v,z in profile])

    def rim(u,z,span):
        return [(u,-span,z),(u,span,z)]

    def deck(material,a,b):
        panel(material,a[0],b[0],b[1],a[1])

    def box(mat,u,v,z,l,w,h):
        d.block(mat,point(u,v,z),(l,w,h) if horizontal else (w,l,h))

    def beam(mat,a,b,width,depth=None):
        d.beam(mat,point(*a),point(*b),width,depth)

    def hull(mat,lo,hi):
        band(mat,lo,hi)
        panel(mat,*hi)
        panel(mat,*lo[::-1])

    def ring(u,v,z,l,w,cut):
        # Clipped corners catch narrow highlights on the front and rear
        # quarter panels, on the seats and along the edge of the roof.
        return [(u+a,v+b,z) for a,b in
                ((cut-l,-w),(l-cut,-w),(l,cut-w),(l,w-cut),
                 (l-cut,w),(cut-l,w),(-l,w-cut),(-l,cut-w))]

    # Use the original impact angle, never another random draw. Some cars
    # lost an entire headlamp and part of the hood. Others have a crushed
    # passenger compartment or a collapsed rear deck.
    crush = abs(twist)/7
    hit = 1 if twist>0 else -1
    split = twist>2.4 or paint=="rust"
    crumpled = twist<-3.4
    taxi = medallion or paint in ("old_paint","yellow")
    compact = not medallion and twist>0
    skew = .62*sin(radians(twist))
    # NY_Streets remaps old_paint to a road-marking material. The exposed
    # yellow shell has oxidised to a dull ochre, with a few surviving folds
    # of the original enamel in the shade of the trim.
    yellow = paint in ("yellow","old_paint")
    detailed = d.group=="NY_Bridges" or (medallion and yellow)
    enamel = "yellow" if yellow else paint
    if yellow:
        paint = "ochre"
    sprung = twist>3.75 or twist< -3.4

    # Recess the oily floor pan between the sills. The bottom edge of the
    # dark chassis remains below the wings when viewed from a low angle.
    hull("rubber",ring(-.02,0,.145,1.852,.672,.194),ring(0,0,.382,2.112,.811,.149))
    for u in (-1.376,1.376):
        box("dark",u,0,.288,.199,1.56,.128)
    box("rust",-.076,-.47,.148,3.828,.109,.089)

    rear = rim(-2.157,.817,.685)
    trunk = rim(-1.473,.934,.796)
    cowl = rim(1.093,.922,.793)
    nose = rim(2.148,.786,.677)
    deck("ink",trunk,rim(-1.178,.554,.778))
    deck("rubber",rim(-1.178,.554,.778),rim(.819,.46,.776))
    deck("ink",rim(.819,.46,.776),cowl)
    deck("dark",cowl,nose)
    deck("soot",rim(-2.158,.816,.591),rim(-1.475,.92,.629))
    for u in (1.11,1.174):
        panel("ink",(u,-.46,.942),(u+.026,-.46,.94),(u+.026,.46,.94),(u,.46,.942))
    # The rubber gasket remains on the scuttle. One wiper has torn away
    # from the spindle on the hit side of a wreck with a split bonnet.
    def blade(mat,a,b,w,h):
        # Folded strip with a raised edge visible from below the bonnet.
        l,m,r=((a[0]+dx,a[1],a[2]+dz) for dx,dz in ((-w,0),(w,0),(w,-h)))
        u,v,t=((b[0]+dx,b[1],b[2]+dz) for dx,dz in ((-w,0),(w,0),(w,-h)))
        panel(mat,l,m,v,u)
        panel(mat,r,t,v,m)
    blade("rubber",(1.066,-.766,.932),(1.066,.766,.932),.016,.033)
    for s in (-1,1):
        if split and s==hit:
            continue
        v = s*.321
        blade("steel",(1.026,v-.036,.978),(1.062,v+.197,.943),.009,.016)
        blade("ink",(1.007,v-.218,.983),(1.028,v+.125,.971),.011,.026)

    for s in (-1,1):
        k = int(s>0)
        def sheet(mat,*pts):
            panel(mat,*(pts if s<0 else pts[::-1]))

        # Separate trunk lid and ridged bonnet stampings with creases at
        # the wings. A dislodged corner exposes the crushed radiator below.
        fold = .112*crush if s==hit and crumpled else 0
        lift = (.063+.156*crush)*(1 if s==hit else .16) if sprung else .008
        crown = .073*crush if sprung else 0
        deck_side = [(-2.157,0,.852+crown),(-1.889,0,.919+crown*.26),(-1.473,0,.956)]
        lip = [rear[k],(-1.91,s*.759,.883-fold),trunk[k]]
        gutter = [(-2.157,s*.519,.816),(-1.91,s*.565,.885-fold*.36),(-1.473,s*.589,.935)]
        lid = [(-2.137,s*.505,.827+lift),(-1.91,s*.55,.897+lift*.45),(-1.474,s*.572,.945)]
        for i in range(2):
            sheet(paint if i or not fold else "rust",lip[i],lip[i+1],gutter[i+1],gutter[i])
            sheet("rust" if sprung and s==hit and i==0 else paint,
                  lid[i],lid[i+1],deck_side[i+1],deck_side[i])
            a,b=lid[i:i+2]
            sheet("rust",(*a[:2],a[2]-.028),(*b[:2],b[2]-.028),b,a)
        # Hanging, buckled lower lip above the recessed boot. Retain a
        # visible opening on just the sprung edge, with a bent latch stay.
        a,b=lid[0],deck_side[0]
        mid=(-2.154,s*.223,(a[2]+b[2])*.5)
        for outer,inner,dz in ((a,mid,.046),(mid,b,.067 if sprung else .046)):
            pts=[(*outer[:2],outer[2]-dz),(*inner[:2],inner[2]-.046),inner,outer]
            panel("rust" if s==hit else "steel",*(pts if s>0 else pts[::-1]))
        if sprung and s==hit:
            beam("steel",(-2.089,s*.451,.794),(-2.124,s*.436,a[2]-.047),.023,.034)
            beam("rust",(-2.127,s*.349,a[2]-.073),(-2.151,s*.383,.792),.032,.02)
        lift = .245*crush+.075 if split and s==hit else .012
        edge = [(1.093,s*.693,.93),(1.634,s*.654,.894+lift*.31),(2.097,s*.556,.81+lift)]
        ridge = [(1.093,0,.939),(1.65,0,.925+.052*crush),(2.145,0,.844)]
        crease = [(1.091,s*.522,.934),(1.63,s*.449,.931+lift*.47),
                  (2.121,s*.347,.846+lift*.72)]
        for i in range(2):
            for outer,inner in ((edge,crease),(crease,ridge)):
                material = "rust" if s==hit and (i or split) else paint
                sheet(material,outer[i],outer[i+1],inner[i+1],inner[i])
            a,b = edge[i:i+2]
            sheet("dark",(a[0],a[1],a[2]-.043),(b[0],b[1],b[2]-.043),b,a)
        # Inset grime-black inner door trim plus rolled metal belt moulding.
        side_panel("ink",-s,[(-1.48,.312),(1.1,.312),(1.1,.921),(-1.48,.934)],.777)
        side_panel("rubber",s,[(-2.15,.31),(2.14,.31),(2.14,.777),(-2.15,.803)],.691)
        edge = [rear[k],trunk[k],cowl[k],nose[k]]
        sill = [(-1.937,s*.894,.805),(-1.473,s*.894,.861),
                (1.093,s*.894,.861),(1.921,s*.894,.789)]
        for i in range(3):
            sheet(enamel if i==1 else paint,sill[i],sill[i+1],edge[i+1],edge[i])
        beam("steel",(-1.431,s*.836,.914),(1.061,s*.836,.903),.034,.024)
        for l,r in ((-.983,-.181),(-.161,.983)):
            wall = [(l,s*.858,.24),(l,s*.894,.419),(l,s*.902,.71),(l,s*.894,.861)]
            for i,(a,b) in enumerate(zip(wall,wall[1:])):
                sheet("rust" if i==0 and s==hit else paint,a,(r,*a[1:]),(r,*b[1:]),b)
            side_panel("dark",s,[(l+.05,.74),(l+.24,.74),(l+.226,.793),(l+.063,.793)],.905)
            side_panel("steel",s,[(l+.07,.768),(l+.211,.768),(l+.211,.792),(l+.07,.792)],.916)
        box("rubber",0,s*.864,.269,1.978,.069,.078)
        side_panel("ink",s,[(-.183,.247),(-.159,.247),(-.159,.867),(-.183,.867)],.897)
        side_panel("dark",s,[(-.999,.441),(.997,.441),(.997,.481),(-.999,.481)],.91)
        sheet("steel",(-.999,s*.91,.481),(.997,s*.91,.481),
              (.997,s*.899,.49),(-.999,s*.899,.49))
        # Folded seams and irregular paint loss. Use actual panel depths
        # so the blisters remain on the convex sill even in a grazing view.
        for u in (-.978,.977):
            side_panel("soot",s,[(u-.009,.423),(u+.008,.423),(u+.008,.852),(u-.009,.852)],.905)
        side_panel("rust",s,[(-.202,.466),(-.143,.467),(-.168,.623),
                             (-.176,.785),(-.189,.524)],.908)
        for u in (-.876,.416+skew):
            a=u+.12+.14*crush
            b=u+.38
            sheet("rust" if paint!="rust" else "soot",
                  (u,s*.869,.271),(b,s*.869,.271),(a,s*.893,.364),
                  (a-.043,s*.878,.298),(u+.052,s*.887,.341))
        if taxi:
            # Remains of the black checker strip and medallion on the door.
            for j in range(11):
                u = -.937+j*.066
                z = .508+.05*(j%2)
                side_panel("ink",s,[(u,z),(u+.064,z),(u+.064,z+.048),(u,z+.048)],.907)
            badge = [(.314+.15*cos(i*tau/12),.652+.15*sin(i*tau/12)) for i in range(12)]
            side_panel("ink",s,badge,.909)
            for half,z0,z1 in ((.091,.702,.739),(.025,.561,.704)):
                side_panel("old_paint",s,[(.314-half,z0),(.314+half,z0),
                                          (.314+half,z1),(.314-half,z1)],.915)
        else:
            beam("steel",(-.944,s*.902,.491),(.949,s*.902,.491),.022,.018)

        for end in (-1,1):
            # Use a finer round section on the medallion taxis and the
            # evacuation queue. Flatten the tyre on the impact corner.
            cx = end*1.376
            n = 16 if detailed else 14
            deflated = s==hit and end==(-1 if crumpled else 1)
            cz = .314-(.023+.027*crush if deflated else 0.)
            offset = .5 if n%4 else 0
            angles = [(i+offset)*tau/n for i in range(n)]
            def wheel(v,r):
                return [(cx+r*cos(t),s*v,max(0.,cz+r*sin(t))) for t in angles]
            steps = ((.687,.314),(.847,.314),(.885,.287),(.911 if detailed else .9,.184))
            for (v,r),(w,t) in zip(steps,steps[1:]):
                a,b = wheel(v,r),wheel(w,t)
                band("fissure" if r==.314 and t==.314 else "rubber",a if s<0 else b,b if s<0 else a)
            # Small angled cuts at the shoulder. Omit the hidden upper
            # half and the patch crushed against the asphalt.
            for t in angles:
                angle=t+tau*.5/n
                if not -.737<sin(angle)<.32:
                    continue
                def cut(t,v,r):
                    return cx+r*cos(t),s*v,cz+r*sin(t)
                pts=[cut(angle+off,v,r) for off,v,r in
                     ((-.119,.759,.317),(-.063,.759,.317),(.114,.873,.302),(.048,.873,.302))]
                panel("grease",*(pts if s<0 else pts[::-1]))
            def circle(r,count,angle=0):
                return [(cx+r*cos(i*tau/count+angle),cz+r*sin(i*tau/count+angle))
                        for i in range(count)]
            hubmat="rust" if deflated else "steel"
            if detailed:
                # A turned outer lip and a recessed centre. Two outer
                # segments meet a single inner segment to save hidden faces.
                hub = circle(.14,n//2)
                side_panel(hubmat,s,hub,.9)
                ring_v = wheel(.911,.184)+[(x,s*.9,z) for x,z in hub]
                faces=[]
                for j in range(n//2):
                    a,b=2*j,n+j
                    c=n+(j+1)%(n//2)
                    faces.extend(((a,b,a+1),(a+1,b,c),(a+1,c,(a+2)%n)))
                d.surface("zinc" if not deflated else "rust",[point(*q) for q in ring_v],
                          faces if s>0 else [f[::-1] for f in faces])
            else:
                side_panel(hubmat,s,circle(.185,n,angles[0]),.9)
            # Vents and central hub are separate from the rim flange.
            for j in range(5):
                t=tau*j/5+skew
                vent=[(cx+r*cos(t+k),cz+r*sin(t+k))
                      for r,k in ((.087,-.17),(.134,-.243),(.134,.243),(.087,.17))]
                side_panel("fissure",s,vent,.904)
            side_panel("dark",s,circle(.071,8),.908)
            side_panel("rust" if s==hit else "zinc",s,circle(.042,6),.913)
            # Chamfer each cutout and turn the sheet metal into the wheel well.
            arch = [(.983,.247),(1.018,.466),(1.186,.653),(1.425,.691),
                    (1.657,.583),(1.766,.366),(1.775,.264)]
            shoulder = 1.093 if end>0 else 1.473
            corner,top = (1.921,.789) if end>0 else (1.937,.805)
            wing = arch+[(corner,.324),(corner,top),(shoulder,.861),(.983,.861)]
            faces = [(10,0,1),(10,1,2),(10,2,3),(10,3,9),(9,3,8),
                     (8,3,4),(8,4,5),(8,5,6),(8,6,7)]
            d.surface("rust" if s==hit and end>0 else paint,
                      [point(end*u,s*(.911 if i<7 else .894),z) for i,(u,z) in enumerate(wing)],
                      faces if s*end<0 else [f[::-1] for f in faces])
            for i in range(len(arch)-1):
                a,b=arch[i:i+2]
                pts=[(end*u,s*v,z) for v,(u,z) in ((.911,a),(.911,b),(.71,b),(.71,a))]
                panel("rubber",*(pts if end*s>0 else pts[::-1]))
            tip = (nose if end>0 else rear)[k]
            curve = [(end*corner,s*.894,top),(end*2.082,s*.827,top-.006),tip]
            for a,b in zip(curve,curve[1:]):
                q = [(*a[:2],.324),(*b[:2],.324),b,a]
                panel(paint,*(q if s*end<0 else q[::-1]))
            panel(paint,*(curve if s*end<0 else curve[::-1]))

    # The chrome grille has an actual raised surround, inset vertical fins
    # and two bent bumper irons. Missing lamps expose dark bowls.
    fascia(paint,1,2.148,[(-.677,.324),(.677,.324),(.677,.786),(-.677,.786)])
    fascia("rust",-1,-2.157,[(-.685,.324),(.685,.324),(.685,.817),(-.685,.817)])
    border = [(-.284,.526),(.284,.526),(.365,.594),(.408,.761),
              (.346,.808),(-.346,.808),(-.408,.761),(-.365,.594)]
    inner = [(v*.885,.66+(z-.66)*.817) for v,z in border]
    fascia("ink",1,2.164,border)
    band("steel",[(2.193,v,z) for v,z in border],[(2.184,v,z) for v,z in inner])
    for i in range(-4,5):
        if split and i==hit*3:
            continue
        v=i*.063
        fascia("steel",1,2.172,[(v-.009,.567),(v+.009,.567),(v*1.13+.009,.775),(v*1.13-.009,.775)])
    for s in (-1,1):
        lamp = [(s*.389,.577),(s*.647,.565),(s*.673,.746),(s*.433,.763)]
        fascia("dark",1,2.163,lamp if s>0 else lamp[::-1])
        for k in range(2):
            v = s*(.463+.125*k)
            disk = [(v+.059*cos(i*tau/8),.664+.066*sin(i*tau/8)) for i in range(8)]
            broken = s==hit and k==0
            fascia("rust" if broken else "steel",1,2.173,disk)
            if detailed:
                band("soot" if broken else "zinc",[(2.166,a,b) for a,b in disk],
                     [(2.192,v+.847*(a-v),.664+.85*(b-.664)) for a,b in disk])
            if not broken:
                fascia("bone",1,2.177,[(v-.034,.657),(v+.027,.635),(v+.045,.666),(v-.026,.704)])
        fascia("orange",1,2.186,[(s*.627,.563),(s*.671,.563),(s*.677,.733),
                                     (s*.646,.739)][::s])
        # Recessed paired tail reflectors. The blackened outer cell on
        # the crushed corner has lost its trim and red reflector.
        tail = [(s*.316,.564),(s*.666,.552),(s*.679,.78),(s*.371,.791)]
        fascia("ink",-1,-2.166,tail[::s])
        for j in range(2):
            a=.365+.151*j
            mat="soot" if s==hit and j and sprung else "oxblood"
            fascia(mat,-1,-2.171,[(s*a,.585),(s*(a+.135),.577),
                                   (s*(a+.132),.762),(s*(a+.021),.753)][::s])
            if mat!="soot":
                fascia("ceramic" if not j else "orange",-1,-2.178,
                       [(s*(a+.018),.614),(s*(a+.126),.607),
                        (s*(a+.126),.645),(s*(a+.021),.649)][::s])
        # Scorched underside of the lamp aperture, run into the bumper wrap.
        for u,depth,z0,z1 in ((-2.177,-1.991,.428,.513),(2.158,1.98,.531,.583)):
            pts = [(u,s*.664,z0),(depth,s*.889,z0),(depth,s*.878,z1),(u,s*.664,z1)]
            panel("dark",*(pts if s*u>0 else pts[::-1]))
        beam("steel",(2.207,s*.589,.443),(2.016,s*.853,.463-.096*(split and s==hit)),.146,.144)
    box("dark",2.196,0,.413,.152,1.367,.201)
    box("steel",2.264,0,.462,.067,1.328,.063)
    box("dark",-2.127,0,.448,.133,1.542,.157)
    fascia("ochre",1,2.304,[(-.143,.361),(.165,.407),(.146,.542),(-.162,.496)])
    fascia("ink",-1,-2.163,[(-.262,.527),(.262,.527),(.284,.756),(-.284,.756)])
    fascia("ochre",-1,-2.171,[(-.165,.534),(.158,.534),(.158,.69),(-.165,.69)])
    fascia("steel",-1,-2.182,[(-.195,.715),(.195,.715),(.212,.743),(-.212,.743)])
    for i in (-3,-2,-1,1,2,3):
        u=.039*i
        fascia("ink",-1,-2.18,[(u-.012,.594),(u+.009,.586),(u+.016,.649),(u-.007,.649)])
    if sprung:
        beam("rust",(-2.149,-.656,.473),(-2.139,-.827,.281),.078,.048)

    # A dropped rear bench, dash, raked seat backs and surviving headrests.
    box("dark",-1.1,0,.798,.293,1.438,.374)
    box("rubber",.78,0,.828,.412,1.419,.19)
    box("ink",.707,.367,.928,.266,.433,.086)
    for s in (-1,1):
        b = s*.366
        box("dark",.073,b,.624,.463,.521,.155)
        h = 1.09-(.133*crush if s==hit else 0)
        hull("rubber",ring(-.105,b,.621,.096,.246,.044),
             ring(-.26,b,h,.084,.214,.049))
        if s!=hit or not split:
            box("steel",-.26,b,h+.043,.049,.131,.094)
            box("dark",-.277,b,h+.137,.141,.264,.128)
    # Steering column and the exposed rim, never a filled black disc.
    beam("steel",(.61,.363,.824),(.447,.363,.953),.04)
    def wheel_ring(radius):
        return [(.447-.39*radius*sin(i*tau/10),.363+radius*cos(i*tau/10),
                 .953+.92*radius*sin(i*tau/10)) for i in range(10)]
    band("rubber",wheel_ring(.177),wheel_ring(.148))
    beam("dark",(.447,.205,.953),(.447,.521,.953),.039)

    # Deep header, rolled roof edges and an asymmetric dent over one door.
    # All pillar flanges connect to the roof in its displaced local frame.
    def roof(u,v,z):
        return (u-v*skew,v+(u+.231)*skew,z)
    back = -.876 if compact else -1.104
    front = .468 if compact else .582
    shift,span=(back+front)/2,(front-back)/2
    lower = [roof(*q) for q in ring(shift,0,1.331,span,.711,.093)]
    mid = [roof(u,v,z-(.047*crush if v*hit>0 else 0))
           for u,v,z in ring(shift,0,1.426,span-.029,.698,.105)]
    upper = [roof(*q) for q in ring(shift,0,1.485,span-.158,.534,.144)]
    band("rust",lower,mid)
    band("rust" if split else paint,mid,upper)
    panel("rust",*upper)
    panel("ink",*lower[::-1])
    for s in (-1,1):
        beam("steel",roof(back+.11,s*.705,1.365),roof(front-.108,s*.705,1.365),.026)
        for base,cap,w,z in ((-1.337,back+.183,.381,.866),(-.165,-.206,.107,.854),
                             (1.023,front-.123,.15,.864)):
            foot = [(base+a,s*.835+b,z) for a,b in
                    ((-w/2,-.05),(w/2,-.05),(w/2,.05),(-w/2,.05))]
            top = [roof(cap+a,s*.645+b,1.373) for a,b in
                   ((-w*.296,-.058),(w*.296,-.058),(w*.296,.058),(-w*.296,.058))]
            band("rust" if base<0 else paint,foot,top)
            if base>0:
                beam("dark",(1.083,s*.778,.922),roof(front-.086,s*.595,1.355),.032)
        if not split or s!=hit:
            box("dark",.877,s*.858,.983,.164,.096,.103)
    if medallion:
        lo = [roof(u,v,1.475) for u,v in ((-.35,-.323),(.104,-.323),(.104,.323),(-.35,.323))]
        hi = [roof(u,v,1.758) for u,v in ((-.275,-.283),(-.006,-.283),(-.006,.283),(-.275,.283))]
        band("dark",lo,hi)
        panel("rust",*hi)
        # The two sloping plates read from opposite ends. Stroke geometry
        # avoids running the Blender text baker for every abandoned cab.
        for direction in (-1,1):
            def stamp(mat,l,r,b,t,depth,lean=0):
                pts=[]
                for u,z in ((l,b),(r,b),(r+lean,t),(l+lean,t)):
                    f=(z-1.475)/.283
                    a=.104-.11*f if direction>0 else -.35+.075*f
                    pts.append(roof(a+direction*depth,direction*u,z))
                panel(mat,*pts)
            stamp("ochre",-.256,.256,1.526,1.711,.005)
            stamp("steel",-.274,.274,1.725,1.746,.006)
            # TAXI, in block letters. A damaged unit has a scorched X.
            for l,r,b,t,lean in ((-.206,-.117,.091,.113,0),(-.173,-.15,0,.105,0),
                                 (-.102,-.078,0,.113,.037),(-.021,.002,0,.113,-.036),
                                 (-.077,-.029,.037,.057,0),(.016,.043,0,.113,.068),
                                 (.086,.112,0,.113,-.068),(.152,.178,0,.113,0)):
                stamp("ink",l,r,b+1.563,t+1.563,.011,lean)
            for s in (-1,1):
                stamp("rust" if s==hit and split else "orange",
                      .229*s-.012,.229*s+.012,1.563,1.674,.01)
