"""Regenerate the private, selectable reader from Quran.com and the printed TOC."""
from pathlib import Path
import json, re, subprocess, hashlib, time
import pymupdf as pdf

root=Path(__file__).resolve().parents[1]
out=root/'private'
out.mkdir(exist_ok=True)
def fetch(url):
    return subprocess.check_output(['curl.exe','-fsSL','--retry','2',url])
url='https://api.quran.com/api/v4/quran/verses/uthmani_tajweed'
(out/'qpc.json').write_bytes(fetch(url.replace('uthmani_tajweed','qpc_hafs')))
if not (out/'hafs.woff2').exists():
    (out/'hafs.woff2').write_bytes(fetch('https://verses.quran.foundation/fonts/quran/hafs/uthmanic_hafs/UthmanicHafs1Ver18.woff2'))
raw=fetch(url)
(out/"tj.json").write_bytes(raw)
verses=json.loads(raw)['verses']
keys=[v['verse_key'] for v in verses]
assert len(set(keys))==len(keys)==6236
assert {int(k.split(':')[0]) for k in keys}==set(range(1,115))
assert keys==sorted(keys,key=lambda k:list(map(int,k.split(':'))))
starts={}
names=[]
for level,title,sheet in pdf.open(root/'source/mushaf.pdf').get_toc():
    if 10<=sheet<=613 and level>=3:
        num=int(re.search(r'\d+',title)[0])
        if level==3:
            c=num
            assert c==len(names)+1
            names.append(re.sub(r'^\d+\s*[-–]\s*','',title))
        starts.setdefault(sheet-9,f'{c}:{1 if level==3 else num}')
starts.update({117:'5:51',180:'8:26',283:'17:8',578:'75:20'})
assert len(starts)==604 and len(names)==114
offsets=[keys.index(starts[p]) for p in range(1,605)]+[6236]
assert offsets[0]==0 and all(a<b for a,b in zip(offsets,offsets[1:]))
pages=[]
for p,(a,b) in enumerate(zip(offsets,offsets[1:]),1):
    page=[]
    for v in verses[a:b]:
        key=v['verse_key']
        text=v['text_uthmani_tajweed']
        assert text.strip() and '<span class=end>' in text
        page.append([key,text])
    pages.append(page)
    count=sum(len(re.sub('<[^>]+>','',t).split())-1 for k,t in page)
    if count>180 or count<75: print(p,keys[a],count)
body='const data='+json.dumps(dict(pages=pages,names=names,expires=int(time.time()+6*86400)*1000),ensure_ascii=False)
(out/'text.js').write_text(body,encoding='utf8')
hashof=lambda b: hashlib.sha256(b).hexdigest()
assert hashof((out/'text.js').read_bytes())==hashof(body.encode())
(root/'data.json').write_text(json.dumps(dict(source=url,sourceHash=hashof(raw),storedHash=hashof(body.encode()),pages=604,verses=6236),indent=2))
import runpy
if not all((out/'frames'/f'{n}.webp').exists() for n in range(1,605)):
    subprocess.run(['node',str(root/'pipeline/art.mjs')],check=True)
if not (out/'anchors.json').exists():
    runpy.run_path(str(root/'pipeline/anchors.py'))
runpy.run_path(str(root/'pipeline/layout.py'))
