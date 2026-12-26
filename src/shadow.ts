import * as T from 'three'

const resolution=1536
export const lightDirection=new T.Vector3(.497,.857,-.274).normalize()
export const shadeMap={value:null as T.DepthTexture|null}
export const shadeMatrix={value:new T.Matrix4()}
export const shadeStep={value:1/resolution}

export const shadeCode=`
uniform sampler2D shadeMap;
uniform mat4 shadeMatrix;
uniform float shadeStep;
float shadeCoverage(vec3 point, vec3 norm, float sun){
  vec4 raw=shadeMatrix*vec4(point+norm*(.005+.011*(1.-abs(sun))),1.);
  vec3 p=.5+raw.xyz*.5;
  float r=max(abs(p.x-.5),abs(p.y-.5));
  if(r>=.497||p.z<.002||p.z>.996)return 0.;
  p.z-=.00048;
  float cover=0.;
  // The four half-texel neighbours give a drawn penumbra on the narrow ledges.
  vec2 step0=vec2(shadeStep*.78);
  cover+=step(texture2D(shadeMap,p.xy+step0.xy).x,p.z);
  cover+=step(texture2D(shadeMap,p.xy-step0.xy).x,p.z);
  cover+=step(texture2D(shadeMap,p.xy+vec2(-step0.x,step0.y)).x,p.z);
  cover+=step(texture2D(shadeMap,p.xy+vec2(step0.x,-step0.y)).x,p.z);
  cover+=2.*step(texture2D(shadeMap,p.xy).x,p.z);
  return min(1.,cover*.166667)*(1.-smoothstep(.451,.497,r));
}
`
const casterLayer=3
export function cast(o:T.Object3D){o.layers.enable(casterLayer)}
export class KeyShadow{
  private light=new T.OrthographicCamera(-1,1,1,-1,.3,36)
  private rt=new T.WebGLRenderTarget(resolution,resolution,{depthBuffer:true,stencilBuffer:false})
  private hidden=new T.MeshDepthMaterial({side:T.DoubleSide,colorWrite:false})
  constructor(){
    this.rt.depthTexture=new T.DepthTexture(resolution,resolution,T.UnsignedIntType)
    this.light.layers.set(casterLayer)
    shadeMap.value=this.rt.depthTexture
  }
  render(renderer:T.WebGLRenderer,scene:T.Scene,at:T.Vector3,span:number){
    const c=this.light
    c.left=c.bottom=-span
    c.right=c.top=span
    c.position.copy(at).addScaledVector(lightDirection,17)
    c.lookAt(at);c.updateProjectionMatrix();c.updateMatrixWorld()
    shadeMatrix.value.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)
    const previous=scene.overrideMaterial,background=scene.background
    scene.background=null;scene.overrideMaterial=this.hidden
    renderer.setRenderTarget(this.rt)
    renderer.render(scene,c)
    renderer.setRenderTarget(null)
    scene.overrideMaterial=previous;scene.background=background
  }
}


/** A second, single-pixel silhouette pass. The stencil keeps the ink off eyes and cloth folds. */
const strokeMask={value:new T.Vector2()}
const brush=new T.ShaderMaterial({
  uniforms:{strokeMask},side:T.DoubleSide,
  stencilWrite:true,stencilRef:1,stencilFunc:T.NotEqualStencilFunc,stencilZPass:T.KeepStencilOp,
  depthTest:true,depthWrite:false,
  vertexShader:`
    #include <common>
    #include <skinning_pars_vertex>
    uniform vec2 strokeMask;
    void main(){
      #include <beginnormal_vertex>
      #include <skinbase_vertex>
      #include <skinnormal_vertex>
      #include <begin_vertex>
      #include <skinning_vertex>
      vec3 n=normalMatrix*objectNormal;
      vec4 clip=projectionMatrix*modelViewMatrix*vec4(transformed,1.);
      float size=clamp(1.11-.028*clip.w,.42,1.);
      vec2 brushDir=n.xy/max(.35,length(n.xy));
      clip.xy+=brushDir*strokeMask*clip.w*size;
      gl_Position=clip;
    }`,
  fragmentShader:`
    void main(){
      gl_FragColor=vec4(.023,.016,.034,1.);
      #include <colorspace_fragment>
    }`
})
export function outline(renderer:T.WebGLRenderer,scene:T.Scene,cam:T.Camera,w:number,h:number,thickness:number){
  const mask=cam.layers.mask,background=scene.background,material=scene.overrideMaterial,clear=renderer.autoClear
  renderer.autoClear=false
  scene.overrideMaterial=brush
  scene.background=null
  cam.layers.set(casterLayer)
  strokeMask.value.set(2*thickness/w,2*thickness/h)
  renderer.render(scene,cam)
  renderer.autoClear=clear
  scene.overrideMaterial=material
  scene.background=background
  cam.layers.mask=mask
}
