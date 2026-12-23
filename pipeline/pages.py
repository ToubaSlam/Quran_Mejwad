"""Build the GitHub Pages shell using only tracked source templates."""
from pathlib import Path
import re

root = Path(__file__).resolve().parent
def read(name):
    return (root / name).read_text(encoding='utf8')

import json
import shutil

# Publish only the approved reader shell, page frames and layout metadata.
private = root.parent / "private"
docs = root.parent / "docs"
s = (private / "index.html").read_text(encoding="utf8")
assert "localhost" not in s and "file:///" not in s and "Users/" not in s
data = json.loads((private / "text.js").read_text(encoding="utf8")[11:])
assert len(data["frames"]) == len(data["pages"]) == 604
layout = {key:data[key] for key in ("frames","marginChanges","names")}
(docs / "frames").mkdir(exist_ok=True)
shutil.copyfile(private / "sheets/11.jpg", docs / "frames/baqara-opening.jpg")
for page in range(1,605):
    frame = private / "frames" / f"{page}.webp"
    shutil.copyfile(frame, docs / "frames" / frame.name)
s = s.replace('<script src="text.js"></script>\n<script>', '''<div id="loading" role="status">جارٍ تحميل المصحف من Quran.com …</div>
<script src="online.js"></script>
<script>
async function boot(){
const data=Object.assign(await loadReader(),LAYOUT)
''')
s = s.replace("LAYOUT",json.dumps(layout))
assert "async function boot()" in s
s = s.replace("Promise.all([document.fonts.load", "return Promise.all([document.fonts.load")
s = s.replace('</script></html>', '''}
const statusBox=document.getElementById('loading')
boot().then(()=>statusBox.remove()).catch(error=>{
 console.error(error)
 statusBox.innerHTML='تعذر تحميل المصحف. <button onclick="location.reload()">إعادة المحاولة</button> <a href="https://quran.com">Quran.com</a>'
})
</script></html>''')
s = re.sub(r"const response=await fetch\('/study.*?const result=await response.json\(\)", "const result=await loadStudy(verse,book,signal)", s, flags=re.S)
assert "loadStudy(verse,book,signal)" in s and "fetch('/study" not in s
(docs / "index.html").write_text(s, encoding='utf8')

