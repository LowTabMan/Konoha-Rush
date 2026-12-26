import * as T from 'three'
import {shadeMap,shadeStep,shadeMatrix,shadeCode} from './shadow'

const palette=['#edaf42','#d1d9e3','#c07447']
function tone(color:string,metalness=.1){
  return new T.MeshStandardMaterial({color,roughness:.74,metalness})
}
function barrel(parent:T.Group,r:number,h:number,y:number,color:string,metal=.08,base=r) {
  const geo=new T.CylinderGeometry(r,base,h,64)
  const mat=tone(color,metal)
  const disc=new T.Mesh(geo,mat)
  disc.position.y=y+h*.5
  parent.add(disc)
  return disc
}
function cap(tint:string) {
  return new T.ShaderMaterial({
    uniforms:{shadeMap,shadeMatrix,shadeStep,base:{value:new T.Color(tint)}},
    vertexShader:`
      varying vec3 at;
      void main(){
        at=(modelMatrix*vec4(position,1.)).xyz;
        gl_Position=projectionMatrix*viewMatrix*vec4(at,1.);
      }
    `,
    fragmentShader:`
      varying vec3 at;
      uniform vec3 base;
      ${shadeCode}
      void main(){
        float penumbra=shadeCoverage(at,vec3(0.,1.,0.),.9);
        vec3 col=base*mix(1.11,.36,penumbra);
        gl_FragColor=vec4(col,1.);
        #include <colorspace_fragment>
      }
    `
  })
}
function crest(m:T.Group,height:number,r:number,tone0:string){
  const symbol=(pts:T.Vector3[])=>{
    const mesh=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),24,.011,5,false),tone(tone0,.24))
    m.add(mesh)
  }
  const pos=(u:number,z:number)=>new T.Vector3(.73-r*r*u*u*.53,height+r*z,-r*u)
  symbol(Array.from({length:34},(_,i)=>{
    const a=2.58*Math.PI*i/33+.76
    const l=.121+i/40.
    return pos(.074+l*Math.cos(a),.04+l*Math.sin(a))
  }))
  symbol([pos(-.64,.15),pos(-1.11,-.72),pos(-.23,-.76)])
  symbol([pos(.44,.55),pos(1.08,1.08)])
}
export function pedestal(place:number,h:number,origin:T.Vector3) {
  const m=new T.Group()
  m.position.copy(origin)
  barrel(m,.716,h,0,'#1c3031')
  barrel(m,.752,.048,0,'#131d1e',.16,.773)
  barrel(m,.742,.025,.048,palette[place],.28)
  barrel(m,.748,.064,h-.05,'#141e22',.18,.715)
  barrel(m,.742,.049,h+.014,palette[place],.29)
  barrel(m,.737,.006,h+.063,'#061b1e')
  const cover=new T.Mesh(new T.CircleGeometry(.697,64),cap(palette[place]))
  cover.rotation.x=-Math.PI*.5;cover.position.y=h+.0691
  m.add(cover)
  if(place!==2)crest(m,h*.52,place===0?.178:.117,palette[place])
  return m
}

export function celebration(where:T.Group){
  const stage=new T.Group()
  where.add(stage)
  const rail=(a:number[],b:number[],r:number,col:string)=>{
    const v=new T.Vector3().fromArray(a),w=new T.Vector3().fromArray(b)
    const line=new T.Mesh(new T.CylinderGeometry(r,r*1.03,w.distanceTo(v),10),tone(col))
    line.position.copy(v).lerp(w,.5)
    line.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),w.sub(v).normalize())
    stage.add(line)
    return line
  }
  const tints=['#885136','#ad7541','#a36a39','#b67843','#975f35']
  for(let i=0;i<18;i++){
    const row=new T.Mesh(new T.BoxGeometry(.257,.171,10.04),tone(tints[i%5]))
    row.position.set(-2.87+i*.265,-.089,0);stage.add(row)
  }
  for(const z of [-4.62,-2.36,0,2.36,4.62]){
    rail([-2.63,-3,z],[-.65,-.18,z],.112,'#583126')
    rail([-2.63,-.18,z],[1.73,-.18,z],.142,'#744326')
    rail([-2.43,-4,z],[-2.43,.97,z],.091,'#593d2e')
    rail([-2.43,.863,z],[-2.43,.933,z],.107,'#e1ab52')
  }
  for(const y of [.205,.818])rail([-2.43,y,-4.88],[-2.43,y,4.88],.067,'#83512b')
  for(const s of [-1,1]){
    const z=3.455*s
    rail([-1.9,-1.041,z],[-1.9,4.09,z],.071,'#a63325')
    rail([-1.9,3.886,z],[-1.9,3.97,z],.094,'#edae4d')
    rail([-1.9,3.64,z-.61],[-1.9,3.64,z+.61],.04,'#5e3d29')
    const cloth=new T.PlaneGeometry(.963,1.91,8,17)
    const p=cloth.getAttribute('position')
    for(let i=0;i<p.count;i++){
      const j=1.-p.getY(i)
      p.setZ(i,.081*Math.sin(6*j+3*p.getX(i))*j+.065*j*j)
      p.setX(i,p.getX(i)+Math.sin(j*3.23)*.059)
    }
    cloth.computeVertexNormals()
    const banner=new T.Mesh(cloth,tone('#ce3823'))
    banner.material.side=T.DoubleSide
    banner.position.set(-1.753,2.65,z);banner.rotation.y=Math.PI/2;stage.add(banner)
    const medal=new T.Group()
    medal.position.set(-2.223,2.72,z)
    crest(medal,0,.249,'#f5cb77')
    stage.add(medal)
  }
  // Individually tumbling, folded leaves, drawn together in a single instanced pass.
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute([-.096,0,0,-.013,.011,.036,0,.024,0,.091,0,0,-.021,.001,-.034],3))
  geo.setIndex([0,1,2,1,3,2,3,4,2,2,4,0])
  geo.computeVertexNormals()
  const leaves=new T.InstancedMesh(geo,new T.MeshBasicMaterial({side:T.DoubleSide}),137)
  leaves.frustumCulled=false
  for(let i=0;i<leaves.count;i++)leaves.setColorAt(i,new T.Color(['#e78927','#fecc55','#c7ac38','#ffd771','#d75126'][i%5]))
  stage.add(leaves)
  const leaf=new T.Object3D()
  return (time:number)=>{
    for(let i=0;i<leaves.count;i++){
      const wobble=time*(1.72+.35*Math.cos(i))+i*3.932
      const t=((i*.174513+time*(.118+.064*Math.sin(i)))%1)
      const x=-1.98+Math.sin(i*3.711)*2.65+.74*Math.cos(wobble*.64)
      const z=4.96*Math.sin(i*1.891)+Math.sin(wobble)*.321
      const fade=Math.min(1,.35+Math.abs(z)*.49)
      leaf.position.set(x,5.46-5.31*t+.09*Math.sin(wobble),z)
      leaf.scale.setScalar((.57+.38*Math.cos(2.6*i))*Math.min(1,8*t,11*(1-t))*fade)
      leaf.rotation.set(wobble,Math.cos(wobble)*1.32,i*3.3+time*.72)
      leaf.updateMatrix()
      leaves.setMatrixAt(i,leaf.matrix)
    }
    leaves.instanceMatrix.needsUpdate=true
  }
}
