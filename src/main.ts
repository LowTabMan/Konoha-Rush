import '@fontsource-variable/manrope'
import '@fontsource-variable/oswald'
import './style.css'
import roster from './racers.json'
import {Tournament,LENGTH,TRACK,positions,cueTime,clamp,number,label,prettyTime,shortTime,type Saved,type Heat,type Racer} from './race'
import {World,cameras} from './world'
import {icon} from './icons'

const $=<T extends HTMLElement=HTMLElement>(s:string)=>document.querySelector<T>(s)!
const all=(s:string)=>Array.from(document.querySelectorAll<HTMLElement>(s))
const app=$('#app')
const modal=$<HTMLDialogElement>('#modal')
const field=$<HTMLCanvasElement>('#field')
const scrub=$<HTMLInputElement>('#scrub')
const loading=$('#loading')
const userKey='konoha-rush.1'
type Page='live'|'bracket'|'roster'|'films'|'podium'
let page:Page='live'
let state:Saved={seed:0,done:[],active:0}
try{
  const saved=JSON.parse(localStorage.getItem(userKey)||'null')
  if(saved&&Number.isInteger(saved.seed)&&Number.isInteger(saved.active)&&Array.isArray(saved.done))state=saved
}catch{/* Private tabs may disable persistent storage. */}
let cup=new Tournament(roster,state.seed,state.done)
let active=cup.heats[state.active]?.lanes.length?state.active:0
let game=cup.heats[active]
let selected=game.lanes[0].id
let time=0,speed=1,playing=false,angle=0
let inspecting=selected,pose=-1,phase=0,turn=false,paired=false
let revision=0,portraitLoading=false,finished=false,resume=false,seeking=false
let dirty=true,rafTime=0
let world:World
let lastStatus='',wide=false,wasPlaying=false
const print=(id:number)=>'/prints/'+roster[id].slug+'.png'
const centres=[[49,10],[47,10],[46,10],[51,10],[49,10],[53,10],[50,10],[51,10],[51,10],[51,10],[50,10],[46,10],[48,10],[49,10],[50,10],[48,13],[51,10],[51,10],[47,10],[48,10],[46,10],[48,11],[53,10],[50,10],[49,10],[51,10],[50,10],[49,10],[50,10],[48,10]]
function face(id:number,size=''){
  const [x,y]=centres[roster[id].no-1]
  return `<span class="avatar ${size}"><img style="transform:translate(-${x}%,-${y}%)" src="${print(id)}" alt="" draggable="false"></span>`
}
const first=(id:number)=>({13:'Рок Ли',17:'Майто Гай',25:'Киллер Би',26:'Райкаге',18:'Пейн'} as Record<number,string>)[roster[id].no]??roster[id].ru.split(' ')[0]
const printOrder=roster.slice().sort((a,b)=>a.no-b.no)
const save=()=>{try{localStorage.setItem(userKey,JSON.stringify(cup.snapshot(active)))}catch{/* optional */}}
function fault(e:unknown) {
  console.error(e)
  loading.hidden=true
  $('#error').hidden=false
  $('#error').innerHTML=`<h2>Сцена недоступна</h2><p></p><button class="primary" data-act="reload">Повторить</button>`
  $('#error p').textContent=e instanceof Error?e.message:String(e)
}
function decorate(){
  all('[data-icon]').forEach(n=>{n.innerHTML=icon(n.dataset.icon!)})
  $('#speed').innerHTML=[.25,.5,1,2].map(n=>`<button data-speed="${n}" class="${n===1?'selected':''}">${n}×</button>`).join('')
  $('#cameras').innerHTML=cameras.map(({name,en},i)=>`<button data-cam="${i}" title="${en}"><small>${i+1}</small>${name}${icon('check')}</button>`).join('')
  $('#markers').innerHTML=[[2.12,'Прыжок'],[5,'Отрыв'],[6.33,'Толчок от ствола'],[7.7,'Приземление'],[9,'Опора на руку'],[11.16,'Рывок'],[13.1,'Финиш']].map(([s,title])=>`<button aria-label="${title}" style="left:${Number(s)/LENGTH*100}%" data-scrub="${s}"></button>`).join('')
}
function changePage(to:Page){
  if(to!=='roster'&&paired)compare(false)
  page=to
  dirty=true
  app.dataset.page=to
  app.classList.remove('clean')
  if(to!=='films'){$<HTMLVideoElement>('#films video')?.pause();$('#films').innerHTML=''}
  all('#viewer > section').forEach(el=>el.hidden=el.id!==(to==='live'?'race':to))
  all('nav button').forEach(el=>el.classList.toggle('selected',el.dataset.nav===(to==='podium'?'bracket':to)))
  if(to!=='live'){setPlay(false);closeCam()}
}
function setPlay(value:boolean){
  playing=value
  const p=$('#play')
  p.innerHTML=icon(playing?'pause':finished?'replay':'play')
  p.setAttribute('aria-label',playing?'Пауза':finished?'Повторить':'Старт')
  p.title=p.getAttribute('aria-label')+' · Пробел'
}
function placeCues(){
  for(const button of all('#markers button')){
    const target=cueTime(game,angle,selected,Number(button.dataset.scrub))
    button.dataset.clock=String(target)
    button.style.left=100*target/LENGTH+'%'
    button.dataset.hint=button.getAttribute('aria-label')+'  ·  '+shortTime(target)+' с'
  }
}
function selectCamera(k:number){
  angle=k;world.camera(k);dirty=true;wide=false
  placeCues()
  if(rows.size===game.lanes.length&&game.lanes.every(v=>rows.has(v.id)))updateHUD()
  $('#race').classList.remove('wide')
  $('#hint span').textContent='Вся трасса'
  $('#switch span').textContent=cameras[k].name
  $('#switch').title=cameras[k].en
  $('#hint').hidden=k!==4
  field.style.cursor=k===4?'grab':''
  all('[data-cam]').forEach(b=>b.classList.toggle('selected',Number(b.dataset.cam)===k))
  closeCam()
}
function closeCam(){
  $('#cameras').hidden=true
  $('#switch').setAttribute('aria-expanded','false')
}
function prepareHUD(){
  const q=active<6
  $('#heat-type').textContent='Лес Конохи  /  64 м'
  $('#heat').innerHTML=active===8?'Гранд-финал':`${q?'Забег':'Полуфинал'} <em>${number(q?active+1:active-5)}</em><small> / ${q?'06':'02'}</small>`
  $('#detail').textContent=active===8?'Победитель становится чемпионом':(q?'Отбор':'Плей-офф')+'  ·  Дальше проходят двое'
  $('#leaders').style.setProperty('--lanes',String(game.lanes.length))
  $('#leaders').innerHTML=game.lanes.map(({id})=>`<button class="rank" data-follow="${id}" title="Следить за ${roster[id].ru}"><strong></strong>${face(id)}<span class="who"><b>${first(id)}</b><span><i></i></span></span><small></small>${icon('bolt')}</button>`).join('')
  rows=new Map(game.lanes.map(({id})=>{
    const row=$(`[data-follow="${id}"]`)
    return [id,{row,n:row.querySelector('strong')!,text:row.querySelector('small')!,line:row.querySelector('i')!}]
  }))
  $('#next').hidden=active===8&&!finished
  $('#next span').textContent=active===8?'Пьедестал':'Далее'
  lastStatus='';$('#status').innerHTML=''
  updateHUD()
}
let rows=new Map<number,{row:HTMLElement,n:HTMLElement,text:HTMLElement,line:HTMLElement}>()
function updateHUD(){
  const order=positions(game,time)
  const focus=angle===1?order[0].id:angle===0?time>12.54?game.lanes.reduce((a,b)=>a.finish<b.finish?a:b).id:game.lanes[0].id:selected
  order.forEach((v,i)=>{
    const el=rows.get(v.id)!
    el.row.style.setProperty('--rank',String(i))
    el.row.classList.toggle('focus',focus===v.id)
    el.row.classList.toggle('burst',v.boost&&!v.finished)
    el.n.textContent=String(i+1)
    el.line.style.width=(100*v.distance/TRACK)+'%'
    el.text.textContent=v.finished?shortTime(v.finish)+' с':time<.01?'—':i===0?Math.floor(v.distance)+' м':'−'+v.gap.toFixed(1).replace('.',',')
    el.row.setAttribute('aria-pressed',String(focus===v.id))
  })
  const stamp=prettyTime(time)
  if($('#elapsed').textContent!==stamp)$('#elapsed').textContent=stamp
  scrub.value=String(time)
  scrub.style.setProperty('--pct',(time/LENGTH*100)+'%')
  const s=finished?(active===8?'final':'done'):''
  if(lastStatus!==s){
    lastStatus=s
    $('#status').innerHTML=!finished?'':`<div class="result glass"><span class="kicker">${active===8?'Чемпион турнира':'В следующий раунд'}</span><b>${game.results.slice(0,active===8?1:2).map(p=>first(p.id)).join(' · ')}</b><button class="primary" data-act="advance">${active===8?'К пьедесталу':'Продолжить'} ${icon('right')}</button></div>`
    $('#next').hidden=active===8&&!finished
  }
}
function goTo(t:number){
  time=clamp(t,0,LENGTH)
  const reach=time>=LENGTH-.00001
  if(reach){
    cup.complete(active);save();finished=true;setPlay(false)
  }else if(finished){finished=false;setPlay(false)}
  dirty=true;updateHUD()
}
function toggle(){
  if(!loading.hidden||page!=='live')return
  if(finished)goTo(0)
  setPlay(!playing);dirty=true
}
async function loadRace(which:number,auto=false){
  if(!cup.heats[which]?.lanes.length)return
  const key=++revision
  changePage('live')
  world.race();setPlay(false)
  active=which;game=cup.heats[active];time=0;finished=false;selected=game.lanes[0].id
  save();selectCamera(angle);prepareHUD()
  loading.hidden=false
  $('#loading span').textContent='Подготовка забега'
  $('#loading i').style.width='4%'
  const ok=await world.loadHeat(game,(n,max)=>{
    $('#loading span').textContent=`Трасса и герои · ${n} / ${max}`
    $('#loading i').style.width=100*n/max+'%'
  })
  if(!ok||key!==revision)return
  if(page==='live'){world.draw(0,selected,0,-1,false);setPlay(auto)}
  loading.hidden=true;dirty=true
}
function heatCard(h:Heat){
  const closed=!h.lanes.length
  const leading=h.done?h.results:h.lanes
  return `<button data-heat="${h.index}" class="heat-card ${h.done?'done':''} ${active===h.index?'current':''}" ${closed?'disabled':''}>
    <span class="heat-label">${h.index<6?'Забег '+number(h.index+1):label(h.index)}<small>${h.done?'Завершён':closed?'Ожидание':active===h.index?'Текущий':'Смотреть'} ${icon(h.done?'check':closed?'tree':'play')}</small></span>
    <div class="heatrunners">${closed?`<span>${h.index===8?'Лучшие из полуфиналов':h.index===6?'Из забегов 01 – 03':'Из забегов 04 – 06'}</span>`:leading.map((e,j)=>`<span title="${roster[e.id].ru}" class="${h.done&&j<(h.index===8?1:2)?'qualified':''}">${face(e.id)}<small>${first(e.id)}</small></span>`).join('')}</div>
    </button>`
}
function bracket(){
  changePage('bracket')
  const top=cup.heats[8].results[0]
  $('#bracket').innerHTML=`<div class="sheet">
    <div class="sheet-head"><div><div class="kicker"><i></i>Турнир шиноби · ${cup.heats.filter(h=>h.done).length} / 9</div><h2>Турнирная сетка</h2></div>
      <div class="actions"><button class="outline" data-act="shuffle">${icon('shuffle')}Жеребьёвка</button>
      <button class="primary" data-act="${top?'podium':'simulate'}">${icon(top?'cup':'forward')}${top?'Пьедестал':cup.heats[8].lanes.length?'Смотреть финал':'Сразу к финалу'}</button>
      <button class="icon" data-nav="live" aria-label="Закрыть">${icon('close')}</button></div></div>
    <div class="grid-bracket">
    <div class="qualifiers"><h3>Отбор <small>30 → 12</small></h3><div>${cup.heats.slice(0,6).map(heatCard).join('')}</div></div>
    <div class="semis"><h3>Полуфиналы <small>12 → 4</small></h3><div>${cup.heats.slice(6,8).map(heatCard).join('')}</div></div>
    <div class="final"><h3>Гранд-финал <small>4 → 1</small></h3><div>${heatCard(cup.heats[8])}
    <article class="champion ${top?'gold':''}">${top?face(top.id):icon('cup')}<div><small>Чемпион</small><b>${top?roster[top.id].ru:'Ещё не определён'}</b></div></article></div></div>
    </div><div class="bracket-foot"><span>В следующий раунд выходят два лучших шиноби каждого забега.</span><span>Посев <b>#${cup.seed.toString().padStart(4,'0')}</b></span></div></div>`
}
function shuffle(){
  modal.innerHTML=`<button data-act="close" class="icon dismiss" aria-label="Закрыть">${icon('close')}</button><h2>Жеребьёвка</h2><p>Новый посев перемешает 30 героев и начнёт турнир заново. По тому же номеру можно восстановить составы и результаты.</p>
    <form id="seed-form"><label>Номер посева <input required id="seed" inputmode="numeric" min="0" max="999999" type="number" value="${1+Math.floor(Math.random()*999999)}"></label><button class="primary" type="submit">Начать турнир</button></form>`
  modal.showModal()
  $('#seed-form').onsubmit=event=>{
    event.preventDefault()
    const seed=Number($<HTMLInputElement>('#seed').value)
    cup=new Tournament(roster,seed)
    active=0;selected=cup.slots[0];game=cup.heats[0];time=0;finished=false
    save();modal.close()
    void loadRace(0).then(()=>bracket()).catch(fault)
  }
}
function fillList(){
  const needle=$<HTMLInputElement>('#filter').value.toLowerCase().trim().replaceAll('ё','е')
  const matches=printOrder.filter(h=>(h.name+' '+h.ru+' '+h.full+' '+number(h.no)).toLowerCase().replaceAll('ё','е').includes(needle))
  $('#people').innerHTML=matches.map(h=>`<button data-pick="${h.id}" class="${h.id===inspecting?'selected':''}">${face(h.id)}<span>${h.ru}</span><small>${number(h.no)}</small></button>`).join('')||'<p class="empty">Ничего не найдено</p>'
}
function compare(enabled:boolean){
  paired=enabled
  app.classList.toggle('paired',paired)
  const button=$('[data-act="compare"]')
  button.classList.toggle('selected',paired)
  button.setAttribute('aria-pressed',String(paired))
  button.title=paired?'Скрыть рисунок · B':'Сравнить с рисунком · B'
  button.setAttribute('aria-label',button.title)
  $('button[data-act="compare"] span').textContent=paired?'К герою':'Сравнить'
  if(page==='roster'){
    turn=false
    $('[data-act="turn"]').classList.remove('selected')
    setPose(-1)
    world.homePortrait(enabled)
  }
  dirty=true
}
function movePortrait(direction:number){
  const shown=all('#people button')
  if(!shown.length)return
  const i=shown.findIndex(b=>Number(b.dataset.pick)===inspecting)
  const next=shown[i<0?0:(i+direction+shown.length)%shown.length]
  next.scrollIntoView({block:'nearest',inline:'nearest'})
  void choose(Number(next.dataset.pick)).catch(fault)
}
function profile(h:Racer){
  $('#compare-header strong').textContent=h.ru
  const kind=({standard:'Универсал',agile:'Лёгкий',heavy:'Силовой'} as Record<string,string>)[h.build]
  $('#profile').innerHTML=`<div class="kicker"><i></i>${kind} · № ${number(h.no)}</div><h2>${h.ru}</h2><p>${h.full}</p>
    <div id="stats">${[['Скорость',h.pace],['Рывок',h.burst],['Контроль',h.control]].map(([label,n])=>`<div>${label}<b>${n}</b><span><i style="width:${n}%"></i></span></div>`).join('')}</div>
    <button class="print-card" data-act="print" title="Открыть исходный рисунок"><img src="${print(h.id)}" alt="Исходный рисунок ${h.ru}"><span>Референс ${icon('expand')}</span></button>
    <button data-join="${h.id}" class="primary">К забегу ${number(Math.floor(cup.slots.indexOf(h.id)/5)+1)} ${icon('right')}</button>`
}
async function choose(id:number){
  inspecting=id;portraitLoading=true
  turn=false;pose=-1;phase=0
  setPose(-1)
  $('[data-act="turn"]').classList.remove('selected')
  all('[data-pick]').forEach(n=>n.classList.toggle('selected',Number(n.dataset.pick)===id))
  profile(roster[id])
  $('#studio-tools').classList.add('loading')
  const switched=await world.inspectRacer(id)
  if(!switched||page!=='roster')return
  $('#studio-tools').classList.remove('loading')
  portraitLoading=false;dirty=true
}
function setPose(mode:number){
  pose=mode;phase=0;dirty=true
  all('[data-pose]').forEach(n=>n.classList.toggle('selected',Number(n.dataset.pose)===pose))
}
function catalogue(){
  changePage('roster')
  field.style.cursor='grab'
  $<HTMLInputElement>('#filter').value=''
  inspecting=selected
  fillList()
  void choose(inspecting).catch(fault)
  $(`[data-pick="${inspecting}"]`)?.scrollIntoView({block:'nearest'})
}
function films(which=0){
  changePage('films')
  const available=[['Финальная гонка','tournament_final_showcase','00:14','Четыре финалиста, от стартовой площадки до ворот Конохи.'],['Проверка контактов','contact_side_check','00:06','Синхронно в трёх дорожках — Наруто, Мадара и Райкаге.']]
  const a=available[which]
  $('#films').innerHTML=`<div class="sheet cinema">
    <div class="sheet-head"><div><div class="kicker"><i></i>Blender · 1080p · 60 FPS</div><h2>Видео</h2></div><button class="icon" data-nav="live" aria-label="Закрыть">${icon('close')}</button></div>
    <div class="film-layout"><video preload="auto" controls playsinline poster="/videos/${a[1]}.jpg" src="/videos/${a[1]}.mp4" aria-label="${a[0]}"></video>
    <div class="playlist">${available.map(([name,file,duration,copy],i)=>`<button data-film="${i}" class="${i===which?'selected':''}"><span>${icon('film')} ${duration}</span><b>${name}</b><p>${copy}</p></button>`).join('')}</div></div></div>`
}
async function podium(){
  const h=cup.heats[8]
  if(!h.done)return
  changePage('podium')
  const top=h.results[0]
  $('#podium').innerHTML=`<div class="pod-head"><div class="kicker">${icon('cup')} Чемпион турнира</div><h1>${roster[top.id].ru}</h1></div>
   <div class="medals">${[1,0,2].map(i=>`<div class="medal m${i}"><strong>${i+1}</strong><b>${first(h.results[i].id)}</b><small>${shortTime(h.results[i].finish)} с</small></div>`).join('')}</div>
   <div class="actions"><button class="outline" data-heat="8">${icon('replay')}Повтор финала</button><button class="primary" data-act="shuffle">${icon('shuffle')}Новый турнир</button></div>`
  await world.podium(h)
  dirty=true
}
function course(which:number){
  const concepts=[['course','Общий вид'],['wall','Прыжок от ствола']]
  const [key,title]=concepts[which]
  if(!modal.open){wasPlaying=playing;setPlay(false)}
  modal.innerHTML=`<div class="location">
    <div><div class="kicker"><i></i>Концепт-арт трассы</div><h2>Лес Конохи</h2><button class="icon dismiss" data-act="close" aria-label="Закрыть">${icon('close')}</button></div>
    <img alt="Лес Конохи · ${title}" src="/concepts/${key}.png">
    <div class="actions">${concepts.map(([,name],k)=>`<button data-art="${k}" class="${k===which?'selected':''}">${name}</button>`).join('')}
    <button class="primary" data-act="tour">${icon('orbit')} Панорама 3D</button></div></div>`
  if(!modal.open)modal.showModal()
  else $(`[data-art="${which}"]`).focus()
}
function overview(){
  wide=!wide
  $('#race').classList.toggle('wide',wide)
  world.overview(wide)
  $('#hint span').textContent=wide?'За героем':'Вся трасса'
  dirty=true
}
function instructions(){
  modal.innerHTML=`<button data-act="close" aria-label="Закрыть" class="icon dismiss">${icon('close')}</button><div class="kicker"><i></i>Konoha Rush</div><h2>Управление</h2>
  <div class="keys">${[['Пробел','Старт и пауза'],['←  →','Перемотка на полсекунды'],[',  .','Назад или вперёд на кадр'],['1 – 5','Выбрать камеру'],['C','Следующая камера'],['R','Начать забег заново'],['H','Скрыть интерфейс'],['M','Концепт-арт трассы'],['B','Сравнение в галерее героев'],['Esc','Назад к забегу']].map(([k,t])=>`<div>${t}<kbd>${k}</kbd></div>`).join('')}</div><p>Нажмите на имя в таблице, чтобы следовать за героем. Метки на шкале ставят забег на паузу в момент прыжка, толчка или другой ключевой фазы. В режиме орбиты вращайте камеру мышью или пальцем. Колёсико и жест двумя пальцами меняют масштаб.</p>`
  modal.showModal()
}

function navigate(to:Page){
  if(to==='live'){
    changePage('live')
    world.race();selectCamera(angle)
    if(!game.lanes.some(e=>e.id===selected))selected=game.lanes[0].id
    prepareHUD()
    setPlay(false)
  }
  if(to==='bracket')bracket()
  if(to==='roster')catalogue()
  if(to==='films')films()
}
async function advance(play:boolean){
  if(active===8){if(finished)await podium();return}
  if(!game.done){cup.complete(active);save()}
  const next=active+1
  await loadRace(cup.heats[next].lanes.length?next:cup.next(),play)
}
async function clicked(btn:HTMLElement){
  const d=btn.dataset
  if(d.nav)return navigate(d.nav as Page)
  if(d.heat)return loadRace(Number(d.heat),true)
  if(d.follow){selected=Number(d.follow);selectCamera(2);updateHUD();return}
  if(d.cam)return selectCamera(Number(d.cam))
  if(d.speed){
    speed=Number(d.speed)
    all('[data-speed]').forEach(n=>n.classList.toggle('selected',Number(n.dataset.speed)===speed))
    return
  }
  if(d.art)return course(Number(d.art))
  if(d.pick)return choose(Number(d.pick))
  if(d.film)return films(Number(d.film))
  if(d.pose){setPose(Number(d.pose));world.homePortrait();return}
  if(d.scrub){setPlay(false);goTo(Number(d.clock??d.scrub));return}
  if(d.join){
    const id=Number(d.join)
    await loadRace(Math.floor(cup.slots.indexOf(id)/5))
    selected=id;selectCamera(2);updateHUD();return
  }
  switch(d.act){
    case 'course':course(0);break
    case 'tour':modal.close();selectCamera(4);overview();break
    case 'overview':overview();break
    case 'play':toggle();break
    case 'next':await advance(false);break
    case 'advance':await advance(true);break
    case 'restart':goTo(0);setPlay(false);break
    case 'shuffle':shuffle();break
    case 'simulate':cup.simulate();save();await loadRace(8,true);break
    case 'podium':await podium();break
    case 'reload':location.reload();break
    case 'camera':{
      const menu=$('#cameras')
      menu.hidden=!menu.hidden
      btn.setAttribute('aria-expanded',String(!menu.hidden));break
    }
    case 'print':
      modal.innerHTML=`<button data-act="close" class="icon dismiss" aria-label="Закрыть">${icon('close')}</button><img class="full-art" src="${print(inspecting)}" alt="${roster[inspecting].ru}">`
      modal.showModal();break
    case 'compare':compare(!paired);break
    case 'turn':
      turn=!turn;btn.classList.toggle('selected',turn)
      dirty=true;break
    case 'home':
    case 'face':
      turn=false;$('[data-act="turn"]').classList.remove('selected')
      if(d.act==='home')world.homePortrait();else world.facePortrait()
      dirty=true;break
    case 'help':instructions();break
    case 'close':modal.close();break
    case 'fullscreen':
      if(document.fullscreenElement)await document.exitFullscreen()
      else if(document.fullscreenEnabled)await document.documentElement.requestFullscreen().catch(()=>app.classList.toggle('minimal'))
      else app.classList.toggle('minimal')
      dirty=true;break
  }
}
function setupEvents(){
  modal.addEventListener('close',()=>{
    if(wasPlaying&&page==='live'&&!finished)setPlay(true)
    wasPlaying=false
  })
  document.addEventListener('click',ev=>{
    const t=ev.target as HTMLElement
    if(!t.closest('#camera'))closeCam()
    const btn=t.closest<HTMLElement>('button')
    if(btn)void clicked(btn).catch(fault)
    if(t===modal)modal.close()
    if(t===field&&app.classList.contains('clean'))app.classList.remove('clean')
  })
  document.addEventListener('keydown',e=>{
    if(modal.open||e.target instanceof HTMLInputElement&&e.target.type!=='range')return
    if(e.key==='Escape'){
      if(!$('#cameras').hidden)closeCam()
      else if(page==='roster'&&paired)compare(false)
      else if(page!=='live')navigate('live')
      app.classList.remove('clean')
      return
    }
    if(e.altKey||e.ctrlKey||e.metaKey)return
    if(page==='roster'){
      if(e.code==='KeyB')compare(!paired)
      if(['ArrowRight','ArrowLeft','ArrowUp','ArrowDown'].includes(e.code)){
        e.preventDefault()
        movePortrait(e.code==='ArrowRight'||e.code==='ArrowDown'?1:-1)
      }
    }
    if(page!=='live')return
    if(e.code==='Space'){e.preventDefault();toggle()}
    if(e.code==='KeyR'){goTo(0);setPlay(false)}
    if(e.code==='Comma'||e.code==='Period'){
      e.preventDefault()
      setPlay(false)
      const frame=e.code==='Comma'?Math.ceil(time*60-.00001)-1:Math.floor(time*60+.00001)+1
      goTo(frame/60)
    }
    if(e.code==='KeyC')selectCamera((angle+1)%cameras.length)
    if(e.code==='KeyM')course(0)
    if(e.code==='KeyH')app.classList.toggle('clean')
    if(/^[1-5]$/.test(e.key))selectCamera(Number(e.key)-1)
    if(e.code==='ArrowRight'||e.code==='ArrowLeft'){
      e.preventDefault();goTo(time+(e.code==='ArrowRight'?.5:-.5))
    }
  })
  scrub.addEventListener('pointerdown',()=>{resume=playing;seeking=true;setPlay(false)})
  function release(){if(seeking&&resume&&!finished)setPlay(true);seeking=resume=false}
  window.addEventListener('pointerup',release)
  window.addEventListener('pointercancel',release)
  scrub.addEventListener('input',()=>goTo(Number(scrub.value)))
  $('#filter').addEventListener('input',fillList)
  window.addEventListener('resize',()=>{dirty=true})
  document.addEventListener('visibilitychange',()=>{rafTime=0;dirty=true})
  field.addEventListener('webglcontextlost',event=>{
    event.preventDefault();setPlay(false)
    $('#error').innerHTML='<p>Графический контекст приостановлен. Ожидание восстановления…</p>'
    $('#error').hidden=false
  })
  field.addEventListener('webglcontextrestored',()=>{$('#error').hidden=true;dirty=true})
  field.addEventListener('pointerdown',()=>{if(page==='roster'){turn=false;$('[data-act="turn"]').classList.remove('selected')}})
}
function tick(now:number){
  const dt=rafTime?Math.min((now-rafTime)/1000,.19):0
  rafTime=now
  if(page==='live'&&playing)goTo(time+dt*speed)
  if(page==='roster'&&!portraitLoading)phase+=dt
  const p=pose===0?.033+(phase%1.85):pose===1?4.8+(phase*.69)%3.28:pose===2?13.97:-1
  if((page==='live'&&(playing||dirty))||(page==='roster'&&!portraitLoading&&(turn||dirty||pose===0||pose===1))||page==='podium'){
    dirty=false
    world.draw(time,selected,dt,p,turn)
  }
  requestAnimationFrame(tick)
}
async function main(){
  decorate()
  setupEvents()
  world=new World(field,roster,()=>{dirty=true})
  await loadRace(active)
  requestAnimationFrame(tick)
}
void main().catch(fault)
