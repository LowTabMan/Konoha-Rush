/** Static loopback player with MP4 seeking. Only the Vite snapshot and named public
 * asset folders are served. No package install, third-party CDN or Blender process. */
import {createServer} from 'node:http'
import {createReadStream} from 'node:fs'
import {readdir,readFile,stat} from 'node:fs/promises'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawn} from 'node:child_process'
import {pipeline} from 'node:stream'

const app=fileURLToPath(new URL('../',import.meta.url))
const player=path.join(app,'offline'),data=path.join(app,'public')
const argv=process.argv.slice(2)
const option=argv.indexOf('--port')
const first=option===-1?5188:Number(argv[option+1])
if(!Number.isInteger(first)||first<1024||first>65520)throw Error('Use a port between 1024 and 65520.')
const formats={
  '.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8',
  '.html':'text/html; charset=utf-8','.glb':'model/gltf-binary','.mp4':'video/mp4',
  '.woff2':'font/woff2','.jpg':'image/jpeg','.svg':'image/svg+xml','.png':'image/png'
}
const routes=new Map()
const put=(dir,key)=>{
  if(!Object.hasOwn(formats,path.extname(key)))return
  const file=path.resolve(dir,key)
  if(!file.startsWith(dir+path.sep))throw Error('Invalid asset')
  routes.set('/'+key,file)
}
let files
try{files=JSON.parse(await readFile(path.join(player,'files.json'),'utf8'))}
catch{console.error('Run npm install && npm run build to compile the offline player.');process.exit(1)}
for(const file of files)if(file==='index.html'||/^assets\/[\w.-]+$/.test(file))put(player,file)
for(const dir of ['models','models/characters','concepts','prints','videos']){
  for(const entry of await readdir(path.join(data,dir),{withFileTypes:true})){
    if(entry.isFile())put(data,dir+'/'+entry.name)
  }
}
put(data,'leaf.svg')
routes.set('/',routes.get('/index.html'))
let port=first
const host='127.0.0.1'
async function serve(req,res){
  const done=code=>{res.writeHead(code);res.end()}
  if(req.headers.host!==host+':'+port&&req.headers.host!=='localhost:'+port)return done(400)
  if(req.method!=='GET'&&req.method!=='HEAD')return done(405)
  const target=routes.get(req.url.split('?')[0])
  if(!target)return done(404)
  const file=await stat(target)
  const tag='"'+file.size.toString(16)+'-'+Math.trunc(file.mtimeMs).toString(16)+'"'
  res.setHeader('Content-Type',formats[path.extname(target)])
  res.setHeader('X-Content-Type-Options','nosniff')
  res.setHeader('Cross-Origin-Resource-Policy','same-origin')
  res.setHeader('Accept-Ranges','bytes')
  res.setHeader('ETag',tag)
  res.setHeader('Cache-Control','no-cache')
  if(req.headers['if-none-match']===tag&&!req.headers.range)return done(304)
  let start=0,end=file.size-1,status=200
  if(req.headers.range){
    const bounds=/^bytes=(\d*)-(\d*)$/.exec(req.headers.range)
    if(bounds&&(bounds[1]||bounds[2])){
      if(bounds[1]){
        start=Number(bounds[1])
        if(bounds[2])end=Math.min(end,Number(bounds[2]))
      }else start=Math.max(0,file.size-Number(bounds[2]))
      if(start>end||start>=file.size){
        res.setHeader('Content-Range','bytes */'+file.size)
        return done(416)
      }
      status=206
      res.setHeader('Content-Range','bytes '+start+'-'+end+'/'+file.size)
    }
  }
  res.setHeader('Content-Length',end-start+1)
  if(req.method==='HEAD')return done(status)
  res.writeHead(status)
  pipeline(createReadStream(target,{start,end}),res,err=>{if(err&&!res.destroyed)res.destroy()})
}
const server=createServer((req,res)=>{serve(req,res).catch(()=>{
  if(!res.headersSent)res.writeHead(404)
  res.end()
})})
server.on('error',error=>{
  if(error.code==='EADDRINUSE'&&option<0&&port<first+10){server.listen(++port,host);return}
  console.error(error.message)
  process.exitCode=1
})
server.on('listening',()=>{
  const address='http://'+host+':'+port+'/'
  console.log('Konoha Rush   '+address+'   (Ctrl+C to stop)')
  if(argv.includes('--open')){
    const name=process.platform==='win32'?'explorer.exe':process.platform==='darwin'?'open':'xdg-open'
    const child=spawn(name,[address],{detached:true,windowsHide:true,stdio:'ignore'})
    child.on('error',()=>console.log('Open the link in your browser.'))
    child.unref()
  }
})
server.listen(port,host)
