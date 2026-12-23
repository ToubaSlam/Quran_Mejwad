from pathlib import Path
from hashlib import sha256
from io import BytesIO
import json
import pymupdf as pdf
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
src = root / 'source/mushaf.pdf'
doc = pdf.open(src)
toc = doc.get_toc()
assert len(doc) == 685
samples = [1,5,8,9,10,11,31,126,189,291,292,613,614,616,618,667,672,678,684,685]
sheet = Image.new('RGB',(1200,2200),'#fef9db')
pen = ImageDraw.Draw(sheet)
exceptions = {}
for n,p in enumerate(doc,1):
    im, = p.get_images()
    assert im[2:6] == (1298,1897 if n==1 else 1870,8,'DeviceRGB') and im[8]=='DCTDecode', n
    assert not p.get_fonts() and not p.get_text().strip(), n
    rect = p.get_image_rects(im[0])[0]
    dpi = [round(im[2]*72/rect.width,2),round(im[3]*72/rect.height,2)]
    if any(abs(v-200)>=1 for v in dpi) or rect != p.rect:
        exceptions[n] = [dpi,list(rect),list(p.rect)]
    if n in samples:
        img = Image.open(BytesIO(doc.extract_image(im[0])['image']))
        img.thumbnail((290,410))
        row,col=divmod(samples.index(n),4)
        sheet.paste(img,(col*300+5,row*440+24))
        pen.text((col*300+8,row*440+3),f'PDF {n}'+(f'   /   Mushaf {n-9}' if 10<=n<=613 else ''),fill='#234538',font_size=16)
sheet.save(root/'docs/inspection.jpg',quality=94)
surahs=[x for x in toc if x[0]==3 and 10<=x[2]<=613]
assert len(surahs)==114
report=dict(sha256=sha256(src.read_bytes()).hexdigest(),pages=len(doc),surahs=len(surahs),
    missing=[p-9 for p in range(10,614) if not any(x[2]==p for x in toc)],geometry=exceptions,
    sections=[x for x in toc if x[0]==2],samples=[x for x in toc if x[2] in [31,291,292]])
(root/'docs/audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
