/** Deterministic time warps. A lane has exactly one clock for both the moving stage and the rig. */
export type Racer = {
  no:number, id:number, slug:string, name:string, full:string, ru:string, heightM:number,
  build:string, hair:{ shape:string,spikes:number,tail:number }, band:string,
  palette:Record<string,string>, outfit:string, pace:number, burst:number, control:number
}
export type Entry = {
  id:number, finish:number, phase:number, surge:number, force:number, flow:number
}
export type Heat = {index:number, lanes:Entry[], done:boolean, results:Entry[]}
export type Saved = {seed:number, done:number[], active:number}
export const LENGTH=14
export const FINISH=13.1
export const TRACK=64
export const shortTime=(v:number)=>v.toFixed(2).replace('.',',')
export const prettyTime=(v:number)=>'00:'+v.toFixed(2).padStart(5,'0')
export const label=(index:number)=>index<6?'Отборочный забег '+(index+1):index<8?'Полуфинал '+(index-5):'Гранд-финал'
export const number=(n:number)=>String(n).padStart(2,'0')
export const stage=(i:number)=>i<6?'Отбор':i<8?'Полуфинал':'Финал'
export const clamp=(v:number,a=0,b=1)=>Math.min(b,Math.max(a,v))
export function smooth(t:number) {const a=clamp(t);return a*a*(3-2*a)}
function random(seed:number){
  let x=seed>>>0
  return ()=>{x=(Math.imul(x,1664525)+1013904223)>>>0;return x/4294967296}
}
function shuffled(ids:number[],rng:()=>number) {
  const set=[...ids]
  for(let i=set.length-1;i>0;i--){
    const j=Math.floor(rng()*(i+1));[set[i],set[j]]=[set[j],set[i]]
  }
  return set
}
export function localTime(entry:Entry,time:number) {
  if(time>=entry.finish) return FINISH+clamp((time-entry.finish)/(LENGTH-entry.finish))*(LENGTH-FINISH)
  const p=clamp(time/entry.finish)
  const window=smooth(time/1.26)*smooth((entry.finish-time)/1.91)
  const d=(time-entry.surge)/1.23
  const lift=entry.force*Math.exp(-d*d)
  const variation=.136*Math.sin(p*15.3+entry.phase)+.074*Math.cos(p*8.6-entry.phase)+lift
  const hold=entry.flow*(1-smooth(Math.abs(time-6.46)/2.69))
  return FINISH*p+window*(variation+hold)
}
/** Convert the event on a performer's clock to the time shown on the player. */
export function cueTime(heat:Heat,camera:number,selected:number,source:number) {
  function inverse(entry:Entry) {
    let a=0,b=LENGTH
    for(let i=0;i<27;i++) {
      const t=(a+b)*.5
      if(localTime(entry,t)<source)a=t
      else b=t
    }
    return (a+b)*.5
  }
  if(camera===1||camera===0&&source>=12.54)
    return Math.min(...heat.lanes.map(inverse))
  return inverse(camera===0?heat.lanes[0]:heat.lanes.find(e=>e.id===selected)??heat.lanes[0])
}
const beats=[
  [0,-14,2.52],[2.12,-8,2.96],[4,-2.62,2.85],[5,0,2.04],[6.33,2,1.35],
  [7.7,4,1.5],[9,6,1.66],[10,8.52,3.05],[11.16,12,2.9],[13.1,18,3.1],[13.61,19,0],[14,19,0]
]
export function metres(time:number) {
  for(let i=1;i<beats.length;i++){
    const [a,b,v]=beats[i-1],[c,d,z]=beats[i]
    if(time<=c){
      const f=clamp((time-a)/(c-a))
      return 28+2*(b+(d-b)*smooth(f)+(c-a)*f*(1-f)*((1-f)*v-f*z))
    }
  }
  return 66
}
export type Place={id:number, lane:number, local:number, distance:number, finished:boolean, gap:number, finish:number, boost:boolean}
export function positions(heat:Heat,t:number):Place[] {
  const order=heat.lanes.map((entry,lane)=>{
    const local=localTime(entry,t)
    return {id:entry.id,lane,local,distance:Math.min(TRACK,metres(local)),finished:t>=entry.finish,
        gap:0,finish:entry.finish,boost:Math.abs(t-entry.surge)<.55}
  }).sort((a,b)=>a.finished&&b.finished?a.finish-b.finish:b.distance-a.distance||a.lane-b.lane)
  for(const p of order)p.gap=order[0].distance-p.distance
  return order
}
export class Tournament {
  roster:Racer[]
  seed:number
  heats:Heat[]=[]
  slots:number[]=[]
  constructor(roster:Racer[],seed=0,done:number[]=[]){
    this.roster=roster
    this.seed=seed>>>0
    const base=roster.slice().sort((a,b)=>a.no-b.no).map(h=>h.id)
    this.slots=seed===0?base:shuffled(base,random(seed))
    for(let i=0;i<9;i++){
      const ids=i<6?this.slots.slice(i*5,i*5+5):[]
      this.heats.push(this.heat(i,ids))
    }
    for(let i=0;i<9;i++)if(done.includes(i))this.complete(i)
  }
  heat(index:number,ids:number[]):Heat {
    const rng=random(this.seed^Math.imul(index+1,38873))
    const lanes=ids.map(id=>{
      const h=this.roster[id]
      const rating=.45*h.pace+.32*h.burst+.23*h.control
      const finish=Math.round(clamp(13.13-(rating-92)*.031+(rng()-.5)*.49,12.735,13.474)*1000)/1000+id*.000011
      return {id,finish,phase:rng()*Math.PI*2,surge:2.1+rng()*8.9,force:.245+(h.burst-85)*.009,flow:(h.control-90)*.011}
    })
    return {index,lanes,done:false,results:[]}
  }
  dependencies(index:number){return index<6?[]:index===8?[6,7]:index===6?[0,1,2]:[3,4,5]}
  complete(index:number){
    const game=this.heats[index]
    if(game.done||!game.lanes.length)return
    game.done=true
    game.results=[...game.lanes].sort((a,b)=>a.finish-b.finish)
    for(const to of [6,7,8]){
      if(this.heats[to].lanes.length)continue
      const parents=this.dependencies(to)
      if(!parents.every(p=>this.heats[p].done))continue
      const ids=parents.flatMap(p=>this.heats[p].results.slice(0,2).map(h=>h.id))
      this.heats[to]=this.heat(to,ids)
    }
  }
  simulate(final=false){
    for(let i=0;i<(final?9:8);i++)this.complete(i)
  }
  next(){return this.heats.find(h=>h.lanes.length&&!h.done)?.index??8}
  snapshot(active:number):Saved {return {seed:this.seed,active,done:this.heats.filter(h=>h.done).map(h=>h.index)}}
}
