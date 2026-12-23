from preview import root, out, doc, pages
import json
from hashlib import sha256

directory = out / 'sheets'
directory.mkdir(exist_ok=True)
for i, page in enumerate(doc,1):
    ref, = page.get_images()
    data = doc.extract_image(ref[0])['image']
    path = directory/f'{i}.jpg'
    if not path.exists() or path.read_bytes()!=data:
        path.write_bytes(data)
    assert sha256(path.read_bytes()).digest()==sha256(data).digest()

index = [[n,title] for level,title,n in doc.get_toc() if level==3 and 10<=n<=613]
assert len(index)==114
overlay = {}
for part in pages.split('<svg viewBox="0 0 649 935">')[1:]:
    overlay[600+len(overlay)] = part.split('</svg>')[0].replace('data-v="','data-v="87:')
for sheet,chapter,lines in [
 (600,86,[(110,1,514,369,201,74,34),(162,4,514,336,132,34),
 (216,6,514,434,189,34),(267,9,514,365,178,34),(319,12,514,322,183,62,34),(370,15,514,381,269,34)]),
 (601,88,[(272,1,601,343,123),(322,3,601,464,310,123),(374,6,601,345,123),
 (426,8,601,420,266,123),(478,11,601,423,279,123),(530,14,601,438,279,123),
 (581,17,601,258,123),(634,18,601,514,272,123),(687,20,601,489,243,123),
 (739,22,601,484,291,123),(789,24,601,500,339,123)])]:
    shapes={}
    for i,(y,v,*edges) in enumerate(lines):
        end=lines[i+1][0] if i+1<len(lines) else (418 if chapter==86 else 843)
        for a,(r,l) in enumerate(zip(edges,edges[1:]),v):
            shapes[a]=shapes.get(a,'')+f'<rect x="{l}" y="{y}" width="{r-l}" height="{end-y}"/>'
    for a,rects in shapes.items():
        overlay[sheet]+=f'<g role="button" tabindex="0" data-v="{chapter}:{a}" aria-label="{chapter}:{a}">{rects}</g>'
template=(root/'pipeline/book.html').read_text(encoding='utf8')
for name,start in [('index',1),('ala',600)]:
    (out/f'{name}.html').write_text(template.replace('INDEX_DATA',json.dumps(index)).replace('OVERLAYS',json.dumps(overlay)).replace('START_PAGE',str(start)),encoding='utf8')
