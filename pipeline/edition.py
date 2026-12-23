"""Use the Uthmani endpoint verbatim. Map only matching tajweed annotations."""
import re,difflib

def edition(key,markup,reference,nums):
    original,number=markup.split('<span class=end>')
    assert int(number.split('<')[0])==int(key.split(':')[1])
    plain=''
    colors=[]
    current=''
    for chunk in re.split(r'(<[^>]+>)',original):
        if chunk.startswith('<'):
            rule=re.search('class=([a-z_]+)',chunk)
            current=rule[1] if rule else ''
        else:
            colors.extend([current]*len(chunk))
            plain+=chunk
    raw,digits=reference[key].rsplit(None,1)
    assert digits==number.split('<')[0]
    separator=reference[key][len(raw)]
    target=['']*len(raw)
    for op,a,b,c,d in difflib.SequenceMatcher(None,plain,raw,autojunk=False).get_opcodes():
        if op=='equal':target[c:d]=colors[a:b]
        elif op=='replace' and len(set(colors[a:b]))==1 and b-a==d-c:
            target[c:d]=colors[a:b]
    result=[]
    current=''
    for char,color in zip(raw,target):
        if char.isspace():color=''
        if current!=color:
            if current:result.append('</tajweed>')
            if color:result.append('<tajweed class='+color+'>')
        current=color
        result.append(char)
    if current:result.append('</tajweed>')
    text=''.join(result)
    assert re.sub('<[^>]*>','',text)==raw
    indices=nums.copy()
    if '\u06e9' in raw:indices.pop(-2)
    if key in ('2:181','13:37'):
        i=3 if key=='2:181' else 8
        indices.insert(i,indices[i-1])
    if key in ('15:7','27:20','36:22'):
        i=4 if key=='27:20' else 1
        indices.pop(i)
    assert len(indices)==len(raw.split())+1,key
    return text+separator+'<span class=end>'+number,indices
