"""Bundle the private reader with the locally supplied Hafs decorations."""
from pathlib import Path
import os,base64
root=Path(__file__).resolve().parents[1]
out=root/'private'
directory=Path(os.environ.get('MADINAH_APP',r'D:\قران مصحف المدينه'))/'Images'/'Hafs'
def encoded(path):
    return base64.b64encode(path.read_bytes()).decode()
art=['Hafs-Frame.png','Hafs_Al-Fatiha.png','Hafs_Al-Baqara.png','Hafs-souraframe.png']
css=':root{'+''.join('--md%d:url(data:image/png;base64,%s);'%(i,encoded(directory/name)) for i,name in enumerate(art))+'}'
template=(root/'pipeline/digital.html').read_text(encoding='utf8')
for suffix in ['css','js']:
    template=template.replace('/*HEADER_'+suffix+'*/',(root/'pipeline'/('header.'+suffix)).read_text(encoding='utf8'))
template=template.replace('/*MADINAH_ART*/',css).replace('HAFS_FONT',encoded(out/'hafs.woff2')).replace('RADIO_URLS',(out/'radio.json').read_text())
for name,start in [('index',1),('ala',591)]:
    (out/f'{name}.html').write_text(template.replace('START_PAGE',str(start)),encoding='utf8')
