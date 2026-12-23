import sharp from 'sharp'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const file=name=>new URL('../private/'+name,import.meta.url)
const read=name=>JSON.parse(fs.readFileSync(file(name)))
const frames=read('frames.json')
function banners(layout){
 const map={}
 for(const [key,[page,words]] of Object.entries(layout)){
  const chapter=Number(key.split(':')[0])
  if(chapter<3||!key.endsWith(':1'))continue
  const row=words[0][0]-(chapter===9?1:2)
  map[chapter]=row===0?[page-1,15]:[page,row]
 }
 assert.equal(Object.keys(map).length,112)
 return map
}
const src=banners(read('lines.json')),dest=banners(read('madinah.json'))
const changed=new Set()
for(const id in src)if(String(src[id])!==String(dest[id])){
 changed.add(src[id][0]);changed.add(dest[id][0])
}
function geometry(p,row){
 const [x,y,r,b]=frames[p-1]
 const middle=y+(b-y)/15*(row-.5)+(8-row)*.45
 return {left:x*2,top:Math.round(middle*2)-53,width:(r-x)*2,height:106}
}
for(const p of changed){
 const [x,y,r,b]=frames[p-1]
 const canvas=sharp(fs.readFileSync(file('sheets/'+(p+9)+'.jpg')))
 const layers=[{input:{create:{width:2*(r-x),height:2*(b-y),channels:3,background:'#fef9de'}},top:2*y,left:2*x}]
 for(const id in dest){
  if(dest[id][0]!==p)continue
  const from=geometry(...src[id]),to=geometry(...dest[id])
  const input=await sharp(fs.readFileSync(file('sheets/'+(src[id][0]+9)+'.jpg'))).extract(from).resize(to.width,to.height,{fit:'fill'}).png().toBuffer()
  layers.push({input,left:to.left,top:to.top})
 }
 fs.writeFileSync(file('frames/'+p+'.webp'),await canvas.composite(layers).webp({quality:96}).toBuffer())
}
console.log('Repositioned banners on',changed.size,'pages')
