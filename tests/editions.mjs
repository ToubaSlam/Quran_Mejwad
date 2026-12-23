import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'msedge'})
try{
 const p=await b.newPage({viewport:{width:390,height:844}})
 p.setDefaultTimeout(8000)
 await p.goto('http://127.0.0.1:3048/book/index.html?ayah=87:1')
 await p.waitForSelector('.selected .piece')
 await p.click('#preferences')
 await p.click('#plus')
 const styles=()=>p.evaluate(()=>[...document.querySelectorAll('.ayah .piece span')].map(e=>[e.textContent,e.className,getComputedStyle(e).color]))
 const expected=await styles()
 await p.selectOption('#edition','madinah')
 assert.deepEqual(await styles(),expected)
 assert.equal(await p.inputValue('input'),'591')
 assert.equal(await p.locator('.selected').getAttribute('data-key'),'87:1')
 assert.equal(await p.locator('#reset').textContent(),'110%')
 await p.click('#reset')
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390)
 await p.goto('http://127.0.0.1:3048/book/index.html')
 await p.waitForSelector('.madinah .piece')
 const check=await p.evaluate(()=>{
 const errors=[]
 let count=0,titles=0
 const parent=main.parentElement
 main.remove()
 for(let n=1;n<=604;n++){
  show(n)
  const rows=data.pages[n-1]
  for(const [i,el] of [...main.querySelectorAll('.ayah')].entries()){
   if(el.textContent!==rows[i][1].replace(/<[^>]*>/g,'')||el.dataset.key!==rows[i][0])errors.push(n)
   count++
  }
  titles+=main.querySelectorAll('.mdTitle').length
 }
 parent.append(main)
 return {count,titles,errors}
 })
 console.log(check)
 assert.deepEqual(check,{count:6236,titles:114,errors:[]})
}finally{await b.close()}
