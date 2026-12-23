"""Manual Al-A'la tap regions measured at half the native dimensions."""
from pathlib import Path
import pymupdf as pdf

root = Path(__file__).resolve().parents[1]
out = root/'private'
out.mkdir(exist_ok=True)
doc = pdf.open(root/'source/mushaf.pdf')
# Each row lists its top, first verse, right edge, then successive left edges.
rows = {591:[
 (525,1,514,315,163,34),
 (576,3,514,477,297,117,34),
 (627,6,514,410,106,34),
 (678,8,514,413,204,34),
 (730,11,514,337,122,34),
 (781,13,514,387,234,39)],
 592:[(65,16,601,350,153,123),(116,18,601,337,123)]}
pages=''
for n,lines in rows.items():
    p=doc[n+8]
    (out/f'{n}.jpg').write_bytes(doc.extract_image(p.get_images()[0][0])['image'])
    pages+=f'<section id="p{n}"><img src="{n}.jpg" alt="صفحة {n}"><svg viewBox="0 0 649 935">'
    shapes={}
    for i,(y,start,*edges) in enumerate(lines):
        bottom=lines[i+1][0] if i+1<len(lines) else (832 if n==591 else 167)
        for v,(right,left) in enumerate(zip(edges,edges[1:]),start):
            shapes[v]=shapes.get(v,'')+f'<rect x="{left}" y="{y}" width="{right-left}" height="{bottom-y}"/>'
    for v,s in shapes.items():
        pages+=f'<g data-v="{v}" role="button" aria-label="الآية {v}" tabindex="0">{s}</g>'
    pages+='</svg></section>'
template=(root/'pipeline/preview.html').read_text(encoding='utf8')
if __name__ == '__main__':
    (out/'sample.html').write_text(template.replace('<!--pages-->',pages),encoding='utf8')
