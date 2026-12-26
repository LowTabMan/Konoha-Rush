/** Reconstruct each plant in the local frame of its baked branch.
 * Between the 60 Hz Blender samples, quaternion interpolation alone describes an arc.
 * A two-link projection keeps sole and palm planes stationary in moving support space.
 */
import {Object3D,Quaternion,Vector3} from 'three'
import {metres,smooth} from './race.ts'
type Unit={node:Object3D,seek:(t:number)=>void}
type Restore={bone:Object3D,original:Quaternion}
const vec=()=>new Vector3()
const quat=()=>new Quaternion()
const beats=[-14,-13,-12,-11,-10,-9,-8,-6,-5,-4,-3,-2,-1,0,2,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19]
const clock=Array.from({length:840},(_,k)=>(metres(k/60)-28)/2)
export const registrations=beats.map((k,i)=>{
  const radius=k===2?.125:k===6?.108:[0,4,7,12,-6].includes(k)?.152:.132
  const support=k===2?'Kick_Cedar':'Bough_'+(k<=-8?'Gate':k<=0?'Spring':k<6?'Catch':k===6?'Palm':k<12?'Reed':'Crown')
  const limb=k===6?'HandR':i%2?'SoleR':'SoleL'
  const sample=clock.reduce((best,p,j)=>Math.abs(p-k)<Math.abs(clock[best]-k)?j:best,0)
  return {k,radius,support,limb,sample}
})
function rotateWorld(joint:Object3D,rotation:Quaternion){
  const inv=joint.parent!.getWorldQuaternion(quat()).invert()
  joint.quaternion.multiplyQuaternions(inv,rotation).normalize()
  joint.updateWorldMatrix(false,false)
}
function aim(joint:Object3D,current:Vector3,wanted:Vector3){
  const rotation=quat().setFromUnitVectors(current.normalize(),wanted.normalize())
  rotateWorld(joint,rotation.multiply(joint.getWorldQuaternion(quat())))
}
function project(tip:Object3D,anchor:Vector3,facing:Quaternion,influence:number){
  const lower=tip.parent!,upper=lower.parent!
  const a=upper.getWorldPosition(vec())
  const b=lower.getWorldPosition(vec())
  const c=tip.getWorldPosition(vec())
  const end=c.clone().lerp(anchor,influence)
  const rot=tip.getWorldQuaternion(quat()).slerp(facing,influence)
  const u=b.clone().sub(a),v=c.clone().sub(b)
  const axis=end.clone().sub(a)
  const reach=axis.length(),l0=u.length(),l1=v.length()
  if(reach<1e-8||reach>l0+l1+1e-6||reach<Math.abs(l0-l1))return
  axis.normalize()
  const adjacent=(reach*reach+l0*l0-l1*l1)/(2*reach)
  const height=Math.sqrt(Math.max(0,l0*l0-adjacent*adjacent))
  const pole=u.clone().addScaledVector(axis,-u.dot(axis))
  if(pole.lengthSq()<1e-12)return
  const next=pole.setLength(height).addScaledVector(axis,adjacent)
  aim(upper,u,next)
  const elbow=lower.getWorldPosition(vec())
  aim(lower,tip.getWorldPosition(vec()).sub(elbow),end.clone().sub(elbow))
  rotateWorld(tip,rot)
}
export function lockPlants(actor:Unit,track:Unit){
  const restore:Restore[]=[]
  const anchors=[...registrations,{...registrations[29],limb:'SoleL',radius:.08}].map(s=>{
    const foot=actor.node.getObjectByName(s.limb)!
    const support=track.node.getObjectByName(s.support)!
    const t=s.sample/60
    actor.seek(t)
    track.seek(t)
    const p=support.worldToLocal(foot.getWorldPosition(vec()))
    const rotation=support.getWorldQuaternion(quat()).invert().multiply(foot.getWorldQuaternion(quat()))
    return {...s,foot,support,p,rotation}
  })
  function reset(){
    for(const {bone,original} of restore)bone.quaternion.copy(original)
    restore.length=0
  }
  function apply(t:number) {
    const beat=(metres(t)-28)*.5
    for(const a of anchors){
      const blend=a.k===19?.034:.061
      const w=1-smooth((Math.abs(beat-a.k)-a.radius)/blend)
      if(!w)continue
      const end=a.support.localToWorld(a.p.clone())
      const orientation=a.support.getWorldQuaternion(quat()).multiply(a.rotation)
      for(const bone of [a.foot,a.foot.parent!,a.foot.parent!.parent!]){
        restore.push({bone,original:bone.quaternion.clone()})
      }
      project(a.foot,end,orientation,w)
    }
  }
  return {reset,apply}
}
