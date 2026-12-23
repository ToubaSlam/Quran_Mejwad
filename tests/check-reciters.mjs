import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'msedge'})
try{
 const p=await b.newPage({viewport:{width:390,height:844}})
 p.setDefaultTimeout(13000)
 p.on('pageerror',console.error)
 await p.goto('http://127.0.0.1:3048/book/index.html?ayah=1:1')
 await p.waitForSelector('.piece')
 for(const id of ['radio','Husary_Muallim_128kbps','Husary_128kbps','Minshawy_Murattal_128kbps','Alafasy_128kbps']){
  await p.click('#preferences')
  await p.selectOption('#reciter',id)
  await p.keyboard.press('Escape')
  await p.click('#playChapter')
  await p.waitForFunction(()=>document.querySelector('audio').currentTime>0)
  const src=await p.locator('audio').evaluate(a=>a.currentSrc)
  assert(src.includes(id==='radio'?'alminshawi.com':id))
  console.log(id,'played')
  if(id==='Husary_128kbps'){
   await p.evaluate(()=>{const a=document.querySelector('audio');a.currentTime=a.duration-.1})
   await p.waitForSelector('[data-key="1:2"].selected .piece')
   await p.waitForFunction(()=>document.querySelector('audio').currentTime>0)
   console.log('advanced')
  }
 }
 await p.reload()
 assert.equal(await p.inputValue('#reciter'),'Alafasy_128kbps')
}finally{await b.close()}
