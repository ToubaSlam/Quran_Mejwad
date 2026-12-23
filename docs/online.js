const api='https://api.quran.com/api/v4/'
async function getJSON(url,signal=AbortSignal.timeout(45000)){
 const response=await fetch(url,{signal})
 if(!response.ok)throw Error(url+' '+response.status)
 return response.json()
}

async function loadStudy(key,book,signal){
 const source={muyassar:'tafsirs/16',saheeh:'translations/20',haleem:'translations/85',pickthall:'translations/19'}[book]
 const result=await getJSON(api+source+'/by_ayah/'+key,signal)
 const item=book==='muyassar'?result.tafsir:result.translations?.[0]
 const keys=Object.keys(item?.verses??{})
 if(!item?.text||String(item.resource_id)!==source.split('/')[1]||
    (book==='muyassar'&&!keys.includes(key)))throw Error('Study source mismatch')
 return {keys,text:item.text}
}

// Match longest common substrings recursively as in pipeline/edition.py.
// Only the QPC source provides characters for display.
function annotate(reference,markup){
 const [,raw,space,digits]=reference.match(/^(.+?)(\s+)([٠-٩]+)$/u)
 const [marked,end]=markup.split('<span class=end>')
 if(end.split('<')[0]!==digits||reference.includes('<'))throw Error('Verse mismatch')
 let plain='',rule=''
 const colors=[],target=Array(raw.length).fill('')
 for(const part of marked.split(/(<[^>]+>)/)){
  if(part.startsWith('<'))rule=part.match(/class=([a-z_]+)/)?.[1]||''
  else {plain+=part;colors.push(...Array(part.length).fill(rule))}
 }
 const positions=new Map()
 for(let j=0;j<raw.length;j++){
  if(!positions.has(raw[j]))positions.set(raw[j],[])
  positions.get(raw[j]).push(j)
 }
 function align(a,b,c,d){
  if(a>=b||c>=d)return
  let len=0,x,y,prev=[]
  for(let i=a;i<b;i++){
   const next=[]
   for(const j of positions.get(plain[i])||[]){
    if(j<c||j>=d)continue
    const n=next[j]=(prev[j-1]||0)+1
    if(n>len){len=n;x=i-n+1;y=j-n+1}
   }
   prev=next
  }
  if(!len){
   if(b-a===d-c&&new Set(colors.slice(a,b)).size===1)target.fill(colors[a],c,d)
   return
  }
  for(let i=0;i<len;i++)target[y+i]=colors[x+i]
  align(a,x,c,y)
  align(x+len,b,y+len,d)
 }
 align(0,plain.length,0,raw.length)
 let output=''
 rule=''
 for(let i=0;i<raw.length;i++){
  const next=/\s/.test(raw[i])?'':target[i]
  if(next!==rule){
   if(rule)output+='</tajweed>'
   if(next)output+='<tajweed class='+next+'>'
   rule=next
  }
  output+=raw[i]
 }
 return output+(rule?'</tajweed>':'')+space+'<span class=end>'+digits+'</span>'
}

async function loadReader(){
 const [layout,{chapters},{verses},{verses:colors}]=await Promise.all([
  getJSON('lines.json'),getJSON(api+'chapters'),getJSON(api+'quran/verses/qpc_hafs'),
  getJSON(api+'quran/verses/uthmani_tajweed')
 ])
 if(layout.length!==604||chapters.length!==114||verses.length!==6236||colors.length!==6236)throw Error('Incomplete response')
 let index=0
 const pages=layout.map(counts=>{
  const lines=counts.flatMap((count,i)=>Array(count).fill(i+1))
  const rows=[]
  let offset=0
  while(offset<lines.length){
   const {verse_key:key,text_qpc_hafs:reference}=verses[index]
   const color=colors[index++]
   if(color.verse_key!==key)throw Error(key)
   const size=reference.trim().split(/\s+/).length
   rows.push([key,annotate(reference,color.text_uthmani_tajweed),lines.slice(offset,offset+size)])
   offset+=size
  }
  if(offset!==lines.length)throw Error('Layout mismatch at '+index)
  return rows
 })
 if(index!==6236)throw Error('Incomplete layout')
 return {pages,names:chapters.map(c=>'سورة '+c.name_arabic),expires:Infinity,marginChanges:[]}
}

