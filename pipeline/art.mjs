import sharp from 'sharp'
import fs from 'node:fs'
const dir=new URL('../private/',import.meta.url)
const file=name=>new URL(name,dir)
const read=name=>JSON.parse(fs.readFileSync(file(name),'utf8'))
const frames=read('frames.json'),lines=read('lines.json')
const {pages}=JSON.parse(fs.readFileSync(file('text.js'),'utf8').slice(11))
fs.mkdirSync(file('frames/'),{recursive:true})
let i=0
async function worker(){
 while(i<604){
 const p=++i
 const [x,y,r,b]=frames[p-1]
 const height=(b-y)/15
 const titles=new Set()
 if(p>2){
 for(const [key] of pages[p-1]){
 if(!key.endsWith(':1'))continue
 const line=lines[key][1][0][0]
 const title=line-(key==='9:1'?1:2)
 if(title>0)titles.add(title)
 }
 if(lines[pages[p-1].at(-1)[0]][1].at(-1)[0]===14)titles.add(15)
 }
 if(!titles.size && fs.existsSync(file('frames/'+p+'.webp')))continue
 const ranges=[]
 let top=y
 for(const t of titles){
 const mid=y+height*(t-.5)+(8-t)*.45
 ranges.push([top,Math.round(mid-30)])
 top=Math.round(mid+30)
 }
 ranges.push([top,b])
 const {data,info}=await sharp(fs.readFileSync(file('sheets/'+(p+9)+'.jpg'))).removeAlpha().raw().toBuffer({resolveWithObject:true})
 for(const [start,end] of ranges){
 for(let j=2*start;j<2*end;j++){
 for(let k=3*(j*info.width+2*x);k<3*(j*info.width+2*r);k+=3){
 data[k]=254;data[k+1]=249;data[k+2]=222
 }
 }
 }
 fs.writeFileSync(file('frames/'+p+'.webp'),await sharp(data,{raw:info}).webp({quality:94,effort:1}).toBuffer())
 }
}
await Promise.all(Array.from({length:4},worker))
