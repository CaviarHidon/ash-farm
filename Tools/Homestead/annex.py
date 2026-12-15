"""Greyline / bay 03. Authored locally in centimetres, front along -Y.

Portable pallet rack, manual truck and roll line are workshop props. Only
Dispatch and Display belong to the inventory transaction in the game.
"""
from math import cos, sin, tau

SHELL = "AnnexShell"
GLASS = "AnnexGlass"
FIT = "AnnexFit"
RACK = "AnnexRack"
FRONT = "AnnexFront"

LIGHTS = [
    (-120, -705, 308, 750, 3700, 355),
    (244, -302, 209, 430, 4150, 245),
    (-178, -132, 279, 1340, 5400, 440),
    (20, 275, 310, 1750, 4350, 480),
]


def _shed(s):
    """A sawtooth clerestory, with a lower utility side over the operator."""
    g = SHELL
    s.box(g, "concrete_dark", (0,-132,-31), (800,1464,48), 2)
    s.collider(g, (0,-132,-27.5), (800,1464,55))
    s.box(g, "shop_floor", (0,0,-3.5), (800,1200,7))
    s.box(g, "concrete", (0,-732,-3.5), (800,264,7), .75)
    for x in (-300, 60, 157, 333):
        s.box(g, "concrete_dark", (x,-732,0), (1.2,262,.24))
    # Rear cladding and both sides. The lower windows illuminate the conveyor.
    for z, height, skin in ((48,96,"concrete"), (235,278,"painted")):
        s.box(g, skin, (0,590,z), (800,16,height), .8)
    s.collider(g, (0,591,187), (800,18,374))
    for x in range(-372,390,39):
        s.box(g, "steel", (x,598,235), (3,4,277))
    for x, eave in ((-391,456),(391,384)):
        s.box(g, "concrete", (x,-9,48), (18,1182,96), 1)
        s.box(g, "zinc", (x,-9,97), (18,1182,4), .6)
        s.box(g, "painted", (x,-9,132), (17,1182,66))
        s.box(g, "painted", (x,-9,(eave+280)/2), (17,1182,eave-280))
        s.collider(g, (x,-9,eave/2), (18,1182,eave))
        for y0, y1 in ((-600,-476),(-128,20),(368,582)):
            thickness = 12 if x < 0 and y0 == -128 else 17
            s.box(g, "painted", (x,(y0+y1)/2,222.5), (thickness,y1-y0,115))
        for y in (-302,194):
            s.box(GLASS, "glass", (x,y,222.5), (3,348,115))
            for z in (165,240,280):
                s.box(g,"zinc",(x,y,z),(18,352,5),.5)
            for dy in (-174,-87,0,87,174):
                s.box(g,"steel",(x,y+dy,222),(16,5,115))
            if x < 0:
                for z in (244,262,280):
                    s.box(g,"dark",(-396,y,z),(8,344,2),.4,rot=(0,-18,0))
        for y in range(-567,581,35):
            s.box(g,"painted",(x+(-7 if x<0 else 7),y,(eave+282)/2),(4,4,eave-282))
    # Match the bay lettering on the old depot, visible along the road.
    s.box(g,"dark",(-398,-54,222),(2,132,102),.4)
    s.text(g,"white","03",(-399.6,-54,232),54,"left")
    s.text(g,"old_paint","GREYLINE",(-399.6,-54,191),12,"left")
    for y in (-590,590):
        for x0,x1,z0,z1 in ((-382,68,459,538),(68,382,447,387)):
            vs = [(x,Y,z) for Y in (y-9,y+9)
                  for x,z in ((x0,372),(x1,372),(x1,z1),(x0,z0))]
            s.prism(g,"painted",vs,[(0,1,2,3),(7,6,5,4)] +
                    [(j,(j+4),(j+1)%4+4,(j+1)%4) for j in range(4)])
        s.box(g,"steel",(0,y,375),(767,20,12))
    # Standing seams and the exposed steel supporting the two sloped roof pans.
    trusses = (-502,-295,-46,203,388,568)
    for x0,x1,z0,z1 in ((-398,84,456,541),(54,398,450,384)):
        s.beam(g,"steel",(x0,0,z0),(x1,0,z1),1200,9)
        for y in range(-540,541,60):
            s.beam(g,"zinc",(x0,y,z0+5),(x1,y,z1+5),2.6,5)
        for y in (-595,595):
            s.beam(g,"zinc",(x0,y,z0-3),(x1,y,z1-3),9,20)
        for y in trusses:
            s.beam(g,"dark",(x0,y,z0-11),(x1,y,z1-11),12,18)
            s.beam(g,"steel",(x0,y,z0-21),(x1,y,z1-21),18,4)
    s.box(GLASS,"glass",(67,0,491),(4,1162,87))
    for y in range(-580,581,116):
        s.box(g,"steel",(67,y,490),(12,7,96))
    for z in (451,489,533):
        s.box(g,"zinc",(67,0,z),(13,1168,5))
    for y in trusses:
        for sign,h in ((-1,445),(1,373)):
            s.box(g,"dark",(374*sign,y,h/2),(16,12,h),1)
            s.box(g,"steel",(366*sign,y,h/2),(4,18,h))
            s.beam(g,"steel",(sign*363,y,h-90),(sign*282,y,h+10),8,12)
        s.beam(g,"dark",(-369,y,340),(369,y,340),11,13)
        s.beam(g,"steel",(67,y,345),(67,y,526),9)
        for i in range(4):
            a = -367+i*108
            s.beam(g,"steel",(a,y,346),(a+108,y,458+19*i),6)
    # Electrical trays and suspended paired fluorescent battens.
    for x in (-250,261):
        s.box(g,"steel",(x,30,330.7),(22,1080,6))
        for dx in (-8,8):
            s.cyl(g,"rust",(x+dx,-508,325),(x+dx,565,325),3,10)
    for x,y,z,bulb in ((-178,-132,300,"frost"),(20,275,329,"warm")):
        for u in (-57,57):
            s.cyl(g,"dark",(x+u,y,z),(x+u,y,342),1.1,7)
            start,end = ((-295,-46) if y<0 else (203,388))
            s.beam(g,"steel",(x+u,start,342),(x+u,end,342),5,5)
        s.box(g,"dark",(x,y,z),(161,25,8),2)
        for d in (-6,6):
            s.cyl(g,bulb,(x-76,y+d,z-5),(x+76,y+d,z-5),2.5)
        for d in (-82,82):
            s.box(g,"steel",(x+d,y,z-3),(6,25,14),1)


def _portals(s):
    g = FRONT
    for a,b,h in ((-382,-302,0),(62,155,0),(335,382,0),(-302,62,333),(155,335,247)):
        pos = ((a+b)/2,-590,(h+374)/2)
        size = (b-a,20,374-h)
        s.box(g,"concrete" if h==0 else "painted",pos,size,1.5)
        s.collider(g,pos,size)
    for x in (-302,62):
        for h in (26,218):
            s.box(g,"steel",(x,-607,h+45),(19,16,97),2)
            s.box(g,"rubber",(x,-616,h+45),(17,9,91),2)
            for z in (h+13,h+77):
                s.cyl(g,"zinc",(x,-621,z),(x,-623,z),2,8)
        s.box(g,"dark",(x,-593,168),(8,29,336),1)
        s.box(g,"yellow",(x,-617,158),(11,10,72),1)
        for z in (138,159,180):
            s.box(g,"ink",(x,-622,z),(12,1,7),.2,rot=(0,-22,0))
        s.box(g,"dark",(x,-651,5),(32,32,10),1.4)
        s.cyl(g,"orange",(x,-651,10),(x,-651,98),8.5,16)
        for z,m in ((23,"steel"),(64,"white"),(80,"white"),(98,"rubber")):
            s.cyl(g,m,(x,-651,z),(x,-651,z+6),9,16)
        s.collider(g,(x,-628,83),(22,64,166))
    # Raised segmented shutter rolled onto a drum behind the fascia.
    s.cyl(g,"steel",(-302,-553,365),(62,-553,365),33,24)
    for x in (-300,60):
        s.box(g,"dark",(x,-554,365),(8,75,77),2)
        s.cyl(g,"zinc",(x-8,-553,365),(x+8,-553,365),10)
    for z in range(319,352,11):
        s.box(g,"zinc",(-120,-589,z),(351,6,10),1)
    s.box(g,"rubber",(-120,-589,311),(351,9,6),1)
    s.collider(g,(-120,-589,321),(355,10,25))
    # Braced canopy with an abbreviated flared edge and folded cheek plates.
    s.beam(g,"painted",(-120,-858,350),(-120,-600,378),496,8)
    for x in range(-360,121,40):
        s.beam(g,"zinc",(x,-858,354),(x,-600,382),3,5)
    for x in (-358,118):
        s.beam(g,"steel",(x,-853,338),(x,-595,366),18,22)
        s.beam(g,"dark",(x,-610,201),(x,-810,343),12,12)
        s.box(g,"rust",(x,-608,279),(31,12,197),1)
        for dx in (-9,9):
            for z in (194,222,351):
                s.cyl(g,"zinc",(x+dx,-613,z),(x+dx,-618,z),2.3,6)
        s.beam(g,"steel",(x,-603,447 if x<0 else 426),(x,-827,350),5,5)
        s.box(g,"steel",(x,-601,438 if x<0 else 414),(24,12,45),2)
    s.box(g,"dark",(-120,-854,346),(496,17,29),1.5)
    for x in (-286,46):
        s.box(g,"orange",(x,-862.8,346),(150,2,10),.6)
    s.text(g,"white","OUTBOUND",(-120,-863.3,346),16)
    s.box(g,"steel",(-120,-705,358),(205,32,13),2)
    s.box(g,"warm",(-120,-705,351),(192,26,4),1)
    # The painted bay number is legible above the projecting canopy.
    for x in (-294,64):
        s.box(g,"steel",(x,-599,420),(21,16,56),1)
    s.box(g,"dark",(-116,-607,420),(422,13,72),4)
    s.box(g,"orange",(-286,-615,420),(68,4,63),2)
    s.text(g,"ink","03",(-286,-617.5,420),35)
    s.text(g,"white","DISPATCH",(-81,-614,420),39)
    for x in (-233,74):
        s.box(g,"warm",(x,-615,420),(4,3,47))
    for x in (155,335):
        s.box(g,"steel",(x,-612,127),(14,45,254),1.8)
        s.box(g,"patina",(x,-637,127),(12,9,243),2)
        s.box(g,"cyan",(x,-642,148),(3,1,177))
        s.collider(g,(x,-617,127),(14,49,254))
    s.box(g,"dark",(245,-644,255),(202,98,16),2)
    s.box(g,"warm",(245,-633,246),(132,21,3),1)
    s.box(g,"dark",(245,-610,300),(204,23,58),3)
    s.text(g,"white","RESERVE",(245,-622,300),24)
    s.box(g,"hatch",(245,-615,.5),(164,54,1),.15)
    # Two freight lane lines and three separated visual cues to the terminal.
    for x in (-239,-1):
        s.box(g,"old_paint",(x,-234,.18),(5,1240,.32))
    for y in (-789,-520,-418):
        for d in (-1,1):
            s.beam(g,"white",(245+d*31,y,.21),(245,y+21,.21),7,.38)
    for x in (-220,-20):
        for y in range(-823,385,42):
            s.box(g,"old_paint",(x,y,.2),(3.5,21,.34))
    s.text(g,"ink","03",(-120,-761,.3),72,"floor")
    s.text(g,"white","OUT",(-120,-412,.3),41,"floor")
    s.text(g,"white","IN",(-120,327,.3),41,"floor")


def _reserve_terminal(s):
    """Walk straight through the personnel portal and approach the reader."""
    g = FIT
    s.marker("Dispatch",(245,-330,0))
    s.marker("Display",(245,-232,140))
    s.collider(g,(245,-183,48),(224,94,96))
    s.collider(g,(245,-164,159),(217,57,126))
    # Kick plinth, the pair of worn steel drawer units and a solid butcher block.
    for x in (167,323):
        s.box(g,"rubber",(x,-180,6),(57,78,12),1)
        s.box(g,"painted",(x,-181,51),(63,81,78),2)
        for z in (27,54,77):
            s.box(g,"dark",(x,-222,z),(57,4,29 if z==27 else 20),1)
            s.box(g,"blue",(x,-225,z),(54,3,26 if z==27 else 17),1)
            s.box(g,"zinc",(x,-228,z+3),(26,4,3),.5)
            s.box(g,"paper",(x,-227,z-3),(12,1,4))
    s.box(g,"wood",(245,-183,93),(224,94,8),1.2)
    s.box(g,"steel",(245,-230,93),(223,3,8),1)
    for x in (142,348):
        s.box(g,"dark",(x,-144,155),(8,8,126),1)
        s.beam(g,"zinc",(x,-144,190),(x,-177,215),3)
    s.box(g,"dark",(245,-144,164),(201,6,89),2)
    s.box(g,"steel",(245,-179,218),(217,79,9),2)
    s.box(g,"warm",(245,-200,212),(190,9,4),1)
    s.box(g,"dark",(245,-216,231),(190,8,31),2)
    s.text(g,"white","RACK CONTROL",(245,-220.5,231),13)
    s.cyl(g,"dark",(245,-177,98),(245,-177,152),6,16)
    s.box(g,"steel",(245,-182,98),(60,33,3),1)
    s.box(g,"patina",(245,-188,143),(103,28,67),4)
    s.box(g,"dark",(245,-204,143),(98,8,62),3)
    s.box(g,"ink",(245,-208,145),(86,3,49),1)
    s.text(g,"frost","RESERVE",(245,-210,159),8)
    s.box(g,"blue",(245,-210,151),(76,1,1))
    for i in range(3):
        x=220+i*25
        s.box(g,"cyan" if i==0 else "blue",(x,-210,137),(21,1,15),.4)
        for z in (134,139):
            s.box(g,"ink",(x,-211,z),(16,1,3))
    for i in range(4):
        s.box(g,"signal" if i==3 else "steel",(273+i*4,-209,116),(2,2,2),.3)
    s.box(g,"rubber",(245,-214,99),(66,25,4),1.2)
    for i in range(4):
        for j in range(13):
            s.box(g,"orange" if j==12 else "zinc" if j==0 else "steel",
                  (218+j*4.5,-221+i*5,101.5),(4,4,2),.4)
    # Numbered dispatch slips and a sealed label printer, with paper on the lip.
    for z in (147,178):
        s.box(g,"steel",(169,-155,z),(41,19,14),1)
        for j in range(3):
            x=155+j*13
            s.box(g,"paper",(x,-157,z+12),(12,1,14))
            s.box(g,"orange",(x,-158,z+16),(10,1,2))
            s.box(g,"ink",(x,-158,z+11),(8,1,1))
    s.box(g,"dark",(322,-182,113),(45,53,32),3)
    s.box(g,"enamel",(322,-182,123),(46,55,17),3)
    s.box(g,"ink",(322,-209,115),(35,3,5),.8)
    s.box(g,"paper",(322,-218,114),(26,16,.5),rot=(9,0,0))
    for j in range(12):
        s.box(g,"ink",(311+j*1.8,-217,114.4),(.6+.26*(j%3),5,.2),rot=(9,0,0))
    s.box(g,"cyan",(340,-210,121),(3,1,3))
    for dz in (0,1,2):
        s.box(g,"paper",(165,-200,97.2+dz*.34),(33,45,.3),rot=(0,0,5-4*dz))
    for i in range(6):
        s.box(g,"ink",(164,-188-i*4,98.12),(22-i%2*8,.6,.17))
    s.cyl(g,"yellow",(173,-216,99),(179,-189,99),.8,8)
    s.cyl(g,"rubber",(173,-216,99),(172,-220.5,99),.9,8)
    # Floor mat with contrasting edge tapes.
    s.box(g,"rubber",(245,-315,.45),(202,155,.9),.2)
    for x in (149,341):
        s.box(g,"yellow",(x,-315,.98),(3,145,.14))
    for i in range(23):
        s.box(g,"dark",(245,-385+i*6,1),(179,1,.2))


def _pallet(s,x,y,z):
    """Full sized fork pockets with discontinuous runners."""
    for u in (x-45,x,x+45):
        s.box(RACK,"wood",(u,y,z+1.5),(13,86,3))
        for v in (y-34,y+34):
            s.box(RACK,"wood",(u,v,z+7),(13,15,8))
    for i in range(5):
        s.box(RACK,"wood",(x,y+18*(i-2),z+12.5),(107,14,3),.45)


def _rack(s):
    g=RACK
    for x in (-339,-113,113,339):
        for y in (443,550):
            s.box(g,"steel",(x,y,3),(19,22,6),1)
            s.box(g,"blue",(x,y,180),(8,9,358),.8)
        s.box(g,"yellow",(x,436,26),(15,20,52),2)
        s.box(g,"ink",(x,425,32),(15,3,13))
        for z in range(63,350,15):
            s.box(g,"ink",(x,438.5,z),(2.5,.6,5))
        for i in range(4):
            a,b=(443,550) if i%2 else (550,443)
            s.beam(g,"steel",(x,a,12+i*80),(x,b,92+i*80),4,6)
    s.collider(g,(0,496,184),(696,139,368))
    for level,z in enumerate((18,132,246)):
        for y in (443,550):
            s.box(g,"orange",(0,y,z-7),(687,11,11),1)
        for j,x in enumerate((-226,0,226)):
            s.box(g,"steel",(x,496,z-1),(216,108,2))
            s.box(g,"white",(x,436,z-7),(42,2,10),.3)
            s.text(g,"ink",f"{chr(65+j)} - 0{level+1}",(x,434.5,z-7),6.5)
            if (j,level) in ((1,0),(2,1)):
                continue
            for d in (-51,51):
                u=x+d
                if d<0 and (j+level)%3==1:
                    _pallet(s,u-2,496,z)
                    _pallet(s,u-2,496,z+14)
                    continue
                if d>0 and j==1 and level==2:
                    continue
                # Clipped transit trunks keep the top deck under the low eave.
                h=60+(j*2+level)%3*7
                s.box(g,"wood",(u,496,z+5),(96,86,10),1)
                skin=("olive","patina","painted","oxblood")[(j+2*level+(d>0))%4]
                s.box(g,skin,(u,496,z+10+h/2),(91,77,h),3)
                for a in (u-29,u+29):
                    s.box(g,"dark",(a,496,z+10+h/2),(5,79,h+1),.6)
                    s.box(g,"zinc",(a,455,z+29),(8,5,9),1)
                for a in (14,9+h):
                    s.box(g,"steel",(u,496,z+a),(95,81,6),1)
                s.box(g,"paper",(u,456,z+44),(32,3,22),.4)
                for i in range(9):
                    s.box(g,"ink",(u+i*2.2-9,454,z+44),(.8+.37*(i%3),1,11))
                s.box(g,"yellow",(u,454,z+51),(25,1,2))
    for x,letter in ((-226,"A"),(0,"B"),(226,"C")):
        s.box(g,"dark",(x,433,356),(61,9,38),2)
        s.text(g,"white",letter,(x,428,356),25)
        s.box(g,"warm",(x,427,342),(45,1,2))


def _rollers(s):
    g=FIT
    # Unpowered roller bed, with a low frame on four pairs of screw feet.
    for x in (-348,-268):
        s.box(g,"dark",(x,-202,81),(6,501,11),.6)
        s.box(g,"yellow",(x,-202,78),(6.5,488,2))
        for y in (-433,-267,-101,29):
            s.box(g,"steel",(x,y,43),(6,6,72),.6)
            s.cyl(g,"zinc",(x,y,3),(x,y,10),2.4)
            s.box(g,"rubber",(x,y,2),(11,11,4),.6)
            if x==-268:
                s.box(g,"steel",(-308,y,27),(80,4,5))
        s.beam(g,"zinc",(x,-434,20),(x,-267,73),4)
        s.beam(g,"zinc",(x,29,20),(x,-101,73),4)
    for i in range(59):
        y=-445+8.4*i
        s.cyl(g,"zinc" if i%5 else "steel",(-345,y,85),(-271,y,85),3.45,12)
        s.cyl(g,"steel",(-265,y,84),(-263,y,84),1.45,6)
    s.collider(g,(-308,-202,45),(91,501,90))
    # Parcels use bar seals instead of suggesting units of the live inventory.
    for i,y in enumerate((-383,-221,2)):
        h=(44,35,51)[i]
        s.box(g,"canvas",(-308,y,88.5+h/2),(55,67,h),1)
        s.box(g,"paper",(-308,y,88.5+h/2),(56,8,h+1),.5)
        for x in (-327,-289):
            s.box(g,"dark",(x,y,88.5+h/2),(3,68,h+2),.6)
        s.box(g,"white",(-280,y+15,109),(1,18,11))
        for j in range(8):
            s.box(g,"ink",(-279.3,y+9+1.7*j,109),(.5,.7+(.3*(j%2)),8))
    # A scanner arch and a guarded three-colour beacon.
    for x in (-265,-351):
        s.box(g,"patina",(x,-265,120),(10,35,89),2)
        s.box(g,"dark",(x,-265,156),(12,41,24),1.5)
    s.box(g,"patina",(-308,-265,163),(91,39,12),1.7)
    s.box(g,"cyan",(-308,-265,156),(69,20,3),.7)
    for i,m in enumerate(("dark","signal","steel","frost","rubber")):
        s.cyl(g,m,(-265,-265,169+i*6),(-265,-265,175+i*6),4,12)
    s.collider(g,(-308,-265,133),(96,41,107))
    s.box(g,"dark",(-308,46,93),(92,6,17),1)
    s.box(g,"ink",(-307,-455,66),(87,7,35),1.5)
    s.text(g,"white","SORT",(-307,-459,66),12)


def _hand_truck(s):
    # Hand hydraulic jack parked beside the return wall, off the cross aisle.
    g=FIT
    for x in (250,292):
        s.box(g,"orange",(x,211,12),(16,124,9),1.6)
        s.beam(g,"orange",(x,272,12),(x,279,9),15,6)
        for y in (244,258):
            s.cyl(g,"rubber",(x-6,y,4.5),(x+6,y,4.5),4.5,12)
        s.box(g,"orange",(x,153,25),(15,11,30),2)
        s.beam(g,"orange",(x,163,37),(x,190,15),14,6)
    s.box(g,"orange",(271,150,37),(58,19,13),2)
    s.box(g,"ink",(271,140,37),(32,2,9))
    s.text(g,"white","2.0 t",(271,138,37),6)
    s.cyl(g,"steel",(271,125,20),(271,125,44),9)
    s.cyl(g,"zinc",(271,125,39),(271,125,51),5)
    s.cyl(g,"dark",(251,125,10),(291,125,10),3)
    s.beam(g,"steel",(271,125,24),(271,152,23),15,8)
    for x in (259,283):
        s.cyl(g,"rubber",(x-5,125,10),(x+5,125,10),10,16)
        s.cyl(g,"steel",(x-6,125,10),(x+6,125,10),6,14)
    s.cyl(g,"ink",(271,125,47),(271,106,107),3,14)
    for x in (251,291):
        s.cyl(g,"ink",(271,106,106),(x,103,114),2.4)
        s.cyl(g,"ink",(x,103,114),(x,100,128),2.4)
    s.cyl(g,"rubber",(251,100,128),(291,100,128),3)
    s.cyl(g,"orange",(260,102,120),(282,102,120),1.3)
    s.collider(g,(271,137,62),(64,80,124))
    s.collider(g,(271,220,12),(58,116,24))
    for x in (205,335):
        s.box(g,"old_paint",(x,189,.15),(4,240,.25))
    s.text(g,"white","PARK",(271,48,.18),18,"floor")


def _cooling(s):
    """Salvaged chiller cassette and floor-mounted receiver. Faces +X."""
    g=FIT
    s.box(g,"concrete",(-307,234,9),(98,220,18),1)
    s.box(g,"blue",(-311,183,110),(88,104,184),4)
    s.collider(g,(-309,235,104),(101,229,208))
    for z in (68,152):
        s.cyl(g,"ink",(-269,183,z),(-263,183,z),39,24)
        for j in range(8):
            a=tau*j/8
            s.box(g,"steel",(-260,183+19*cos(a),z+19*sin(a)),(4,33,10),.9,
                  rot=(360*j/8-16,0,0))
        s.cyl(g,"zinc",(-259,183,z),(-254,183,z),8,14)
        for r in (18,29,40):
            for j in range(16):
                a,b=tau*j/16,tau*(j+1)/16
                s.cyl(g,"dark",(-252,183+r*cos(a),z+r*sin(a)),
                      (-252,183+r*cos(b),z+r*sin(b)),.9,6)
        for j in (-1,1):
            s.cyl(g,"dark",(-252,155,z+28*j),(-252,211,z-28*j),1,6)
    for z,m,h,r in ((17,"steel",10,32),(27,"patina",119,31),
                    (146,"steel",6,32),(152,"zinc",7,27),(159,"dark",6,12)):
        s.cyl(g,m,(-311,289,z),(-311,289,z+h),r,20)
    for z in (65,123):
        s.cyl(g,"white",(-311,289,z),(-311,289,z+4),31.6,20)
    s.cyl(g,"rust",(-311,289,165),(-311,289,243),5)
    s.cyl(g,"rust",(-311,289,242),(-311,183,242),5)
    s.cyl(g,"rust",(-311,183,242),(-311,183,198),5)
    for y in (183,289):
        s.cyl(g,"steel",(-311,y,235),(-311,y,247),7.5)
    s.box(g,"dark",(-311,183,210),(86,21,16),1)
    s.box(g,"warm",(-311,171,210),(63,4,4))


def build(s):
    _shed(s)
    _portals(s)
    _reserve_terminal(s)
    _rack(s)
    _rollers(s)
    _hand_truck(s)
    _cooling(s)
