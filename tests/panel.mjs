import assert from 'node:assert/strict'
import {chromium} from 'playwright'
const b=await chromium.launch({channel:'msedge'})
try{
 const p=await b.newPage({viewport:{width:1280,height:844}})
 p.setDefaultTimeout(15000)
 await p.goto('http://127.0.0.1:3048/book/index.html?ayah=2:6&study=ex')
 for(const [width,n,mode] of [[1280,3,'ex'],[1280,4,'ex'],[1280,4,'tr'],[390,4,'tr'],[390,3,'tr']]){
  await p.setViewportSize({width,height:844})
  if(await p.inputValue('input')!==String(n))await p.click(n===4?'#next':'#prev')
  if(await p.getAttribute('#'+mode,'aria-pressed')!=='true')await p.click('#'+mode)
  await p.waitForFunction(()=>document.querySelector('#passage').textContent.length>20&&!document.querySelector('#passage').textContent.includes('Quran.com'))
  await p.waitForTimeout(200)
  const page=await p.locator('section').boundingBox(),panel=await p.locator('#study').boundingBox()
  assert(width<760?panel.y>=page.y+page.height-1:n%2?panel.x+panel.width<=page.x+1:panel.x>=page.x+page.width-1)
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width)
  console.log(width,n,mode,'passed')
  await p.screenshot({path:'private/panel-'+width+'-'+n+'-'+mode+'.png'})
  if(width===1280){
   await p.click('#plus')
   assert((await p.locator('section').boundingBox()).width>page.width)
   assert.equal((await p.locator('#study').boundingBox()).width,panel.width)
   await p.click('#reset')
  }
 }
 await p.click('#hideStudy')
 assert(await p.isHidden('#study'))
}finally{await b.close()}
