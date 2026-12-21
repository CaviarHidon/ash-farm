"""Optional authoring step. Extract only the CC0 head from the MakeHuman reference OBJ and targets."""
from pathlib import Path
import json
import numpy as np

sources = {'asian-male-young':.29,'caucasian-male-young':.54,'caucasian-male-old':.17}


def extract(assets):
    lines=(assets/'base.obj').read_text(encoding='utf8').splitlines()
    raw=np.asarray([s.split()[1:4] for s in lines if s.startswith('v ')],dtype=float)
    for key,amount in sources.items():
        shape=np.loadtxt(assets/(key+'.target'))
        raw[shape[:,0].astype(int)]+=amount*shape[:,1:]
    # Fit around the eye pivots, keeping the jaw slightly wider than the base.
    centre=raw[13606:13614].mean(axis=0)
    raw=(raw-[0,centre[1],centre[2]])*10
    faces=[]
    body=False
    for line in lines:
        if line=='g body':
            body=True
        elif line.startswith('g ') and body:
            break
        elif body and line.startswith('f '):
            ids=[int(k.split('/')[0])-1 for k in line.split()[1:]]
            if min(raw[j,1] for j in ids)>-14.7:
                faces.append(ids)
    selected=sorted(set(j for face in faces for j in face))
    remap={v:i for i,v in enumerate(selected)}
    return dict(vertices=raw[selected].round(7).tolist(),faces=[[remap[j] for j in f] for f in faces])


if __name__=='__main__':
    root=Path(__file__).resolve().parents[2]
    path=root/'ArtSource/Survivor/head.json'
    head=extract(root/'Saved/Survivor')
    path.write_text(json.dumps(head,separators=(',',':'))+'\n',encoding='utf8')
    print(len(head['vertices']),'head vertices')
