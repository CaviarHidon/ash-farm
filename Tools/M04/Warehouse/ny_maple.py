"""The restored north-block home uses the original loss as a site reservation."""
LOT = (13, -7)
SEED = 27286
X,Y,Z = 646.,-267.,.15
FLOORS = (.48, 3.58)
# Openings (start, end, sill) in metres. Edges run left to right / front to back.
WINDOWS = [
    dict(front=[(-3.75,-1.05,.65),(2.65,3.81,.72)],
         left=[(2.68,3.88,.65),(7.98,9.38,1.03)],
         right=[(7.7,9.7,.76)],
         rear=[(-3.23,-.93,1.03),(2.85,4.07,.78)]),
    dict(front=[(-3.75,-1.05,.65),(1.23,2.66,.65)],
         left=[(2.68,3.88,.65),(7.98,9.38,.86)],
         right=[(2.12,3.38,.85)],
         rear=[(-4.08,-1.68,.86),(3.02,4.27,1.05)])]


def approach():
    """Shared landing profiles for the district walk survey and in-game collision."""
    yield (1.65,-2.64,.08),(2.1,.36,.16)
    yield (1.65,-2.28,.16),(2.1,.36,.32)
    yield (2.05,-1.05,.24),(4.1,2.1,.48)


def panes(table):
    import ny_plan
    for level,walls in enumerate(WINDOWS):
        for wall,spans in walls.items():
            for a,b,sill in spans:
                mid = (a+b)/2
                x,y = dict(front=(mid,.03),rear=(mid,11.97),left=(-4.97,mid),right=(4.97,mid))[wall]
                e,n,z = ny_plan.world(X+x,Y+y,Z+FLOORS[level]+(sill+2.35)/2)
                width = b-a-.084
                across = (0,width*100,0) if wall in ("front","rear") else (width*100,0,0)
                # Kind 6 is a clear pane without a second sash. The permanent
                # painted rails and stiles in the house mesh surround each one.
                table.emit((n,e,z),across,(0,0,(2.35-sill-.084)*100),6,
                           6 if width>1.95 else 3,4,0)
