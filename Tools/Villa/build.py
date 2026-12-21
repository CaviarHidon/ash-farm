"""Run inside Blender in background mode. All assets use local metre pivots."""
import sys,json
from pathlib import Path
import bpy

sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/d) for d in ("Tools/Villa","Tools/Maple","Tools/M04/Warehouse")]
import villa,attic,rose,parlor,house,workrooms,garage,companions
from joinery import Part, Interior
from ny_villa import FLOORS

dest=root/"Saved/Villa"
dest.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system="METRIC"
solids=Part()
parts=[]
f,u=FLOORS
for name,build,offset in (
    ("Shell",villa.shell,()),("Roof",villa.roof,()),("Porch",villa.porch,()),
    ("Grounds",rose.grounds,()),("Garden",rose.garden,()),("Entry",villa.entry,()),
    ("Music",parlor.music,(0,0,f)),("Hearth",parlor.hearth,(0,0,f)),
    ("Kitchen",workrooms.kitchen,(-5.88,6.73,f)),
    ("Reading",attic.reading,(0,0,u)),("Bedroom",attic.bedroom,(0,0,u)),
    ("Gallery",attic.gallery,(0,0,u)),("Bath",workrooms.bath,(-5.88,6.73,u)),
    ("Closet",companions.closet,(-2.019,6.73,u))):
    builder=Part if name in ("Shell","Roof","Porch","Grounds","Garden") else Interior
    p=builder(solids,offset or (0,0,0))
    build(p)
    parts.append(p.export("Villa"+name,dest))
parts.append(solids.export("VillaCollision",dest))


class StandIn(Part):
    """Preserve openings and primary silhouettes without joinery and small detail."""
    def solid(self,*args): pass

    def mesh(self,mat,vertices,faces,bevel=0,smooth=False):
        if mat.partition('#')[0] in ('plank','rug','linen','glass','mirror'):return
        spans=sorted(max(axis)-min(axis) for axis in zip(*vertices))
        if spans[2]<.47 or spans[1]<.035 or len(vertices)>110:return
        if spans[0]<.047 and spans[1]<.115 and spans[2]<2.3:return
        super().mesh(mat,vertices,faces,0,smooth)


for home in ("Villa","Maple"):
    p=StandIn()
    if home=="Villa":
        for face in villa.WINDOWS[0]:
            for i in (0,1):villa.wall(p,face,i)
        villa.ceiling(p)
        for h in (f,u):
            p.box("ivory",(0,6,h-.136),(12,12,.264))
        villa.roof(p,False)
        villa.porch(p)
        p.box('lawn#79994b',(0,2.75,-.044),(16,21.5,.104))
        rose._walls(p)
        rose._borders(p,False)
    else:
        for face in house.WINDOWS[0]:house.wall(p,face)
        for h in (.48,3.58,6.68):p.box("ivory",(0,6,h-.13),(10,12,.26))
        house.roof(p)
        house.grounds(p)
        garage.garage(p)
        # Low polygon canopies preserve the street silhouette at the switch.
        for x,y,h,r in ((-4.43,-4.19,4.23,2.43),(-7.24,3.17,5.57,2.63),
                         (9.56,-1.78,5.32,2.49),(3.77,17.6,3.53,1.96)):
            p.rod("walnut",(x,y,0),(x,y,h),.179,.085,7)
            for a,b,m in ((-.23,.15,"leaf#865128"),(.43,.1,"leaf#985c28"),(0,-.45,"leaf#a76d32")):
                p.ell(m,(x+a*r,y+b*r,h+a),(r*.68,r*.67,r*.74),n=8,rings=4)
    parts.append(p.export(home+"Facade",dest))
(dest/"parts.json").write_text(json.dumps(parts,indent=2))
print("VILLA_READY",len(parts))
