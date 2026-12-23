"""Build a phrase-specific decorative font from the supplied page 2 print."""
from pathlib import Path
import json,re,unicodedata
import numpy as np,cv2 as cv
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR,buildCPAL
out=Path(__file__).resolve().parents[1]/'private'
d=json.loads((out/'text.js').read_text(encoding='utf8')[11:])
phrase=re.sub('<[^>]+>','',d['pages'][0][0][1].split('<span class=end>')[0]).strip()
words=phrase.split()
assert len(words)==4
# Coordinates in the unscaled embedded page JPEG, left to right.
im=cv.imread(str(out/'sheets/11.jpg'))[500:631,366:920]
im=cv.resize(im,None,fx=6,fy=6,interpolation=cv.INTER_CUBIC)
b,g,r=cv.split(im.astype('int16'))
gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
ink=(gray<177)|((r-g>56)&(g<193))|((b-r>25)&(r<168))
blue=(b-r>16)&(b-g>4)
red=(r-g>38)
gold=red&(np.indices(gray.shape)[1]>232*6)
masks=[ink&~(red|blue),ink&blue,ink&red&~gold,ink&gold]
fb=FontBuilder(1000,isTTF=True)
glyphs={};metrics={};layers={}
cmap={ord(c):'empty' for c in phrase}
def glyph(name,mask,width,left):
    pen=TTGlyphPen(None)
    if mask is not None:
        contours,_=cv.findContours(mask.astype('uint8'),cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            if cv.contourArea(contour)<14:continue
            pts=cv.approxPolyDP(contour,1.45,True).reshape(-1,2)
            if len(pts)<3:continue
            xy=[(round((x/6-left)*10),round((100-y/6)*10)) for x,y in pts]
            pen.moveTo(xy[0])
            for point in xy[1:]:pen.lineTo(point)
            pen.closePath()
    gl=pen.glyph()
    glyphs[name]=gl
    metrics[name]=(width,min([v[0] for v in gl.coordinates],default=0) if gl.numberOfContours else 0)
glyph('.notdef',None,0,0);glyph('empty',None,0,0)
edges=[32,241,322,373,537]
for i,word in enumerate(reversed(words)):
    # One advance per word. The original Unicode characters remain in the DOM.
    unique=[ch for ch in word if phrase.count(ch)==1 and unicodedata.category(ch)=='Lo']
    assert unique
    name='word'+str(i)
    cmap[ord(unique[0])]=name
    left,right=edges[i:i+2]
    w=(right-left)*10
    section=np.zeros_like(ink)
    section[:,left*6:right*6]=True
    # Separate the overlapping strokes of the final two words by component.
    glyph(name,ink&section,w,left)
    layers[name]=[]
    for j,m in enumerate(masks):
        if not (m&section).any():continue
        layer=name+'layer'+str(j)
        glyph(layer,m&section,w,left)
        layers[name].append((layer,0xffff if j==0 else j-1))
fb.setupGlyphOrder(list(glyphs))
fb.setupCharacterMap(cmap)
fb.setupGlyf(glyphs);fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=900,descent=-100)
fb.setupNameTable(dict(familyName='Private Opening',styleName='Regular'))
fb.setupOS2(sTypoAscender=900,sTypoDescender=-100,usWinAscent=1000,usWinDescent=300)
fb.setupPost()
fb.font['COLR']=buildCOLR(layers)
fb.font['CPAL']=buildCPAL([[(.11,.37,.55,1),(.9,.23,.09,1),(.82,.55,.12,1)]])
fb.font.flavor='woff2'
fb.font.save(out/'opening.woff2')
