"""Locate printed verse medallions. Keep only unambiguous, complete rows."""
from pathlib import Path
import cv2 as cv
import json,numpy as np
out=Path(__file__).resolve().parents[1]/'private'
data=json.loads((out/'text.js').read_text(encoding='utf8')[11:])
def scan(p):
    return cv.imread(str(out/'sheets'/f'{p+9}.jpg'),cv.IMREAD_REDUCED_GRAYSCALE_2)
ref=scan(591)
tiles=[]
for x,y in [(386,139),(218,139),(354,189),(207,241),(384,293),(151,190),(339,345),(287,395)]:
    tiles.append(ref[y-20:y+20,x-18:x+18])
template=np.median(tiles,axis=0).astype('uint8')
template[10:30,9:27]=245
positions={}
count=0
for p,rows in enumerate(data['pages'],1):
    if p<=2:continue
    x,y,r,b=data['frames'][p-1]
    img=scan(p)
    corr=cv.matchTemplate(img,template,cv.TM_CCOEFF_NORMED)
    yy,xx=np.where((corr==cv.dilate(corr,np.ones((27,27),np.uint8)))&(corr>.39))
    centers=[(int(a+18),int(c+20)) for a,c in zip(xx,yy) if x+13<a+18<r-13]
    for line in range(1,16):
        keys=[key for key,t,nums in rows if nums[-1]==line]
        if not keys:continue
        mid=y+(b-y)*(line-.5)/15+(8-line)*.65
        hits=sorted([xy for xy in centers if abs(xy[1]-mid)<17],reverse=True)
        if len(hits)==len(keys):
            positions.update(zip(keys,hits))
        count+=len(keys)
print(len(positions),count,[positions.get('86:'+str(i)) for i in range(1,18)])
(out/'anchors.json').write_text(json.dumps(positions))
