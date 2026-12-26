import {begin} from './view.mjs'
import {readFileSync,mkdirSync,writeFileSync} from 'node:fs'
const root=process.argv[2]||'.work/survey'
const views=process.argv.slice(3)
const names=views.length?views:['body','close','reverse','stance']
const roster=JSON.parse(readFileSync('src/racers.json','utf8')).sort((a,b)=>a.no-b.no)
mkdirSync(root,{recursive:true})
const {browser,page,errors,warnings,nav,click,gpu,first}=await begin(1100,760)
const sample=[]
try {
 await nav('roster')
 await page.waitForFunction(()=>!document.querySelector('#studio-tools').classList.contains('loading'))
 await page.evaluate(()=>document.fonts.ready)
 const draw=async ()=>{
  await page.waitForFunction(()=>!document.querySelector('#studio-tools').classList.contains('loading'))
  await page.evaluate(()=>new Promise(cb=>requestAnimationFrame(()=>requestAnimationFrame(()=>cb()))))
 }
 const canvas=await page.locator('#field').boundingBox()
 const snap=async (tag,no,w,h,top=0)=>{
   const x=canvas.x+canvas.width/2-w/2
   await page.screenshot({path:root+'/'+tag+no+'.png',clip:{x,y:canvas.y+top,width:w,height:h}})
 }
 for(const r of roster){
   await click('[data-pick="'+r.id+'"]')
   await draw()
   const title=await page.locator('#profile h2').textContent()
   if(title!==r.ru)throw Error(title+' != '+r.ru)
   const photo=await page.locator('.print-card img').evaluate(async img=>{await img.decode();return [img.naturalWidth,img.naturalHeight]})
   if(names.includes('body'))await snap('body',r.no,398,614)
   if(names.includes('side')){
      const x=canvas.x+canvas.width/2,y=canvas.y+canvas.height*.49
      await page.mouse.move(x,y)
      await page.mouse.down()
      await page.mouse.move(x+118,y+3,{steps:5})
      await page.mouse.up()
      await page.waitForTimeout(540)
      await snap('side',r.no,398,614)
      await click('[data-act=home]')
   }
   if(names.includes('reverse')){
      const x=canvas.x+canvas.width/2,y=canvas.y+canvas.height*.49
      await page.mouse.move(x,y)
      await page.mouse.down()
      await page.mouse.move(x-306,y+4,{steps:7})
      await page.mouse.up()
      await page.waitForTimeout(510)
      await snap('reverse',r.no,398,614)
      await click('[data-act=home]')
   }
   if(names.includes('close')){
      await click('[data-act=face]')
      await draw()
      await snap('close',r.no,478,508)
      await click('[data-act=home]')
   }
   if(names.includes('stance')){
      await click('[data-pose="2"]')
      await draw()
      await snap('stance',r.no,398,614)
   }
   sample.push({id:r.id,no:r.no,title,photo})
   if(r.no%5===0)console.log(r.no,title)
 }
 writeFileSync(root+'/survey.json',JSON.stringify({gpu,first,sample,errors,warnings},null,2))
 if(errors.length)throw Error(errors.join('\n'))
}finally{await browser.close()}
