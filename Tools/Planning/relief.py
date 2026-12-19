"""Render a georeferenced hillshade from the two authored height fields."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Tools/M04/Warehouse"))
import ny_plan, ny_desert, basin
from station_geometry import Station

# Terrain extent in metres relative to the farm. Origin in Main is x north, y east.
EXTENT=(-1804,-2200,1996,3270)

def build(target):
    target.parent.mkdir(exist_ok=True,parents=True)
    class Mesh:
        def surface(self,mat,points,faces):
            self.xyz=np.array(points)
    mesh=Mesh()
    ny_desert._terrain(mesh)
    xs,ys=np.unique(mesh.xyz[:,0]),np.unique(mesh.xyz[:,1])
    assert (xs[0]-624,ys[0]+380,xs[-1]-624,ys[-1]+380)==EXTENT
    z=mesh.xyz[:,2].reshape(len(ys),len(xs))
    ground=basin.landscape(Station())
    west,south,east,north=EXTENT
    x=np.arange(west+1,east,2)
    xi=x+624
    i=np.searchsorted(xs,xi,side='right')-1
    u=(xi-xs[i])/(xs[i+1]-xs[i])
    field=[]
    for y in range(north-1,south,-2):
        j=np.searchsorted(ys,y-380,side='right')-1
        v=(y-380-ys[j])/(ys[j+1]-ys[j])
        h=z[j,i]*(1-np.maximum(u,v))+z[j+1,i+1]*np.minimum(u,v)+z[j,i+1]*np.maximum(0,u-v)+z[j+1,i]*np.maximum(0,v-u)
        if abs(y+730)<416:
            for k in np.flatnonzero(abs(x-210)<416):
                h[k]=ground((x[k]-210)*100,(y+730)*100)/100-105
        field.append(h)
    h=np.array(field,dtype='f')
    dy,dx=np.gradient(h)
    shade=np.clip((.68-dx*.25-dy*.25)/np.sqrt(1+.25*(dx*dx+dy*dy)), -.25,1.)
    ink=np.clip(70+45*(shade-.5)+np.clip(h,-135,320)*.059,26,141)
    ink-=np.where((np.floor(h/20)!=np.floor((h+dx)/20))|(np.floor(h/20)!=np.floor((h+dy)/20)),10,0)
    rgb=np.stack([ink*1.08,ink*.84,ink*.68],axis=2).round().astype('uint8')
    Image.fromarray(rgb).save(target,quality=92,subsampling=0)

if __name__=="__main__":
    build(ROOT/"Saved/Planning/terrain.jpg")
