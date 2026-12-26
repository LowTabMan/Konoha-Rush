import {chromium} from 'playwright-core'
import {existsSync} from 'node:fs'
export const url=process.env.URL_KONOHA||'http://127.0.0.1:5173'
export async function begin(width=1536,height=864,opts={}){
 const executablePath=[process.env.CHROME,'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome','/usr/bin/chromium'].find(f=>f&&existsSync(f))
 const browser=await chromium.launch({executablePath,headless:true,args:['--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--no-first-run','--disable-background-timer-throttling','--disable-renderer-backgrounding']})
 const page=await browser.newPage({viewport:{width,height},...opts})
 const errors=[],warnings=[]
 page.on('console',msg=>{
  if(msg.type()==='error'){errors.push(msg.text());console.error(msg.text())}
  if(msg.type()==='warning'){warnings.push(msg.text());console.warn(msg.text())}
 })
 page.on('pageerror',msg=>{errors.push(msg.message);console.error(msg.message)})
 page.on('response',resp=>{if(resp.status()>=400)errors.push(resp.url()+' '+resp.status())})
 const ready=async()=>{
  await page.waitForFunction(()=>document.querySelector('#loading')?.hidden===true||document.querySelector('#error')?.hidden===false,{},{timeout:65000})
  const error=await page.locator('#error').textContent()
  if(error)throw Error(error)
 }
 const show=async(tag,ms=175)=>{
  await page.waitForTimeout(ms)
  await page.screenshot({path:'.work/'+tag+'.png',timeout:45000})
 }
 const start=Date.now()
 await page.goto(url,{waitUntil:'domcontentloaded'})
 try{await ready()}catch(e){await show('error');await browser.close();throw e}
 const first=Date.now()-start
 const gpu=await page.evaluate(()=>{
  const gl=document.querySelector('canvas').getContext('webgl2')
  const ext=gl.getExtension('WEBGL_debug_renderer_info')
  return ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'Unknown'
 })
 console.log(JSON.stringify({first,gpu}))
 const click=async selector=>page.locator(selector).first().click({timeout:15000})
 const seek=async time=>page.locator('#scrub').evaluate((el,time)=>{el.value=time;el.dispatchEvent(new Event('input',{bubbles:true}))},time)
 const stop=async()=>await page.evaluate(()=>{if(document.querySelector('#play').getAttribute('aria-label')==='Пауза')document.querySelector('#play').click()})
 const nav=async k=>click('nav [data-nav='+k+']')
 return {browser,page,errors,warnings,ready,show,click,seek,nav,stop,gpu,first}
}
if(process.argv[1]?.replaceAll('\\','/').endsWith('/view.mjs')){
 const {browser,page,show,nav,click,ready,seek}=await begin(+process.argv[2]||1536,+process.argv[3]||864)
 try{
 for(const step of process.argv.slice(4)){
   if(step.startsWith('@'))await nav(step.slice(1))
   else if(step.startsWith('+'))await click(step.slice(1))
   else if(step.startsWith('~'))await page.waitForTimeout(+step.slice(1))
   else if(step.startsWith('='))await seek(+step.slice(1))
   else if(step.startsWith('%'))await page.keyboard.press(step.slice(1))
   else if(step.startsWith('!'))await page.evaluate(step.slice(1))
   else{await ready();await show(step);console.log(step)}
 }
 }finally{await browser.close()}
}
