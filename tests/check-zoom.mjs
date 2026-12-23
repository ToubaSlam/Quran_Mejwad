import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'msedge'})
try{
 const p=await browser.newPage()
 await p.goto('http://127.0.0.1:3048/book/ala.html')
 await p.waitForSelector('.end')
 assert.equal(await p.locator('section').count(),1)
 assert.equal(await p.locator('#mode').count(),0)
 await p.click('#next')
 assert.equal(await p.inputValue('input'),'592')
 await p.click('#prev')
 assert.equal(await p.inputValue('input'),'591')
 for(const [width,height] of [[1296,990],[390,844],[844,390]]){
  await p.setViewportSize({width,height})
  if(width<=760)await p.click('#preferences')
  for(const n of [591,22]){
   await p.evaluate(n=>show(n),n)
   for(const button of ['reset','plus','plus','reset']){
    await p.click('#'+button)
    await p.waitForTimeout(120)
    const state=await p.evaluate(()=>{
     const v=document.querySelector('#viewer')
     return [v.scrollHeight-v.clientHeight,v.scrollWidth-v.clientWidth,
      [...document.querySelectorAll('.end')].every(e=>{
       const r=e.getBoundingClientRect()
       return r.width>0&&Math.abs(r.width-r.height)<.1
      })]
    })
    assert(state[2])
    if(button==='reset')assert.deepEqual(state,[0,0,true])
    else assert(state[0]>0||state[1]>0)
   }
  }
  if(width<=760)await p.keyboard.press('Escape')
  console.log(width,height,'passed')
 }
}finally{await browser.close()}
