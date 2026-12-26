import * as T from 'three'
import {KeyShadow,cast,outline} from './shadow'
import {lockPlants} from './plants'
import poses from './poses.json'
import {pedestal,celebration} from './awards'
import {GLTFLoader,type GLTF} from 'three/addons/loaders/GLTFLoader.js'
import {clone} from 'three/addons/utils/SkeletonUtils.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {barkPaint,ridgePaint,trunkPaint,heroPaint,dustPaint,shaftPaint,forestChunks,paint,clockUniform,sight,cloudDome} from './paint'
import {positions,clamp,smooth,type Racer,type Heat,type Place} from './race'

const v=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const floor=(lane:number)=>v(0,1.02*lane,-2.78*lane)
const angleNames=['Кинематографическая','За лидером','За выбранным','Контакт сбоку','Свободная орбита']
export const cameras=angleNames.map((name,i)=>({name,en:['Cinematic Race','Leader Cam','Follow Selected Racer','Second-Angle Contact View','Free Orbit'][i]}))
type Puppet={node:T.Object3D, root:T.Object3D, mixer:T.AnimationMixer, clip:T.AnimationClip, seek:(t:number)=>void}
type Pair={actor:Puppet, track:Puppet, lock:ReturnType<typeof lockPlants>, ink:T.ShaderMaterial, trunks:T.Object3D[], pads:T.Object3D[]}
function animate(node:T.Object3D,clip:T.AnimationClip):Puppet {
  const mixer=new T.AnimationMixer(node)
  const action=mixer.clipAction(clip)
  action.setLoop(T.LoopOnce,1)
  action.clampWhenFinished=true;action.play()
  const root=node.getObjectByName('Path')||node
  return {node,root,mixer,clip,seek(t){
    action.paused=false;action.enabled=true
    mixer.setTime(clamp(t,0,clip.duration-1e-6))
  }}
}
function free(unit:Puppet) {
  unit.mixer.stopAllAction()
  unit.mixer.uncacheRoot(unit.node)
  unit.node.traverse(obj=>{
    if(obj instanceof T.SkinnedMesh)obj.skeleton.dispose()
  })
  unit.node.removeFromParent()
}
export class World {
  private renderer:T.WebGLRenderer
  private scene=new T.Scene()
  private view=new T.PerspectiveCamera(36,1,.061,164)
  private woods=new T.Group()
  private veil:T.Object3D[]=[]
  private outerValley=new T.Group()
  private live=new T.Group()
  private room=new T.Group()
  private shadows=new KeyShadow()
  private sunAt=v()
  private winners=new T.Group()
  private cameraMode=0
  private orbit:OrbitControls
  private loader=new GLTFLoader()
  private cache=new Map<number,Promise<GLTF>>()
  private route?:Promise<{base:T.Group,clip:T.AnimationClip}>
  private team:Pair[]=[]
  private inspect?:Puppet
  private inspectId=0
  private compareDrawing=false
  private measurePortrait=false
  private redraw=()=>{}
  private lastPose=-2
  private medals:Puppet[]=[]
  private pollen?: (time:number)=>void
  private liveHeat?:Heat
  private serial=0
  private inspectRequest=0
  private focus=v()
  private tracked=0
  private finishId=-1
  private ready=false
  private viewMode:'live'|'inspect'|'podium'='live'
  private ratio=1
  private clock=0
  private wide=false
  private prior=-1
  private lock=v()
  private sky=new T.Color('#bfdee9')
  private canvas:HTMLCanvasElement
  private roster:Racer[]
  private size=new T.Vector2()
  private slow=0
  constructor(canvas:HTMLCanvasElement,roster:Racer[],invalidate=()=>{}) {
    this.canvas=canvas;this.roster=roster;this.redraw=invalidate
    this.renderer=new T.WebGLRenderer({canvas,antialias:true,stencil:true,powerPreference:'high-performance',alpha:true})
    this.renderer.setClearColor(0,0)
    this.orbit=new OrbitControls(this.view,canvas)
    this.orbit.enableDamping=true;this.orbit.dampingFactor=.106
    this.orbit.enablePan=false;this.orbit.enabled=false
    this.orbit.addEventListener('change',()=>this.redraw())
    this.scene.add(this.woods,this.live,this.room,this.winners)
    this.room.visible=this.winners.visible=false
    this.scene.background=this.sky
    const sun=new T.DirectionalLight('#fff0ce',2.4)
    sun.position.set(6,7,3)
    this.scene.add(new T.HemisphereLight('#fff6de','#777789',1.8),sun)
    this.resize()
    new ResizeObserver(()=>this.resize()).observe(canvas)
  }
  private resize(){
    const {clientWidth:w,clientHeight:h}=this.canvas
    if(!w||!h)return
    this.ratio=Math.min(1.6,window.devicePixelRatio||1,Math.sqrt(2350000/(w*h)))
    this.renderer.setPixelRatio(this.ratio)
    this.renderer.setSize(w,h,false)
    this.view.aspect=w/h
    this.view.updateProjectionMatrix()
    this.size.set(w,h)
    this.redraw()
  }
  private model(id:number){
    const old=this.cache.get(id)
    if(old)return old
    const h=this.roster[id]
    const req=this.loader.loadAsync('/models/characters/'+h.slug+'.glb').then(src=>{
      const clip=src.animations[0]
      if(!clip||clip.duration<13.96||!src.scene.getObjectByName('Path'))throw Error('Нет анимации у '+h.full)
      src.scene.traverse(o=>{if(o instanceof T.Mesh){
        o.frustumCulled=false
        o.material=heroPaint
        cast(o)
      }})
      return src
    }).catch(err=>{this.cache.delete(id);throw err})
    this.cache.set(id,req)
    return req
  }
  private course(){
    if(!this.route)this.route=this.loader.loadAsync('/models/konoha_course.glb').then(src=>{
      const base=new T.Group()
      const scenery=new T.Group()
      for(const ob of [...src.scene.children]){
        if(ob.userData.track)base.add(ob)
        else scenery.add(ob)
      }
      for(const child of [...scenery.children]){
        if(!(child instanceof T.Mesh))continue
        const tag=(child.material as T.Material).name
        child.material=tag==='GLB_Rays'?shaftPaint:tag==='GLB_Spore'?dustPaint:tag==='GLB_Ridge'?ridgePaint:barkPaint
        if(child.name.includes('Hanging'))child.position.z-=5.9
        if(child.name.includes('Sun_lanes'))child.position.z-=4.6
        if(child.material===barkPaint)forestChunks(child)
      }
      // Lift the canopy out of the survey view to expose the running surfaces.
      this.veil=scenery.children.filter(o=>{
        if(/^(Cloud[_ ]crowns|Hanging|Lianas|Sun[_ ]lanes|Cedar.*-1)/.test(o.name))return true
        const part=o as T.Mesh
        const centre=part.geometry?.boundingSphere?.center
        return !!centre&&(o.name.startsWith('Sashes')&&centre.z>0||o.name.startsWith('Valley')&&centre.x< -48&&centre.y>0)
      })
      // Extend the valley below the foreground bank for high and portrait angles.
      for(const o of scenery.children){
        if(!o.name.startsWith('Valley'))continue
        const part=o as T.Mesh
        const centre=part.geometry.boundingSphere?.center
        if(centre&&centre.y<-5&&Math.abs(centre.x)<45){
          for(let k=0;k<2;k++){
            const copy=part.clone()
            copy.position.add(v(8,-2.35-6.1*k,29.3+31*k))
            this.outerValley.add(copy)
          }
        }
      }
      this.outerValley.visible=false
      this.woods.add(scenery,this.outerValley,cloudDome())
      if(!base.children.length||!src.animations[0])throw Error('Недоступна разметка ветвей')
      return {base,clip:src.animations[0]}
    }).catch(err=>{this.route=undefined;throw err})
    return this.route
  }
  async loadHeat(heat:Heat,progress:(done:number,total:number)=>void){
    const key=++this.serial
    this.ready=false
    let amount=0
    const step=()=>{if(key===this.serial)progress(++amount,heat.lanes.length+1)}
    const [stage,models]=await Promise.all([
      this.course().then(o=>{step();return o}),
      Promise.all(heat.lanes.map(e=>this.model(e.id).then(o=>{step();return o})))
    ])
    if(key!==this.serial)return false
    for(const pair of this.team){free(pair.actor);free(pair.track);pair.ink.dispose()}
    this.team=models.map((src,i)=>{
      const actor=animate(clone(src.scene),src.animations[0])
      const track=animate(stage.base.clone(),stage.clip)
      const ink=paint('ROAD')
      const pads:T.Object3D[]=[],trunks:T.Object3D[]=[]
      track.node.traverse(o=>{if(o instanceof T.Mesh){
        o.material=/^(Footfall|Splinters)/.test(o.name)?dustPaint:ink
        if(o.name.startsWith('Bough_'))pads.push(o)
        if(o.name.startsWith('Kick')){trunks.push(o);o.material=trunkPaint}
      }})
      const offset=floor(i)
      actor.node.position.copy(offset)
      track.node.position.copy(offset)
      this.live.add(track.node,actor.node)
      return {actor,track,ink,pads,trunks,lock:lockPlants(actor,track)}
    })
    this.liveHeat=heat
    this.finishId=heat.lanes.reduce((first,p)=>first.finish<p.finish?first:p).id
    this.ready=true;this.prior=-1
    return true
  }
  private mode(mode:'live'|'inspect'|'podium'){
    this.outerValley.visible=false
    for(const tree of this.veil)tree.visible=true
    this.viewMode=mode
    this.live.visible=mode==='live';this.room.visible=mode==='inspect';this.winners.visible=mode==='podium'
    this.woods.visible=mode!=='inspect'
    this.scene.background=mode==='inspect'?null:this.sky
    this.orbit.enabled=mode==='inspect'||(mode==='live'&&this.cameraMode===4)
    this.view.clearViewOffset()
    this.prior=-1
  }
  race(){this.inspectRequest++;this.mode('live')}
  overview(toggle:boolean){this.wide=toggle;this.prior=-1}
  camera(index:number){
    this.wide=false
    this.cameraMode=index
    this.prior=-1
    if(this.viewMode==='live')this.mode('live')
  }
  private setOrbit(p:T.Vector3,arm:T.Vector3,inspect:boolean){
    this.orbit.enableDamping=false
    this.orbit.update()
    this.orbit.enableDamping=true
    this.orbit.target.copy(p)
    this.view.position.copy(p).add(arm)
    this.orbit.minDistance=inspect?.57:1.04
    this.orbit.maxDistance=inspect?Math.max(7.4,arm.length()*1.08):this.wide?127:33
    this.orbit.minPolarAngle=.13;this.orbit.maxPolarAngle=Math.PI*.92
    this.orbit.update()
    this.lock.copy(p)
  }
  async inspectRacer(id:number) {
    const key=++this.inspectRequest
    const src=await this.model(id)
    if(key!==this.inspectRequest)return false
    if(this.inspect)free(this.inspect)
    this.inspectId=id;this.lastPose=-2
    this.inspect=animate(clone(src.scene),src.animations[0])
    this.room.rotation.y=0
    this.room.add(this.inspect.node)
    this.mode('inspect')
    this.homePortrait()
    return true
  }
  homePortrait(compare=this.compareDrawing){
    this.compareDrawing=compare
    this.measurePortrait=true
    this.resize()
    this.room.rotation.y=0
    this.view.fov=31
    const no=this.roster[this.inspectId].no
    const azimuth=[18,23].includes(no)?-.327:[12,22].includes(no)?-.274:[9,13,14,15,27].includes(no)?.136:.369
    this.setOrbit(v(0,.993,0),v(4.6*Math.cos(azimuth),.21,4.6*Math.sin(azimuth)).multiplyScalar(this.view.aspect<.86?Math.min(1.59,Math.max(1.16,.574/this.view.aspect)):1),true)
    this.view.updateProjectionMatrix()
  }
  /** Fit actual skinned vertices, including carried props, to the two inspection layouts. */
  private fitPortrait(){
    if(!this.inspect)return
    const unit=this.inspect.node
    unit.updateMatrixWorld(true)
    const rotation=this.view.quaternion.clone()
    const toCamera=rotation.clone().invert()
    const a=this.view.aspect
    const px=a<.75?.454:.256,py=.5
    const vertices:number[]=[]
    const point=v()
    let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity
    unit.traverse(mesh=>{
      if(!(mesh instanceof T.SkinnedMesh))return
      mesh.skeleton.update()
      for(let i=0;i<mesh.geometry.attributes.position.count;i++){
        mesh.getVertexPosition(i,point).applyMatrix4(mesh.matrixWorld).applyQuaternion(toCamera)
        x0=Math.min(x0,point.x);x1=Math.max(x1,point.x);y0=Math.min(y0,point.y);y1=Math.max(y1,point.y)
        vertices.push(point.x,point.y,point.z)
      }
    })
    if(!vertices.length)return
    const center=v((x0+x1)*px,(y0+y1)*py,0)
    const extent=this.compareDrawing?Math.min(.909,1.395*a):Math.min(.807,1.29*a)
    const slope=Math.tan(T.MathUtils.degToRad(this.view.fov*.5))
    let distance=2.28
    for(let i=0;i<vertices.length;i+=3){
      const x=Math.abs(vertices[i]-center.x)/(a*.922)
      const y=Math.abs(vertices[i+1]-center.y)/extent
      distance=Math.max(distance,vertices[i+2]+Math.max(x,y)/slope)
    }
    this.setOrbit(center.applyQuaternion(rotation),v(0,0,distance).applyQuaternion(rotation),true)
  }
  facePortrait(){
    if(!this.inspect)return
    this.measurePortrait=false
    this.room.rotation.y=0
    const head=this.inspect.node.getObjectByName('Head')
    const no=this.roster[this.inspectId].no
    const arm=[18,23].includes(no)?v(1.38,.05,-.51):v(1.38,.05,.548)
    this.setOrbit((head?.getWorldPosition(v())||v(0,1.66,0)).add(v(0,.116,0)),arm,true)
  }
  private showPose(time:number){
    if(!this.inspect)return
    const unit=this.inspect
    if(time===this.lastPose)return
    unit.node.position.set(0,0,0)
    if(time<0){
      unit.mixer.stopAllAction()
      // Blender's portrait actions store the local changes from the glTF bind matrices.
      const pose=poses[this.inspectId]
      for(const [name,q] of Object.entries(pose.basis)){
        const bone=unit.node.getObjectByName(name)!
        bone.quaternion.multiply(new T.Quaternion().fromArray(q))
      }
      unit.root.position.fromArray(pose.root)
      const mount=unit.node.getObjectByName('Loadout')
      if(mount&&'mount' in pose&&Array.isArray(pose.mount)) mount.position.fromArray(pose.mount)
    }else{
      if(this.lastPose===-1){
        const first=unit.node.getObjectByProperty('isSkinnedMesh',true) as T.SkinnedMesh
        first.skeleton.pose()
      }
      unit.mixer.clipAction(unit.clip).play()
      unit.seek(time)
      const p=this.room.worldToLocal(unit.root.getWorldPosition(v()))
      unit.node.position.set(-p.x,.96-p.y,-p.z)
    }
    this.lastPose=time
  }
  async podium(heat:Heat) {
    const key=++this.inspectRequest
    const top=heat.results.slice(0,3)
    const glbs=await Promise.all(top.map(e=>this.model(e.id)))
    if(key!==this.inspectRequest)return
    this.medals.forEach(free)
    this.winners.traverse(o=>{if(o instanceof T.Mesh&&!(o instanceof T.SkinnedMesh)){
      o.geometry.dispose();(o.material as T.Material).dispose()
      if(o instanceof T.InstancedMesh)o.dispose()
    }})
    this.winners.clear()
    this.pollen=celebration(this.winners)
    this.medals=glbs.map((src,i)=>{
      const item=animate(clone(src.scene),src.animations[0])
      item.seek(i===0?13.9666:13.518)
      const root=item.root.getWorldPosition(v())
      const h=[.88,.5,.28][i],z=[0,1.57,-1.57][i]
      const centre=v(i===0?.1:0,0,z)
      const base=pedestal(i,h,centre)
      item.node.position.copy(centre).sub(root)
      const foot=item.node.getObjectByName('SoleL')!.getWorldPosition(v())
      item.node.position.y+=h+.069-foot.y+this.roster[top[i].id].heightM*.09/1.895
      this.winners.add(base,item.node)
      return item
    })
    this.winners.position.set(30,1.5,-4.)
    this.mode('podium')
  }
  private direct(order:Place[],t:number,id:number,dt:number){
    const cam=this.cameraMode
    const chosen=order.find(p=>p.id===id)??order[0]
    const final=t>12.54&&cam===0
    const follow=cam===1?order[0]:cam===0?order.find(p=>final?p.id===this.finishId:p.lane===0)!:chosen
    const i=follow.lane
    const mark=this.team[i].actor.root.getWorldPosition(v())
    const seconds=follow.local
    const wall=Math.exp(-(((seconds-6.33)/.81)**2))
    const portrait=this.view.aspect<1.
    const overhead=!portrait&&cam===0&&((t>=2.1&&t<4.64)||(t>=9.64&&t<=12.54))
    const seek=Math.abs(this.prior-t)>.17||this.prior<0
    for(let k=0;k<this.team.length;k++){
      const show=cam===3?k===i:cam===1||cam===2||final?k>=i:true
      this.team[k].track.node.visible=show
      for(const trunk of this.team[k].trunks)trunk.visible=!(overhead&&t>9)
      this.team[k].actor.node.visible=show
    }
    const damp=seek||cam===1&&this.tracked!==i?1:1-Math.exp(-dt*22)
    this.tracked=i
    sight.value.set(mark.x,mark.y,mark.z,overhead?0:1)
    if(cam===4){
      this.view.clearViewOffset()
      if(this.wide){
        const aspect=this.view.aspect
        if(this.prior<0)this.setOrbit(v(5.2,2,-5.7),portrait?v(-28,82,1):v(-5.4,37.22,34.1).multiplyScalar(Math.max(.9,1.72/aspect)),false)
        sight.value.w=-1
        const w=this.size.x,h=this.size.y
        this.view.setViewOffset(w,h,portrait?0:-w*.008,portrait?h*.022:0,w,h)
      }
      else if(this.prior<0)this.setOrbit(mark,v(4.2,2.13,5.47),false)
      else{
        const jump=mark.clone().sub(this.lock)
        this.view.position.add(jump);this.orbit.target.add(jump)
        this.lock.copy(mark)
      }
      this.view.fov=this.wide?(portrait?64:54):42
      this.orbit.update()
    }else{
      let arm=v(4.95,.49,2.72)
      const aim=mark.clone().add(v(.233,.16,-.28))
      let fov=32,roll=0
      if(cam===0){
        if(t<2.1){
          const a=smooth(t/2.1)
          arm.set(4.09-1.21*a,.41+.88*a,2.63+2.58*a)
          aim.add(v(0,-.043,portrait?.17:-.047))
        }else if(overhead){
          const early=t<5
          const a=early?(t-2.1)/2.54:(t-9.64)/2.90
          const last=this.team.length-1
          aim.copy(mark).lerp(this.team[last].actor.root.getWorldPosition(v()),.50)
          aim.y+=.16
          const factor=(.648+last*.117)*Math.max(1,1.61/this.view.aspect)
          if(early){
            arm.set(-12.86,5.6-3.61*a,4.07-6.64*a)
            roll=.043-.112*a
          }else{
            arm.set(-14.55+3.42*a,4.84-2.6*a,4.65-4.1*a)
            roll=-.048+.073*a
          }
          arm.multiplyScalar(factor)
          fov=46
        }else if(t<4.64){
          arm.set(-3.4+5.18*(t-2.1)/2.54,2.37,5.72)
        }else if(t<7.04){
          arm.set(2.237+1.79*wall,.277+.785*wall,4.4-3.49*wall)
          aim.y-=.036;roll=-.044+.077*wall
        }else if(t<9.64){
          const a=(t-7.04)/2.6
          arm.set(3.47-5.06*a,.31+1.69*a,3.8+.74*a)
          aim.z+=.13;roll=-.036
        }else if(!final){
          const a=(t-9.64)/2.90
          arm.set(4.59,2.25-1.6*a,3.58)
          aim.y+=.012;fov=34
        }else{
          arm.set(5.84-.38*smooth(t-12.5),.51-.9*smooth(t-12.8),.64+.96*smooth(t-12.5))
          aim.add(v(-.07,.062,-.16));fov=35
        }
      }else if(cam===3){
        const az=.325-1.52*wall
        arm.set(4.62*Math.sin(az),.62,4.62*Math.cos(az));aim.copy(mark);fov=34
      }else{
        const back=cam===2
        arm.set(back?-3.24:4.19,back?1.04:.56,back?2.54:2.363)
        if(back)aim.x+=.629
        if(wall>.051)arm.z+=wall*.56
        aim.z+=.25
      }
      if(portrait){arm.multiplyScalar(1.12);fov+=6}
      else if(this.size.y<600)fov+=6
      if(!overhead&&!final&&cam===0)arm.multiplyScalar(1.088)
      if(cam===1&&!seek)this.focus.lerp(aim,damp)
      else this.focus.copy(aim)
      this.view.fov=fov
      this.view.position.copy(this.focus).add(arm)
      this.view.lookAt(this.focus)
      this.view.rotateZ(roll)
      const w=this.size.x,h=this.size.y
      const x0=portrait?-.058:overhead?-.093:-.107
      const y0=portrait?-.058:overhead?.02:.029
      this.view.setViewOffset(w,h,x0*w,y0*h,w,h)
      if(!overhead)this.frameSubject(this.team[i].actor.node,portrait,final&&t>13.65)
    }
    this.outerValley.visible=this.wide
    for(const tree of this.veil)tree.visible=!this.wide
    this.prior=t
    this.view.updateProjectionMatrix()
  }
  /** Keep animated landmarks clear of the HUD, including both hands at full reach. */
  private frameSubject(actor:T.Object3D,portrait:boolean,award:boolean){
    const cam=this.view
    const w=this.size.x,h=this.size.y
    const x0=cam.view!.offsetX/w,y0=cam.view!.offsetY/h
    let x1=1,y1=1,x2=0,y2=0
    cam.updateMatrixWorld()
    actor.updateMatrixWorld()
    const loc=v()
    for(const [bone,pad] of [['Head',.41],['FingersL',.12],['FingersR',.12],['SoleL',.183],['SoleR',.183],['CalfL',.113],['CalfR',.113]] as [string,number][]){
      const o=actor.getObjectByName(bone)!
      loc.setFromMatrixPosition(o.matrixWorld)
      if(bone==='Head')loc.y+=.18
      const height=(bone==='Head'?.233:pad)
      const r=height/(2*loc.distanceTo(cam.position)*Math.tan(cam.fov*Math.PI/360))
      loc.project(cam)
      const x=.5+.5*loc.x,y=.5-.5*loc.y
      x1=Math.min(x1,x-r/cam.aspect);y1=Math.min(y1,y-r)
      x2=Math.max(x2,x+r/cam.aspect);y2=Math.max(y2,y+r)
    }
    const top=portrait?Math.max(.295,Math.min(.37,265/h)):Math.max(.116,Math.min(.183,84/h))
    const bottom=1-Math.max(.093,Math.min(.208,114/h))-(award?.085:0)
    const left=portrait?.047:Math.min(.336,318/w),right=.955
    const over=Math.max(1,(x2-x1)/(right-left),(y2-y1)/(bottom-top))
    if(over>1){
      cam.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(cam.fov*Math.PI/360)*over))
      x1=.5-x0+(x1-.5+x0)/over;x2=.5-x0+(x2-.5+x0)/over
      y1=.5-y0+(y1-.5+y0)/over;y2=.5-y0+(y2-.5+y0)/over
    }
    const offsetX=clamp(0,x2-right,x1-left)
    const offsetY=clamp(0,y2-bottom,y1-top)
    cam.setViewOffset(w,h,w*(x0+offsetX),h*(y0+offsetY),w,h)
  }
  draw(t:number,selected:number,dt:number,pose:number,turn:boolean){
    clockUniform.value=this.clock+=dt
    if(this.viewMode==='live'){
      if(!this.ready||!this.liveHeat)return
      const order=positions(this.liveHeat,t)
      for(const place of order){
        const pair=this.team[place.lane]
        pair.lock.reset()
        pair.actor.seek(place.local)
        if(place.id!==this.finishId&&place.local>13.5){
          // Blend the cheering arm back to a runner's rest on the non-winning lanes.
          const q=pair.actor.node.getObjectByName('ArmL')!
          const neutral=q.parent!.getObjectByName('ArmR')!
          q.quaternion.slerp(neutral.quaternion.clone().set(-neutral.quaternion.x,neutral.quaternion.y,-neutral.quaternion.z,neutral.quaternion.w),smooth((place.local-13.5)/.232))
        }
        pair.track.seek(place.local)
        pair.lock.apply(place.local)
        pair.actor.root.getWorldPosition(pair.ink.uniforms.foot.value)
      }
      this.direct(order,t,selected,dt)
    }else if(this.viewMode==='inspect'){
      this.showPose(pose)
      if(this.measurePortrait){
        if(pose<0||pose>=13.96)this.fitPortrait()
        this.measurePortrait=false
      }
      if(turn&&this.inspect)this.room.rotation.y-=dt*.537
      this.orbit.update()
    }else{
      this.pollen?.(this.clock)
      this.view.fov=T.MathUtils.radToDeg(2*Math.atan(Math.max(.392,.382/this.view.aspect)))
      this.view.position.set(37.43,3.76,-4.04+Math.sin(this.clock*.472)*.56)
      this.view.lookAt(30,3.151,-4)
      this.view.setViewOffset(this.size.x,this.size.y,0,this.size.y*-.009,this.size.x,this.size.y)
      sight.value.set(30,2.91,-4,1)
      this.view.updateProjectionMatrix()
    }
    let span=2.2
    if(this.viewMode==='live'){
      const half=this.team.length-1
      const a=this.team[0].actor.root.getWorldPosition(this.sunAt)
      a.lerp(this.team[half].actor.root.getWorldPosition(v()),.5)
      span=4.2+half*1.03
    }else if(this.viewMode==='podium'){this.sunAt.set(30,2.95,-4);span=3.45}
    else this.sunAt.set(0,1.04,0)
    this.shadows.render(this.renderer,this.scene,this.sunAt,span)
    this.renderer.render(this.scene,this.view)
    if(!this.wide||this.viewMode!=='live')outline(this.renderer,this.scene,this.view,this.size.x,this.size.y,this.viewMode==='inspect'?1.09:1.)
    if(dt>.045&&dt<.5)this.slow++
    else this.slow=Math.max(0,this.slow-1)
    if(this.slow>20&&this.ratio>.82){
      this.ratio=Math.max(.82,this.ratio*.84)
      this.renderer.setPixelRatio(this.ratio)
      this.slow=0
    }
  }
}
