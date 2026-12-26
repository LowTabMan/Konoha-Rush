import * as T from 'three'
import {shadeMap,shadeMatrix,shadeStep,shadeCode} from './shadow'

/** One shared cel response for skinned bodies. Ink is stored as linear RGBA in glTF COLOR_0. */
const vertex=`
#include <common>
#include <skinning_pars_vertex>
varying vec3 tint;
varying vec3 worldN;
varying vec3 localP;
varying vec3 at;
void main(){
  #include <beginnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  worldN=normalize(mat3(modelMatrix)*objectNormal);
  at=(modelMatrix*vec4(transformed,1.)).xyz;
  localP=position;
  tint=color.rgb;
  gl_Position=projectionMatrix*viewMatrix*vec4(at,1.);
}`
const fragment=`
varying vec3 tint;
varying vec3 worldN;
varying vec3 localP;
varying vec3 at;
uniform vec3 foot;
uniform vec4 sight;
uniform float time;
${shadeCode}
float hash2(vec2 p){
  vec3 c=fract(p.xyx*vec3(.1013,.11369,.13787));
  c+=dot(c,c.yzx+19.19);
  return fract((c.x+c.y)*c.z);
}
float fibre(vec2 p){
  vec2 i=floor(p);vec2 f=fract(p);
  f=f*f*(3.-2.*f);
  return mix(mix(hash2(i),hash2(i+vec2(1.,0.)),f.x),mix(hash2(i+vec2(0.,1.)),hash2(i+1.),f.x),f.y);
}
void main(){
  vec3 delta=cameraPosition-at;
  float dist=length(delta);
  vec3 v=delta/max(dist,.001);
  vec3 n=normalize(worldN)*(gl_FrontFacing?1.:-1.);
  vec3 key=normalize(vec3(.497,.857,-.274));
  float sun=dot(n,key);
  float edge=1.-abs(dot(n,v));
  vec3 c=tint;
  #ifdef HERO
    float occluding=shadeCoverage(at,n,sun);
    vec3 shade=mix(vec3(.504,.475,.638),vec3(.889,.86,.909),smoothstep(-.277,-.245,sun));
    shade=mix(shade,vec3(1.23,1.146,1.025),smoothstep(.34,.36,sun));
    shade+=max(0.,dot(n,normalize(vec3(-.2,.6,.73))))*.049;
    c=tint*shade*mix(vec3(1.),vec3(.72,.708,.824),smoothstep(.15,.83,occluding));
    c+=vec3(.31,.185,.092)*smoothstep(.785,.996,edge)*smoothstep(-.56,.74,sun)*(1.-occluding*.7);
    c*=1.-.45*smoothstep(.902,.987,edge);
    c=c/(1.+max(c-vec3(.712),vec3(0.))*.61);
  #else
    // Fade geometry that would fill the lens at a post, trunk or balcony.
    vec3 axis=sight.xyz-cameraPosition;
    float depth=length(axis);
    axis/=max(depth,.01);
    float ahead=dot(axis,-delta);
    float radial=length(delta+axis*ahead);
    float nearFade=(1.-smoothstep(.74,1.42,dist));
    #ifdef CEDAR
      float tunnel=1.-smoothstep(1.65,2.4,radial);
      float nearDist=1.5;
    #else
      float tunnel=1.-smoothstep(.82,1.21,radial);
      float nearDist=1.04;
    #endif
    if(sight.w>0.){
      nearFade=max(nearFade,tunnel*smoothstep(nearDist,nearDist+.56,depth-ahead));
    }
    float grain=fract(52.982*.999*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
    if(nearFade>.0&&nearFade>grain) discard;
    vec2 g=at.xz+.48*at.y*vec2(-.73,.941);
    float dap=sin(1.24*g.x+sin(2.91*g.y))+.6*sin(3.3*g.x-1.6*g.y)+.56*cos(2.22*g.y+sin(g.x*2.7));
    float f=fibre(g*3.4+sin(g.yx*3.7)*.15);
    float light=smoothstep(-.343,.384,dap+f*.81-.4);
    // The fibres travel with the cedar as the limb flexes. Sunlight stays in world space.
    vec2 wood=localP.xz*vec2(2.4,12.)+localP.y*vec2(-1.85,.29);
    if(abs(n.y)<.54)wood=vec2(12.7*(localP.x-localP.z*.712),1.48*localP.y);
    float grain0=fibre(wood+vec2(f,f*.34));
    float speck=fibre((localP.xz+.48*localP.y*vec2(-.73,.941))*26.);
    float fleck=smoothstep(.59,.77,grain0+.41*(speck-.5));
    float bark=step(tint.g*.866,tint.r);
    float rim=fibre(g*7.1+at.y);
    float varnish=mix(.88,1.118,rim)+.078*(speck-.464);
    float resin=(.81+grain0*.29+fleck*.13);

    vec3 shade=mix(vec3(.29,.442,.59),vec3(1.53,1.56,1.03),smoothstep(-.452,.95,sun));
    c=tint*shade*mix(vec3(.57,.71,.805),vec3(1.52,1.37,1.11),light);
    c*=mix(varnish,resin,bark);
    #ifdef TRUNK
      vec2 uv=vec2(localP.x-localP.z*.683,localP.y)*vec2(12.1,1.3);
      float bend=fibre(uv*vec2(.34,.48));
      float streak=fibre(uv+vec2(2.34*bend,.43*grain0));
      float etch=fibre(uv*vec2(3.2,2.38)+vec2(streak*1.72+bend*3.,.78*grain0));
      float split=smoothstep(.32,.477,.68*etch+.32*streak);
      float flank=smoothstep(.60,.74,streak*.67+etch*.33);
      vec3 ridges=mix(vec3(.422,.39,.453),vec3(1.19,1.16,1.03),split);
      ridges*=.782+.428*streak+flank*.729;
      vec3 cedar=tint*vec3(1.43,1.19,1.28)*mix(vec3(.62,.76,.98),vec3(1.71,1.42,.97),light);
      c=mix(c,cedar,.37)*ridges;
      c+=vec3(.125,.091,.052)*flank*light;
    #else
      float mottled=.55*grain0+.3*rim+.15*speck;
      float blades=smoothstep(.547,.723,mottled)*max(0.,sun);
      float nearWood=(1.-smoothstep(8.,32.,dist));
      c*=1.+nearWood*(.61*(mottled-.46)+.236*blades);
      c+=nearWood*(1.-bark)*vec3(.193,.251,.04)*blades*light;
    #endif
    c+=vec3(.073,.057,.014)*smoothstep(.68,.969,edge)*light*max(sun,0.);
    if(dist<28.){
      float occlusion=shadeCoverage(at,n,sun);
      c*=mix(vec3(1.),vec3(.247,.288,.419),occlusion);
    }
    #ifdef ROAD
      float above=foot.y-at.y;
      float dark=exp(-6.9*dot(at.xz-foot.xz,at.xz-foot.xz))*smoothstep(.04,.44,above)*(1.-smoothstep(.9,1.78,above));
      c*=1.-.67*dark;
    #endif
    #ifdef GLOW
      c=tint*(1.4+.58*sin(time*3.+at.x*11.+at.y*3.));
    #endif
    float mist=sight.w<0.?smoothstep(57.,172.,dist+max(0.,5.-at.y)*1.92):smoothstep(6.,43.,dist);
    vec3 air=mix(vec3(.042,.213,.246),vec3(.404,.708,.781),smoothstep(4.,54.,dist));
    if(sight.w>=0.)mist=.82*smoothstep(6.,49.,dist)+.18*smoothstep(35.,90.,dist);
    #ifdef RIDGE
      c=mix(c,tint*vec3(1.19,1.04,.94),.48);
      mist*=.59;
    #endif
    c=mix(c,air,.96*mist);
  #endif
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
}`
export const clockUniform={value:0}
export const sight={value:new T.Vector4()}
export function paint(style:'HERO'|'ROAD'|'CEDAR'|'RIDGE'|'TRUNK'|'GLOW'){
  return new T.ShaderMaterial({name:'Ink • '+style,vertexShader:vertex,fragmentShader:fragment,
    defines:{[style]:1},side:T.DoubleSide,vertexColors:true,
    uniforms:{foot:{value:new T.Vector3(-100,0,0)},time:clockUniform,sight,shadeMap,shadeMatrix,shadeStep}})
}
export const heroPaint=paint('HERO'),barkPaint=paint('CEDAR'),ridgePaint=paint('RIDGE'),trunkPaint=paint('TRUNK'),dustPaint=paint('GLOW')
heroPaint.stencilWrite=true
heroPaint.stencilRef=1
heroPaint.stencilZPass=T.ReplaceStencilOp
export const shaftPaint=new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true,transparent:true,
  blending:T.AdditiveBlending,opacity:.37,depthWrite:false,forceSinglePass:true})

/** Split long background meshes into cullable index ranges. No reduction of foreground geometry. */
export function forestChunks(mesh:T.Mesh) {
  const geo=mesh.geometry, pos=geo.getAttribute('position'),idx=geo.getIndex()
  if(!idx||pos.count<10000)return
  const cells=new Map<string,number[]>()
  for(let i=0;i<idx.count;i+=3) {
    const a=idx.getX(i)
    const key=Math.floor(pos.getX(a)/12)+'/'+Math.floor(pos.getZ(a)/18)
    let list=cells.get(key)
    if(!list)cells.set(key,list=[])
    list.push(a,idx.getX(i+1),idx.getX(i+2))
  }
  if(cells.size<2)return
  const parent=mesh.parent!
  const p=new T.Vector3()
  for(const indices of cells.values()) {
    const g=new T.BufferGeometry()
    for(const [name,attr] of Object.entries(geo.attributes))g.setAttribute(name,attr)
    g.setIndex(indices)
    const box=new T.Box3()
    for(const i of indices)box.expandByPoint(p.fromBufferAttribute(pos,i))
    g.boundingSphere=box.getBoundingSphere(new T.Sphere())
    const part=new T.Mesh(g,mesh.material)
    part.position.copy(mesh.position);part.quaternion.copy(mesh.quaternion);part.scale.copy(mesh.scale)
    part.name=mesh.name+'-slice'
    parent.add(part)
  }
  parent.remove(mesh)
}


/** A sky painted in direction space, so distant clouds stay put through a dolly. */
export function cloudDome() {
  const globe=new T.Mesh(new T.SphereGeometry(1,36,22),new T.ShaderMaterial({
    side:T.BackSide,depthTest:true,depthWrite:false,
    vertexShader:`
      varying vec3 ray;
      void main(){
        ray=position;
        vec4 at=projectionMatrix*vec4(mat3(viewMatrix)*ray,1.);
        gl_Position=at.xyww;
      }`,
    fragmentShader:`
      varying vec3 ray;
      ${fragment.slice(fragment.indexOf('float hash2('),fragment.indexOf('void main()'))}
      void main(){
        vec3 n=normalize(ray);
        float h=clamp(n.y,0.,1.);
        vec3 air=mix(vec3(.459,.769,.874),vec3(.065,.371,.786),smoothstep(.0,.68,h));
        vec2 p=n.xz*(2.3/(h+.241));
        float f=fibre(p);
        float x=.57*f+.28*fibre(p*2.35+f)+.115*fibre(p*6.712)+.045*fibre(p*13.9);
        float lit=smoothstep(.53,.648,x);
        vec3 clouds=mix(vec3(.712,.839,.924),vec3(1.0,1.0,.963),smoothstep(.56,.60,x));
        vec3 sky=mix(air,clouds,lit*smoothstep(.025,.219,h));
        vec3 mist=mix(vec3(.19,.427,.486),vec3(.459,.769,.874),smoothstep(-.44,0.,n.y));
        vec3 c=mix(mist,sky,smoothstep(-.03,.095,n.y));
        c+=vec3(.47,.279,.124)*pow(max(0.,dot(n,normalize(vec3(.49,.85,-.27)))),8.);
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }`
  }))
  globe.name='Clouds beyond the cedars'
  globe.frustumCulled=false
  globe.renderOrder=10
  return globe
}
