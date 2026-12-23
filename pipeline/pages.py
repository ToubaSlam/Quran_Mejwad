"""Build the GitHub Pages shell using only tracked source templates."""
from pathlib import Path
import re

root = Path(__file__).resolve().parent
def read(name):
    return (root / name).read_text(encoding='utf8')

s = read('digital.html')
s = s.replace('/*HEADER_js*/', read('header.js')).replace('/*HEADER_css*/', read('header.css'))
s = s.replace('data:font/woff2;base64,HAFS_FONT','https://verses.quran.foundation/fonts/quran/hafs/uthmanic_hafs/UthmanicHafs1Ver18.woff2')
s = re.sub('<option value="radio">.*?</option>', '', s)
s = s.replace('RADIO_URLS','{}').replace('START_PAGE','1')
s = s.replace('/*MADINAH_ART*/','').replace("edition.value==='madinah'?618/865:649/935",'618/865')
s = s.replace("const md=edition.value==='madinah',width=md?618:649", "const md=true,width=618\n sheet.dataset.style=edition.value")
s = s.replace('p===1?243:375','309').replace('>مصحف التجويد<','>الإطار الذهبي<').replace('>طبعة المدينة بألوان التجويد<','>الإطار الأخضر<')
s = re.sub(r"^ +body.style.setProperty\('--frame'.*$", '', s, flags=re.M)
s = s.replace('</style>', '''
.madinah article{background:white;--rim:#97682c}
.madinah[data-style=madinah] article{--rim:#25715b}
.madinah article:before{inset:79px 59px 47px;background:none;border:6px double var(--rim);outline:2px solid #d2ac60;outline-offset:5px;border-radius:15px}
.madinah .opening:before{inset:135px 94px 148px;border-radius:220px;box-shadow:0 0 0 19px #dbc17a33,0 0 0 23px var(--rim)}
.madinah .mdTitle{background:white;border-block:2px solid var(--rim);color:#142f28;line-height:41px}
.madinah .mdTitle:before,.madinah .mdTitle:after{content:"✥";margin:0 9px;color:var(--rim)}
#loading{position:fixed;inset:40% 5% auto;text-align:center;background:#142f28;color:white;padding:20px;z-index:50}
</style>''')
s = s.replace('<script src="text.js"></script>\n<script>', '''<div id="loading" role="status">جارٍ تحميل المصحف من Quran.com …</div>
<script src="online.js"></script>
<script>
async function boot(){
const data=await loadReader()
''')
s = s.replace("Promise.all([document.fonts.load", "return Promise.all([document.fonts.load")
s = s.replace('</script></html>', '''}
const statusBox=document.getElementById('loading')
boot().then(()=>statusBox.remove()).catch(error=>{
 console.error(error)
 statusBox.innerHTML='تعذر تحميل المصحف. <button onclick="location.reload()">إعادة المحاولة</button> <a href="https://quran.com">Quran.com</a>'
})
</script></html>''')
s = re.sub(r"const response=await fetch\('/study.*?const result=await response.json\(\)", "const result=await loadStudy(verse,book,signal)", s, flags=re.S)
(root.parent / 'docs/index.html').write_text(s, encoding='utf8')

