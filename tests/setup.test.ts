import {expect,test} from 'vitest'
import {readFileSync} from 'node:fs'
import audit from '../docs/audit.json'
test('inspection baseline',()=>{
 expect([audit.pages,audit.surahs]).toEqual([685,114])
 expect(audit.missing).toEqual([117,180])
})
test('public release is blocked',async()=>{
 const path='../release.mjs'
 const {assertPrivate}=await import(path)
 expect(()=>assertPrivate('public')).toThrow(/permissions/)
 expect(()=>assertPrivate('private')).not.toThrow()
 expect(readFileSync('next.config.mjs','utf8')).toContain('assertPrivate(process.env.NEXT_PUBLIC_RELEASE)')
})
