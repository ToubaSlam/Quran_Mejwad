import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'msedge'})
try{
 const p=await browser.newPage()
 p.setDefaultTimeout(12000)
 const loaded=()=>p.waitForFunction(()=>document.querySelector('#passage').textContent.length>10 && !document.querySelector('#passage').textContent.includes('…') && !document.querySelector('#passage').textContent.includes('Quran.com'))
 for(const width of [1280,390]){
  await p.setViewportSize({width,height:844})
  await p.goto('http://127.0.0.1:3048/book/index.html?ayah=2:6')
  await p.waitForSelector('footer')
  assert.equal(await p.locator('.selected').getAttribute('data-key'),'2:6')
  await p.click('#ex');await loaded()
  assert.equal(await p.getAttribute('#passage','lang'),'ar')
  await p.click('#tr');await loaded()
  assert.equal(await p.getAttribute('#passage','lang'),'en')
  for(const id of ['haleem','pickthall']){
   await p.selectOption('#book',id);await loaded()
  }
  await p.click('#listen')
  await p.waitForFunction(()=>document.querySelector('audio').currentTime>0)
  await p.click('#close')
  assert(await p.isHidden('footer'))
  console.log(width,'passed')
 }
}finally{await browser.close()}
