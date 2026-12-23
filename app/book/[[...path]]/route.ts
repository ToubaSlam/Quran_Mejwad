import {readFile} from 'node:fs/promises'
import {join} from 'node:path'

export async function GET(request: Request) {
  const url = new URL(request.url)
  if (!['localhost','127.0.0.1','[::1]'].includes(url.hostname)) return new Response(null,{status:403})
  if(url.pathname==='/book') return Response.redirect(new URL('/book/index.html',url))
  const file=url.pathname.slice(6)
  if(!/^(index\.html|ala\.html|text\.js|frames\/[1-9]\d{0,2}\.webp)$/.test(file)) return new Response(null,{status:404})
  try {
    const data=await readFile(join(process.cwd(),'private',file))
    const type=file.endsWith('html')?'text/html; charset=utf-8':file.endsWith('js')?'text/javascript; charset=utf-8':'image/webp'
    return new Response(new Uint8Array(data),{headers:{'Content-Type':type,'Cache-Control':'private, no-store'}})
  } catch {return new Response(null,{status:404})}
}
