import { NextRequest } from 'next/server'

const sources = {
  muyassar: 'tafsirs/16',
  saheeh: 'translations/20',
  haleem: 'translations/85',
  pickthall: 'translations/19',
}
let reset = 0
let count = 0
export async function GET(req: NextRequest) {
  const {hostname, searchParams} = req.nextUrl
  if(!['localhost','127.0.0.1','[::1]'].includes(hostname))return new Response(null,{status:403})
  const key = searchParams.get('ayah') ?? ''
  const book = searchParams.get('book') ?? ''
  if(!Object.hasOwn(sources,book) || !/^[1-9]\d{0,2}:[1-9]\d{0,2}$/.test(key))return new Response(null,{status:400})
  if(Date.now()>reset){reset=Date.now()+60000;count=0}
  if(++count>100)return new Response(null,{status:429})
  const resource=sources[book as keyof typeof sources]
  try {
    const res=await fetch('https://api.quran.com/api/v4/'+resource+'/by_ayah/'+key,
      {cache:'no-store',signal:AbortSignal.timeout(10000)})
    if(!res.ok)throw Error()
    const data=await res.json()
    const item=book==='muyassar'?data.tafsir:data.translations?.[0]
    const keys=Object.keys(item?.verses??{})
    if(!item?.text || typeof item.text!=='string'||String(item.resource_id)!==resource.split('/')[1]||
      (book==='muyassar'&&!keys.includes(key)))throw Error()
    return Response.json({text:item.text,keys},{headers:{'Cache-Control':'no-store'}})
  }catch{return new Response(null,{status:502})}
}
