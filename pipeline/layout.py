from pathlib import Path
import json,re,base64
from edition import edition
root=Path(__file__).resolve().parents[1]
out=root/'private'
import subprocess
if not (out/'madinah.json').exists():
    import runpy
    runpy.run_path(str(root/'pipeline/madinah.py'))
lines=json.loads((out/'madinah.json').read_text())
printed=json.loads((out/'lines.json').read_text())
frames=json.loads((out/'frames.json').read_text())
data=json.loads((out/'text.js').read_text(encoding='utf8')[11:])
reference={v['verse_key']:v['text_qpc_hafs'] for v in json.loads((out/'qpc.json').read_text(encoding='utf8'))['verses']}
assert len(reference)==6236
original={v['verse_key']:v['text_uthmani_tajweed'] for v in json.loads((out/'tj.json').read_text(encoding='utf8'))['verses']}
assert list(reference)==[row[0] for page in data['pages'] for row in page]
pages=[[] for _ in range(604)]
changed=set()
for key in reference:
    pg,meta=lines[key]
    assert all(w[2]==pg==w[3] for w in meta)
    pages[pg-1].append([key,original[key]])
    if pg!=printed[key][0]:changed.update([pg,printed[key][0]])
assert [row[0] for page in pages for row in page]==list(reference)
data['pages']=pages
data['marginChanges']=sorted(changed)
for p,page in enumerate(data['pages'],1):
    for row in page:
        k,t=row[:2]
        t=original[k]
        pg,meta=lines[k]
        assert pg==p
        words=re.sub('<[^>]*>','',t).split()
        nums=[w[0] for w in meta]
        for i,w in enumerate(words):
            if w=='\u06de':nums.insert(i,nums[0])
            if w=='\u06e9':nums.insert(i,nums[max(0,i-1)])
        if k in ('37:130','8:6'):nums.insert(1,nums[0])
        assert len(nums)==len(words),(k,words,nums)
        row[1:]=edition(k,t,reference,nums)
data['frames']=frames
data.pop('anchors',None)
subprocess.run(['node',str(root/'pipeline/madinah-frames.mjs')],check=True)
body='const data='+json.dumps(data,ensure_ascii=False)
(out/'text.js').write_text(body,encoding='utf8')
import hashlib
manifest=json.loads((root/'data.json').read_text())
manifest.update(unicodeSource='https://api.quran.com/api/v4/quran/verses/qpc_hafs',unicodeHash=hashlib.sha256((out/'qpc.json').read_bytes()).hexdigest())
manifest.update(layout='https://api.quran.com/api/v4/verses/by_juz/{juz}?words=true&per_page=1000&word_fields=code_v2,v2_page,page_number,line_number,text_qpc_hafs',storedHash=hashlib.sha256(body.encode()).hexdigest())
(root/'data.json').write_text(json.dumps(manifest,indent=2))
font=base64.b64encode((out/'hafs.woff2').read_bytes()).decode()
(out/'compare.html').write_bytes((root/'pipeline/compare.html').read_bytes())
from urllib.request import urlopen
from urllib.parse import urljoin
archive=out/'radio.json'
if not archive.exists():
    with urlopen('https://www.alminshawi.com/data/catalogue.json',timeout=30) as response:
        catalog=json.load(response)
    radio={a['surah']:urljoin('https://www.alminshawi.com/',a['url']) for a in catalog['assets'] if a['section']=='murattal'}
    assert sorted(radio)==list(range(1,115))
    assert all(re.fullmatch(r'https://www\.alminshawi\.com/media/index\.php\?k=[a-f0-9]+',url) for url in radio.values())
    archive.write_text(json.dumps(radio))
import runpy
runpy.run_path(str(root/'pipeline/reader_html.py'))
