"""Rose Villa, at the south edge of a formerly collapsed Brooklyn home."""
import ny_plan

LOT=(11,-4)
SEED=25480
X,Y,Z=553.,-144.,.15
DOOR=-3.1
FLOORS=(.54,3.64)
# wall positions, sill, head, columns, rows in a local metre frame
WINDOWS=[
    dict(front=[(-5.37,-4.75,.56,2.53,2,6),(-.49,.49,.83,2.52,3,5),(2.36,4.94,.49,2.52,6,5)],
         rear=[(-4.25,-1.91,1.02,2.35,6,4),(2.29,4.8,.72,2.48,6,5)],
         left=[(8.,9.36,1.03,2.35,4,4)],right=[]),
    dict(front=[(-3.18,-1.54,.74,2.5,6,5),(2.16,4.84,.69,2.56,6,5)],
         rear=[(-4.58,-3.32,1.05,2.35,4,4),(2.14,4.86,.66,2.45,6,5)],
         left=[(3.1,4.35,.83,2.49,4,5)],right=[])]


def steps():
    for x,s in ((DOOR,-1),(.05,1)):
        y=0 if s<0 else 12
        for i in range(3):
            top=.135*(i+1)
            yield (x,y+s*(2.1+.32*(2.5-i)),top*.5),(3.25 if s<0 else 2.5,.32,top)
        yield (0 if s<0 else x,y+s*1.05,.27),(13.12 if s<0 else 5.3,2.1,.54)


def panes(table):
    for f,faces in zip(FLOORS,WINDOWS):
        for face,spans in faces.items():
            for a,b,s,t,col,row in spans:
                c=(a+b)*.5
                x,y=dict(front=(c,.05),rear=(c,11.95),left=(-5.95,c),right=(5.95,c))[face]
                e,n,z=ny_plan.world(X+x,Y+y,Z+f+(s+t)/2)
                w=(b-a-.084)*100
                table.emit((n,e,z),(0,w,0) if face in ("front","rear") else (w,0,0),
                           (0,0,(t-s-.084)*100),6,col,row,0)
