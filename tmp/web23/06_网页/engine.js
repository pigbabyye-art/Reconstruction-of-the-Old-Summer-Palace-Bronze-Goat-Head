'use strict';
// The main view, the orthographic shadow map, and the ID picker share one set of buffers.
async function createEngine(canvas,model,progress){
 const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,premultipliedAlpha:false});
 if(!gl)throw Error('当前浏览器未启用 WebGL 2。请使用开启图形加速的浏览器。');
 const vertex=String.raw`#version 300 es
 layout(location=0) in vec3 position; layout(location=1) in vec3 normal;
 layout(location=2) in vec2 texcoord; layout(location=3) in vec4 tangent;
 uniform mat4 vp; uniform vec3 shift; uniform float size;
 out vec3 world; out vec3 N;out vec2 st;out vec4 T;
 void main(){st=texcoord;T=tangent;world=position+shift;N=normal;gl_Position=vp*vec4(world,1.);gl_PointSize=size;}`;
 const surface=String.raw`#version 300 es
 precision highp float;
 in vec3 world; in vec2 st; in vec4 T; in vec3 N;
 uniform vec3 eye,light,base; uniform float power,roughness,metallic,highlight,plane;
 uniform bool mapped,ortho;uniform vec3 viewDir;
 uniform highp sampler2D pigment,relief,surfaceData,ambientData;
 uniform float reliefScale,aoPower;
 uniform mat4 lightVP;uniform highp sampler2DShadow depth;
 out vec4 outColor;
 float visibility(vec3 p,vec3 normal){
   vec3 uv=(lightVP*vec4(p+.0016*normal,1.)).xyz*.5+.5;
   if(any(greaterThan(abs(uv.xy-.5),vec2(.499))))return 1.;
   float s=0.;
   for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
     s+=texture(depth,vec3(uv.xy+vec2(i,j)*.00075,uv.z-.00018));
   return s/9.;
 }
 vec3 key(vec3 n,vec3 v,vec3 l,vec3 f0,float r,vec3 albedo,float metal){
   // GGX / Schlick with a nonzero minimum light size.
   vec3 h=normalize(v+l);
   float nv=clamp(dot(n,v),.01,1.),nl=max(dot(n,l),0.),nh=clamp(dot(n,h),0.,1.);
   float a=r*r,b=a*a,d=nh*nh*(b-1.)+1.,k=.5*a;
   vec3 F=f0+(1.-f0)*pow(1.-clamp(dot(h,v),0.,1.),5.);
   vec3 spec=F*b/(4.*d*d*mix(nv,1.,k)*mix(nl,1.,k));
   return (albedo*(1.-metal)*(1.-F)+spec)*nl;
 }
 float panel(vec3 w,vec3 axis,vec2 size,float blur){
   // Area of a virtual softbox on the reflection hemisphere.
   vec3 c=normalize(axis),right=normalize(cross(vec3(0,1,0),c)),up=cross(c,right);
   vec2 d=abs(vec2(dot(w,right),dot(w,up)));
   vec2 edges=1.-smoothstep(size-blur,size+blur,d);
   return edges.x*edges.y*smoothstep(.10,.66,dot(c,w));
 }
 vec3 room(vec3 w,float r){
   float blur=.16+.71*r*r;
   vec3 env=mix(vec3(.115,.084,.068),vec3(.39,.425,.47),smoothstep(-.5,.8,w.y));
   env*=1.-.69*(1.-smoothstep(.06,.11+blur,abs(w.y+.19)));
   env+=vec3(2.52,2.16,1.91)*panel(w,vec3(-1.1,.56,.30),vec2(.28,.57),blur);
   env+=vec3(1.87,1.77,1.78)*panel(w,vec3(.93,.43,.15),vec2(.20,.50),blur);
   env+=vec3(.97,1.08,1.22)*panel(w,vec3(-.11,.93,-.41),vec2(.80,.33),blur);
   env+=vec3(.75,.57,.41)*panel(w,vec3(-.27,-.62,.69),vec2(.45,.17),blur);
   return mix(env,vec3(.45,.38,.34),r*r*.88);
 }
 vec3 display(vec3 x){
   // Soft shoulder before linear RGB to sRGB conversion.
   vec3 d=max(x-.55,vec3(0.));
   vec3 y=min(x,vec3(.55))+.45*d/(.45+d);
   return mix(12.92*y,1.055*pow(max(y,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),y));
 }
 void main(){
   if(plane>.5){
    float shadow=1.-visibility(world,vec3(0,1,0));
    float r=length(world.xz*vec2(1.,1.12));
    float edge=1.-smoothstep(.48,1.54,r);
    float foot=length(max(abs(world.xz)-vec2(.644,.514),vec2(0.)));
    float contact=.57*exp(-foot*14.)+.23*exp(-foot*4.);
    outColor=vec4(.014,.032,.03,edge*min(.92,.12+.35*shadow+contact));
    return;
   }
   vec3 normal=normalize(N),n=normal,v=ortho?viewDir:normalize(eye-world);
   vec3 albedo=base;
   float r=roughness,m=metallic,ao=1.;
   if(mapped){
    albedo*=texture(pigment,st).rgb;
    vec3 maps=texture(surfaceData,st).rgb;
    r*=maps.g;
    m*=maps.b;
    ao=mix(1.,texture(ambientData,st).r,aoPower);
    vec3 detail=texture(relief,st).xyz*2.-1.;
    detail.xy*=reliefScale;
    vec3 t=normalize(T.xyz-normal*dot(T.xyz,normal));
    vec3 b=cross(normal,t)*sign(T.w);
    n=normalize(mat3(t,b,normal)*detail);
   }
   r=clamp(r,.07,1.);
   vec3 f0=mix(vec3(.042),albedo,m);
   float s=visibility(world,normal),nv=clamp(dot(n,v),0.,1.);
   vec3 c=key(n,v,light,f0,sqrt(r*r+.126),albedo,m)*vec3(1.12,1.025,.91)*power*s;
   c+=key(n,v,normalize(vec3(.86,.26,.74)),f0,max(.57,r),albedo,m)*vec3(.205,.218,.242);
   c+=key(n,v,normalize(vec3(.74,.82,-1.)),f0,max(.46,r),albedo,m)*vec3(.66,.69,.73);
   c*=mix(.74,1.,ao);
   vec3 R=reflect(-v,n);
   float sky=.5+.5*n.y;
   vec3 F=f0+(max(vec3(1.-r),f0)-f0)*pow(1.-nv,5.);
   vec3 reflected=room(R,r)*F*(1.-.38*r*r);
   vec3 fill=albedo*(1.-m)*mix(vec3(.185,.16,.146),vec3(.36,.39,.41),sky);
   c+=(reflected+fill)*ao;
   c*=mix(.80,1.,s)*mix(.64,1.,smoothstep(0.,.08,world.y));
   c+=vec3(.105,.052,.015)*highlight;
   outColor=vec4(display(max(c,vec3(0.))),1.);
 }
`;
 function compile(fragment){
  const program=gl.createProgram();
  for(const [type,src] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
   const sh=gl.createShader(type);gl.shaderSource(sh,src);gl.compileShader(sh);
   if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
   gl.attachShader(program,sh);gl.deleteShader(sh);
  }
  gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  const loc={};for(let j=0;j<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);j++){
   const u=gl.getActiveUniform(program,j);loc[u.name]=gl.getUniformLocation(program,u.name);
  }
  return {program,...loc};
 }
 const paint=compile(surface),plain=compile('#version 300 es\n precision highp float;uniform vec4 tint;out vec4 c;void main(){c=tint;}'),
 depth=compile('#version 300 es\n precision highp float;void main(){}');
 function buffer(kind,a){
  const b=gl.createBuffer();gl.bindBuffer(kind,b);gl.bufferData(kind,a,gl.STATIC_DRAW);return b;
 }
 function upload(m){
  m.vao=gl.createVertexArray();gl.bindVertexArray(m.vao);
  [m.pos,m.norm,m.uv,m.tangent].forEach((v,i)=>{if(!v)return;buffer(gl.ARRAY_BUFFER,v);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,[3,3,2,4][i],gl.FLOAT,false,0,0);});
  m.elements=buffer(gl.ELEMENT_ARRAY_BUFFER,m.indices);
  m.bytes=m.indices.BYTES_PER_ELEMENT;m.type=[0,gl.UNSIGNED_BYTE,gl.UNSIGNED_SHORT,0,gl.UNSIGNED_INT][m.bytes];
  gl.bindVertexArray(null);return m;
 }
 const parts=model.geometries.map(upload),ground=upload({pos:new Float32Array([-2,-.003,-2,2,-.003,-2,2,-.003,2,-2,-.003,2]),indices:new Uint16Array([0,1,2,2,3,0])});
 const demos=window.HORNS.horns.map(h=>{const d=hornDemo(h);for(const k of ['skin','rings','spine','handles','dots'])upload(d[k]);return d});
 const aniso=gl.getExtension('EXT_texture_filter_anisotropic');
 function texture(image,srgb=false){
  const handle=gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,handle);
  if(image instanceof Uint8Array){
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,image);
  }else{
   gl.texImage2D(gl.TEXTURE_2D,0,srgb?gl.SRGB8_ALPHA8:gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,image);
  }
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  if(aniso)gl.texParameterf(gl.TEXTURE_2D,aniso.TEXTURE_MAX_ANISOTROPY_EXT,min(4,gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  gl.generateMipmap(gl.TEXTURE_2D);
  if(gl.getError()!==gl.NO_ERROR)throw Error('贴图上传失败，请检查图形内存。');
  return handle;
 }
 gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
 // glTF UVs and embedded PNG bytes both start at top left. Do not invert either one.
 gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
 const white=texture(new Uint8Array([255,255,255,255])),smooth=texture(new Uint8Array([128,128,255,255]));
 const colors=new Set(model.geometries.flatMap(m=>m.finishes.map(f=>f.maps[0])));
 const textures=[];
 for(const [i,blob] of model.images.entries()){
  let image,url;
  try{
   if(window.createImageBitmap){
    image=await createImageBitmap(blob,{colorSpaceConversion:'none',premultiplyAlpha:'none'});
   }else{
    url=URL.createObjectURL(blob);image=new Image();image.src=url;await image.decode();
   }
   textures.push(texture(image,colors.has(i)));
   progress(i+1,model.images.length);
  }finally{
   image?.close?.();
   if(url)URL.revokeObjectURL(url);
  }
 }
 model.images.length=0;
 const bound=[];
 function bind(slot,id){
  const handle=textures[id]||(slot===1?smooth:white);
  if(bound[slot]===handle)return;
  gl.activeTexture(gl.TEXTURE1+slot);
  gl.bindTexture(gl.TEXTURE_2D,handle);
  bound[slot]=handle;
 }
 const shadow=gl.createFramebuffer(),size=2048,tex=gl.createTexture();
 gl.bindTexture(gl.TEXTURE_2D,tex);
 gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,size,size);
 for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
 gl.bindFramebuffer(gl.FRAMEBUFFER,shadow);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,tex,0);gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
 if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('阴影帧缓冲创建失败');
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
 const z3=[0,0,0];
 function shift(m,s){
  if(s.demo||!s.split)return z3;
  return mul(offsets[m.id],s.split);
 }
 function draw(m,mode=gl.TRIANGLES,count=m.indices.length,first=0){
  if(count<=0)return;
  gl.bindVertexArray(m.vao);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,m.elements);
  gl.drawElements(mode,count,m.type,first*m.bytes);
 }
 function wire(m){
  gl.bindVertexArray(m.vao);
  if(!m.lines){
   const ix=m.indices,lines=new ix.constructor(ix.length*2);
   for(let i=0;i<ix.length;i+=3){let j=i*2;lines[j]=lines[j+5]=ix[i];lines[j+1]=lines[j+2]=ix[i+1];lines[j+3]=lines[j+4]=ix[i+2]}
   m.lines=buffer(gl.ELEMENT_ARRAY_BUFFER,lines);
  }
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,m.lines);gl.drawElements(gl.LINES,m.indices.length*2,m.type,0);
 }
 let shadowKey='';
 function render(s,pick=null){
  const w=canvas.width,h=canvas.height,eye=add(s.focus,mul([sin(s.yaw)*cos(s.pitch),sin(s.pitch),cos(s.yaw)*cos(s.pitch)],1.99*s.height));
  const vp=camera(eye,s.focus,w/h,s.height,s.ortho||s.demo,clamp(.032*s.height,.003,.1),24);
  const light=unit([sin(s.angle),.97,cos(s.angle)]),center=[0,1.08,0],lamp=camera(add(center,mul(light,4)),center,1,3.45,true,.2,7);
  const scene=s.demo?parts.filter(m=>m.id===2):parts;
  const key=[s.demo,s.angle,s.split].join('/');
  if(key!==shadowKey){
   gl.bindFramebuffer(gl.FRAMEBUFFER,shadow);gl.viewport(0,0,size,size);gl.clear(gl.DEPTH_BUFFER_BIT);
   gl.useProgram(depth.program);gl.uniformMatrix4fv(depth.vp,false,lamp);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.3,1.7);
   for(const m of scene){gl.uniform3fv(depth.shift,shift(m,s));draw(m)}
   gl.disable(gl.POLYGON_OFFSET_FILL);gl.bindFramebuffer(gl.FRAMEBUFFER,null);shadowKey=key;
  }
  gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  if(pick){
   gl.useProgram(plain.program);gl.uniformMatrix4fv(plain.vp,false,vp);gl.disable(gl.DITHER);
   for(const m of scene){gl.uniform3fv(plain.shift,shift(m,s));gl.uniform4f(plain.tint,m.id/255,0,0,1);draw(m)}
   const pixel=new Uint8Array(4);
   gl.readPixels(...pick,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);gl.enable(gl.DITHER);return pixel[0];
  }
  gl.useProgram(paint.program);gl.uniformMatrix4fv(paint.vp,false,vp);gl.uniformMatrix4fv(paint.lightVP,false,lamp);
  gl.uniform3fv(paint.eye,eye);gl.uniform3fv(paint.light,light);gl.uniform1f(paint.power,s.power);gl.uniform1i(paint.depth,0);
  gl.uniform3fv(paint.shift,z3);gl.uniform1f(paint.plane,0);
  gl.uniform1i(paint.ortho,s.ortho||s.demo);
  gl.uniform3fv(paint.viewDir,unit(sub(eye,s.focus)));
  gl.uniform1i(paint.pigment,1);gl.uniform1i(paint.relief,2);gl.uniform1i(paint.surfaceData,3);gl.uniform1i(paint.ambientData,4);
  function material(m){
   const mat=m.finishes?m.finishes[(s.textured?0:2)+(s.copper?1:0)]:m;
   for(let k=0;k<4;k++)bind(k,mat.maps?.[k]??-1);
   gl.uniform1i(paint.mapped,mat.maps?.some(i=>i>=0)?1:0);
   gl.uniform3fv(paint.base,mat.color);
   gl.uniform1f(paint.reliefScale,mat.normal??1);gl.uniform1f(paint.aoPower,mat.occlusion??1);
   gl.uniform1f(paint.roughness,mat.rough);gl.uniform1f(paint.metallic,mat.metal);
   gl.uniform1f(paint.highlight,s.selected===m.id?.46:0);
  }
  if(s.demo&&s.step<3){
   if(s.step===2)for(const d of demos){material(d.skin);draw(d.skin,gl.TRIANGLES,Math.round(d.steps*s.sweep)*d.n*6)}
   gl.useProgram(plain.program);gl.uniformMatrix4fv(plain.vp,false,vp);gl.uniform3fv(plain.shift,z3);gl.uniform1f(plain.size,9);
   for(const d of demos){
    const it=Math.round(d.steps*s.sweep);
    gl.uniform4f(plain.tint,.98,.84,.53,1);draw(d.spine,gl.LINES);
    if(s.step===1){gl.uniform4f(plain.tint,.55,.85,.78,1);for(let j=0;j<=it;j+=4)draw(d.rings,gl.LINES,d.n*2,j*d.n*2)}
    if(s.step>0){gl.uniform4f(plain.tint,1,.72,.27,1);draw(d.rings,gl.LINES,2*d.n,it*2*d.n)}
    if(s.control){
     gl.disable(gl.DEPTH_TEST);gl.uniform4f(plain.tint,.8,.52,.32,1);draw(d.handles,gl.LINES);
     gl.uniform4f(plain.tint,1,.88,.66,1);draw(d.dots,gl.POINTS);gl.enable(gl.DEPTH_TEST);
    }
   }
   return;
  }
  if(s.wire&&!s.demo){gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,1)}
  for(const m of scene){material(m);gl.uniform3fv(paint.shift,shift(m,s));draw(m)}
  gl.disable(gl.POLYGON_OFFSET_FILL);
  gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
  if(!s.demo&&s.pitch>0&&!s.split){
   gl.uniform3fv(paint.shift,z3);gl.uniform1f(paint.plane,1);draw(ground);
  }
  if(s.wire&&!s.demo){
   gl.useProgram(plain.program);gl.uniformMatrix4fv(plain.vp,false,vp);
   gl.uniform4f(plain.tint,.10,.245,.245,.29);
   for(const m of scene){gl.uniform3fv(plain.shift,shift(m,s));wire(m)}
  }
  gl.disable(gl.BLEND);
 }
 return render;
}

