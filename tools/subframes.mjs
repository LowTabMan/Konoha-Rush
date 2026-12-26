/** Measure Three.js skin vertices against the animated support at 1/240 second increments. */
import {strict as assert} from 'node:assert'
import {readFileSync,writeFileSync} from 'node:fs'
import {AnimationMixer,Vector3,LoopOnce} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {lockPlants,registrations} from '../src/plants.ts'
import {metres} from '../src/race.ts'
const actors=JSON.parse(readFileSync('src/racers.json','utf8'))
const base=process.env.MODEL_DIR||'public/models'
async function load(file){
  const bytes=readFileSync(base+'/'+file+'.glb')
  const src=await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')
  const mixer=new AnimationMixer(src.scene)
  const clip=src.animations[0],action=mixer.clipAction(clip)
  action.setLoop(LoopOnce,1)
  action.clampWhenFinished=true
  action.play()
  return {node:src.scene,seek(t){
    action.enabled=true;action.paused=false
    mixer.setTime(Math.min(clip.duration-1e-6,t))
  }}
}
const hz=240
const track=await load('konoha_course')
const studies=[]
const frames=registrations.map(entry=>({...entry,times:Array.from({length:839*4+1},(_,i)=>i/hz)
  .filter(t=>Math.abs((metres(t)-28)*.5-entry.k)<=entry.radius)}))
for(const h of actors){
  if(process.argv.length>2&&!process.argv.slice(2).includes(h.name))continue
  const actor=await load('characters/'+h.slug)
  const base=actor.node.getObjectByName(h.name+'_Costume')
  const geom=base.geometry.attributes.position
  const fit=h.heightM/1.895,w={standard:1,agile:.89,heavy:1.26}[h.build]
  const ids={}
  for(const [name,arr] of Object.entries({SoleL:[.191,-1,-.098*w],SoleR:[.191,-1,.098*w],HandR:[-.035,-.194,.214*w]})){
    let index=-1,min=Infinity
    const goal=new Vector3(...arr).multiplyScalar(fit)
    for(let i=0;i<geom.count;i++){
      const d=new Vector3().fromBufferAttribute(geom,i).distanceTo(goal)
      if(d<min){index=i;min=d}
    }
    assert(min<.00002)
    ids[name]=index
  }
  const lane=h.id%6
  actor.node.position.set(0,lane*1.02,-lane*2.78)
  track.node.position.copy(actor.node.position)
  const solver=lockPlants(actor,track)
  const report={name:h.name,windows:0,samples:0,rawMm:0,lockedMm:0,worst:0,normalMm:0}
  for(const {k,times,support,limb,sample} of frames){
    const src=track.node.getObjectByName(support)
    function grab(){
      actor.node.updateMatrixWorld(true)
      const p=base.getVertexPosition(ids[limb],new Vector3()).applyMatrix4(base.matrixWorld)
      return src.worldToLocal(p)
    }
    solver.reset()
    track.seek(sample/60);actor.seek(sample/60)
    const anchor=grab()
    report.windows++
    for(const t of times){
      solver.reset()
      track.seek(t);actor.seek(t)
      const raw=grab()
      solver.apply(t)
      const corrected=grab()
      const a=raw.distanceTo(anchor)*1000,b=corrected.distanceTo(anchor)*1000
      if(b>report.lockedMm)report.worst=t
      report.rawMm=Math.max(report.rawMm,a)
      report.lockedMm=Math.max(report.lockedMm,b)
      report.normalMm=Math.max(report.normalMm,Math.abs(k===2?corrected.z+.6:corrected.y)*1000)
      report.samples++
    }
  }
  studies.push(report)
  console.log(h.name,report.samples,'samples',report.rawMm.toFixed(5),'->',report.lockedMm.toFixed(5),'mm at',report.worst, 'height',report.normalMm.toFixed(5))
}
const detail={hz,studies,samples:studies.reduce((n,h)=>n+h.samples,0),rawMm:Math.max(...studies.map(h=>h.rawMm)),lockedMm:Math.max(...studies.map(h=>h.lockedMm)),normalMm:Math.max(...studies.map(h=>h.normalMm))}
if(studies.length===30)writeFileSync((process.env.QA_DIR||'qa')+'/subframes.json',JSON.stringify(detail,null,2))
assert(detail.lockedMm<.05&&detail.normalMm<.05)
