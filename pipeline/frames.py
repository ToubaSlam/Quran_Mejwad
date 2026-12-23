from pathlib import Path
from PIL import Image
import numpy as np
import json
out=Path(__file__).resolve().parents[1]/'private'
frames=[[154,245,511,730],[145,245,501,730]]
for p in range(3,605):
    im=Image.open(out/'sheets'/f'{p+9}.jpg')
    im.draft('RGB',(649,935))
    r,g,b=np.asarray(im,dtype=np.int16).transpose(2,0,1)
    mask=(g>r-3)&(g>b+5)&(r<205)
    v=np.where(mask[100:830].sum(0)>240)[0]
    h=np.where(mask[:,80:530].sum(1)>130)[0]
    left=v[v<160];right=v[v>490]
    top=h[(h<68)&(h>22)];bottom=h[(h>=834)&(h<865)]
    if not all(map(len,[left,right,top,bottom])):
        print('check',p);frames.append(None);continue
    x=int(left[-1]);y=int(top[-1]);w=int(right[0]);z=int(bottom[0])
    if not (489<=w-x<=502 and 775<=z-y<=805):print(p,x,y,w,z)
    frames.append([x-2,y-2,w+2,z+2])
(out/'frames.json').write_text(json.dumps(frames))
