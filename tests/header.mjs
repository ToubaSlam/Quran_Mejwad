import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'msedge'})
try{
 const p=await browser.newPage()
 p.setDefaultTimeout(5000)
 await p.goto('http://127.0.0.1:3048/book/ala.html?reciter=radio')
 await p.waitForSelector('.piece')
 for(const width of [992,390,320]){
  await p.setViewportSize({width,height:844})
  await p.waitForTimeout(180)
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width)
  assert.equal(await p.evaluate(()=>document.querySelector('nav').offsetHeight),46)
  await p.click('#preferences')
  await p.selectOption('#theme','night')
  await p.selectOption('#theme','paper')
  await p.keyboard.press('Escape')
  await p.click('#focus')
  assert(await p.isHidden('nav'))
  assert.equal(await p.locator('#viewer').evaluate(el=>el.clientHeight),844)
  await p.click('#restore')
  await p.selectOption('#surah','87')
  assert.equal(await p.inputValue('input'),'591')
  assert.equal(await p.locator('#surah option:checked').textContent(),await p.evaluate(()=>data.names[86]))
  await p.click('#next')
  assert.equal(await p.inputValue('input'),'592')
  await p.click('#prev')
  console.log(width,'passed')
 }
}finally{await browser.close()}
