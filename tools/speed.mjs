import {begin} from './view.mjs'
import {writeFileSync} from 'node:fs'
const width=+process.argv[2]||1536,height=+process.argv[3]||864
const {browser,page,errors,warnings,first,gpu,click,stop,seek,nav,ready}=await begin(width,height)
const stats=[]
try{
  const bench=async (label,ms=3500)=>{
    await page.waitForTimeout(600)
    const result=await page.evaluate(async ({ms,label})=>{
      const list=[]
      const canvas=document.querySelector('#field')
      const mode=()=>document.querySelector('#elapsed').textContent
      const play=()=>document.querySelector('#play').click()
      if(label!=='hero')play()
      const start=performance.now(),before=mode()
      let last
      await new Promise(resolve=>{
        function next(now){
          if(last&&now>last)list.push(now-last)
          last=now
          if(now-start>=ms)resolve()
          else requestAnimationFrame(next)
        }
        requestAnimationFrame(next)
      })
      const seconds=(last-start)/1000,after=mode()
      if(label!=='hero'&&document.querySelector('#play').getAttribute('aria-label')==='Пауза')play()
      list.sort((a,b)=>a-b)
      return {label,seconds,frames:list.length,timeline:[before,after],buffer:[canvas.width,canvas.height],
        fps:Math.round(list.length/seconds*10)/10,medianMs:+list[list.length>>1].toFixed(2),p95Ms:+list[Math.floor(list.length*.95)].toFixed(2),longestMs:+list.at(-1).toFixed(2),over50ms:list.filter(n=>n>50).length}
    },{ms,label})
    console.log(JSON.stringify(result))
    stats.push(result)
  }
  await bench('qualifier',+process.argv[4]||6700)
  if(process.argv[4]){await browser.close();process.exit(0)}
  await nav('bracket')
  await click('[data-act=simulate]')
  await ready();await stop();await nav('bracket');await click('[data-heat="6"]')
  await ready();await stop()
  await seek(0);await bench('semi',10600)
  await nav('roster')
  await click('[data-pose="0"]')
  await bench('hero')
  writeFileSync('qa/performance.json',JSON.stringify({platform:'Chrome headless',viewport:[width,height],first,gpu,stats,errors,warnings},null,2))
}finally{await browser.close()}
