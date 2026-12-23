import {chromium} from 'playwright'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'msedge'})
try{
 const p=await b.newPage({viewport:{width:1296,height:992}})
 await p.goto('http://127.0.0.1:3048/book/index.html')
 await p.waitForSelector('.piece')
 await p.addStyleTag({content:'article:before{display:none}section{width:649px!important}'})
 const source=JSON.parse(fs.readFileSync('private/qpc.json','utf8')).verses
 const summary=[]
 for(let start=1;start<=604;start+=20){
 const chunk=await p.evaluate(start=>{
 const results=[]
 for(let n=start;n<=Math.min(604,start+19);n++){
 show(n)
 const sheet=main.firstChild
 sheet.fit()
 const [x,y,r,b]=data.frames[n-1]
 const found=[]
 const groups={}
 for(const a of sheet.querySelectorAll('.piece')){
 const width=a.offsetWidth*(a.style.transform?new DOMMatrix(a.style.transform).a:1)
 const right=649-parseFloat(a.style.right)
 const top=parseFloat(a.style.top)
 const key=a.parentElement.dataset.key||'opening'
 if(!Number.isFinite(right)||right>r||right-width<x||top+20<y||top+30>b)found.push(['bounds',key])
 const row=a.dataset.line
 const prev=groups[row]
 if(prev!==undefined&&right>prev+1)found.push(['order',key])
 groups[row]=right-width
 }
 const verses=[...sheet.querySelectorAll('.ayah')].map(el=>[el.dataset.key,el.textContent])
 results.push({n,verses,found,rows:Object.keys(groups).length})
 }
 return results
 },start)
 for(const {n,verses,found,rows} of chunk){
 for(const [key,text] of verses){
 const ref=source.shift()
 assert.equal(key,ref.verse_key)
 assert(text===ref.text_qpc_hafs,'Unicode mismatch '+key)
 }
 assert(fs.statSync('private/frames/'+n+'.webp').size>0)
 summary.push({n,rows,count:verses.length,found})
 }
 }
 assert.equal(source.length,0)
 fs.writeFileSync('docs/page-review.json',JSON.stringify(summary,null,1))
 console.log('Pages',summary.length,'flagged',summary.filter(s=>s.found.length).length,summary.filter(s=>s.found.length).slice(0,3))
}finally{await b.close()}
