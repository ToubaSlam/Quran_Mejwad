import { chromium } from 'playwright'
import assert from 'node:assert/strict'
;(async()=>{
 const browser=await chromium.launch({channel:'msedge'})
 try{
 const p=await browser.newPage()
 await p.goto('http://127.0.0.1:3048/book/ala.html')
 await p.waitForSelector('.piece',{timeout:5000})
 const result=await p.evaluate(()=>{
 const keys=new Set()
 const container=main.parentNode
 const next=main.nextSibling
 main.remove()
 let mismatches=0
 const opening=data.pages[0][0][1].split('<span class=end>')[0].replace(/<[^>]*>/g,'').trim()
 let openings=0
 for(let i=1;i<=604;i++){
 show(i)
 for(const phrase of main.querySelectorAll('.basmala')){
 openings++
 if(i===187||phrase.textContent.trim()!==opening)mismatches++
 }
 for(const el of main.querySelectorAll('.ayah')){
 const [s,v]=el.dataset.key.split(':')
 const raw=data.pages[i-1].find(x=>x[0]===el.dataset.key)[1]
 if(raw.replace(/<[^>]*>/g,'')!==el.textContent||!el.querySelector('.end'))mismatches++
 keys.add(s+':'+v)
 }
 }
 container.insertBefore(main,next)
 show(591)
 return [keys.size,mismatches,openings]
 })
 console.log(result)
 assert.deepEqual(result,[6236,0,113])
 await p.locator('[data-key="87:1"] .piece').first().click()
 await p.click('#listen')
 await p.waitForFunction(()=>document.querySelector('audio').currentTime>0,null,{timeout:8000})
 await p.click('#close')
 await p.setViewportSize({width:390,height:844})
 await p.selectOption('select','1')
 assert.equal(await p.locator('.ayah').count(),7)
 await p.click('#next')
 assert.equal(await p.inputValue('input'),'2')
 console.log('Audio, selection and mobile navigation passed')
 }finally{await browser.close()}
})()
