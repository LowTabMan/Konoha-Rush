import fs from 'node:fs'
import {strict as assert} from 'node:assert'
import {AnimationMixer,Vector3,LoopOnce} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {metres} from '../src/race.ts'
const actors=JSON.parse(fs.readFileSync('src/racers.json','utf8'))
const read=async file=>{
  const data=fs.readFileSync((process.env.MODEL_DIR||'public/models')+'/'+file+'.glb')
  const json=JSON.parse(data.toString('utf8',20,20+data.readUint32LE(12)))
  const times=json.animations[0].samplers.map(s=>json.accessors[s.input])
  assert(times.every(i=>i.min[0]===0&&Math.abs(i.max[0]-839/60)<1e-5),'mixed origin or duration '+file)
  const gltf=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'')
  const scene=gltf.scene
  const mixer=new AnimationMixer(scene)
  const action=mixer.clipAction(gltf.animations[0])
  action.setLoop(LoopOnce,1)
  action.clampWhenFinished=true
  action.play()
  function pose(f){
    action.enabled=true;action.paused=false
    mixer.setTime((f-1)/60)
    scene.updateMatrixWorld(true)
  }
  return {scene,json,pose}
}
const support=await read('konoha_course')
const route=support.scene
const clock=Array.from({length:840},(_,k)=>{
  support.pose(k+1)
  return ['Gate','Spring','Catch','Palm','Reed','Crown'].map(n=>route.getObjectByName('Bough_'+n).position.y)
})
const steps=[-14,-13,-12,-11,-10,-9,-8,-6,-5,-4,-3,-2,-1,0,2,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19]
const reports=[]
const dist=new Vector3()
for(const h of actors){
  if(process.argv.length>2&&!process.argv.slice(2).includes(h.name))continue
  const asset=await read('characters/'+h.slug)
  const {scene,json,pose}=asset
  assert.equal(json.skins.length,1)
  assert.equal(json.skins[0].joints.length,26)
  let vertices=0, meshes=0, weightError=0
  scene.traverse(m=>{
    if(!m.isMesh)return
    assert(m.isSkinnedMesh,m.name+' not skinned')
    assert(m.geometry.getAttribute('color'),m.name+' no ink')
    const weights=m.geometry.attributes.skinWeight
    const joints=m.geometry.attributes.skinIndex
    for(let i=0;i<weights.count;i++){
      const sum=weights.getX(i)+weights.getY(i)+weights.getZ(i)+weights.getW(i)
      weightError=Math.max(weightError,Math.abs(sum-1))
      assert(Math.abs(sum-1)<1e-4)
      for(let j=0;j<4;j++)assert(joints.getComponent(i,j)<26)
    }
    meshes++;vertices+=weights.count
  })
  const hair=scene.getObjectByName(h.name+'_HairMesh')
  assert(hair.userData.locks>=8&&hair.userData.HairMeshVersion==='1.2.0')
  const body=scene.getObjectByName(h.name+'_Costume')
  const points=body.geometry.getAttribute('position')
  const scale=h.heightM/1.895,w={agile:.89,standard:1,heavy:1.26}[h.build]
  const targets=[[.191,-1,-.098*w],[.191,-1,.098*w],[-.035,-.194,.214*w]].map(a=>new Vector3(...a).multiplyScalar(scale))
  const ids=targets.map((p,j)=>{
    let best=Infinity,index=0
    for(let i=0;i<points.count;i++){
      const d=dist.fromBufferAttribute(points,i).distanceTo(p)
      if(d<best){best=d;index=i}
    }
    assert(best<.00002,'sole registration '+h.name+' marker '+j+' '+best)
    return index
  })
  const windows=new Map()
  let excursion=0, normal=0, count=0,maxDeltaX=0
  const root=scene.getObjectByName('Path'),rp=new Vector3()
  for(let f=1;f<=840;f++){
    const t=(f-1)/60
    const u=(metres(t)-28)*.5
    pose(f)
    root.getWorldPosition(rp)
    assert(Number.isFinite(rp.x+rp.y+rp.z))
    if(u<18)maxDeltaX=Math.max(maxDeltaX,Math.abs(rp.x-2*u))
    for(const [idx,k] of steps.entries()){
      if(Math.abs(u-k)>(k===2?.125:k===6?.108:[0,-6,4,7,12].includes(k)?.152:.132))continue
      if(k===19&&t<13.61)continue
      const pt=body.getVertexPosition(ids[k===6?2:idx%2],new Vector3()).applyMatrix4(body.matrixWorld)
      if(k===2){
        pt.z+=.6;normal=Math.max(normal,Math.abs(pt.z))
      }else{
        pt.y-=clock[f-1][k<=-8?0:k<=0?1:k<6?2:k===6?3:k<12?4:5]
        normal=Math.max(normal,Math.abs(pt.y))
      }
      if(!windows.has(k))windows.set(k,pt.clone())
      excursion=Math.max(excursion,windows.get(k).distanceTo(pt))
      count++
    }
  }
  const record={name:h.name,vertices,meshes,locks:hair.userData.locks,bones:json.skins[0].joints.length,weightError,maxDeltaX,holds:windows.size,count,excursion,normal}
  reports.push(record)
  console.log(h.name,vertices,meshes,'meshes, contact mm',1000*excursion,1000*normal,'x',maxDeltaX)
  assert.equal(windows.size,30)
  assert.equal(meshes,5)
  assert(excursion<.001&&normal<.001&&maxDeltaX<.001,h.name+' contact or synchronization failure')
}
if(reports.length===30)fs.writeFileSync((process.env.QA_DIR||'qa')+'/glb.json',JSON.stringify({courseMeshes:support.json.meshes.length,characters:reports},null,2))
