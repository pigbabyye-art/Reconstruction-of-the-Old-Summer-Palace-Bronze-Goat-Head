'use strict';
// The main view, the orthographic shadow map, and the ID picker share one set of buffers.
function createEngine(canvas,model){
 const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,premultipliedAlpha:false});
 if(!gl)throw Error('当前浏览器未启用 WebGL 2。请使用开启图形加速的浏览器。');
 const vertex=String.raw`#version 300 es
 layout(location=0) in vec3 position; layout(location=1) in vec3 normal;
 uniform mat4 vp; uniform vec3 shift; uniform float size;
 out vec3 world; out vec3 N;out vec3 local;
 void main(){local=position;world=position+shift;N=normal;gl_Position=vp*vec4(world,1.);gl_PointSize=size;}`;
 const surface=String.raw`#version 300 es
 precision highp float;
 in vec3 world; in vec3 local; in vec3 N;
 uniform vec3 eye,light,base; uniform float power,roughness,metallic,highlight,plane;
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
 float grain(vec3 p){
   p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z)-.5;
 }
 vec3 key(vec3 n,vec3 v,vec3 l,vec3 f0,float r,vec3 albedo){
   vec3 h=normalize(v+l);
   float nv=clamp(dot(n,v),.01,1.),nl=max(dot(n,l),0.),nh=max(dot(n,h),0.);
   float a=r*r,b=a*a,d=nh*nh*(b-1.)+1.,k=.5*a;
   vec3 F=f0+(1.-f0)*pow(1.-max(dot(h,v),0.),5.);
   vec3 spec=F*b/(4.*d*d*mix(nv,1.,k)*mix(nl,1.,k));
   return (albedo*(1.-metallic)*(1.-F)+spec)*nl;
 }
 void main(){
   if(plane>.5){
    float shadow=1.-visibility(world,vec3(0,1,0));
    float r=length(world.xz*vec2(1.,1.12));
    float edge=1.-smoothstep(.48,1.54,r);
    outColor=vec4(.017,.035,.03,edge*(.22+.42*shadow+.33*exp(-r*r*2.)));
    return;
   }
   vec3 n=normalize(N),v=normalize(eye-world);
   float micro=grain(floor(local*650.)),fine=grain(floor(local*210.));
   float tilt=.022*micro;
   n=normalize(n+vec3(tilt,.015*fine,-tilt));
   vec3 albedo=base*(1.+.046*micro+.043*fine+.02*sin(dot(local,vec3(33.,26.,17.))));
   float r=clamp(roughness+.033*fine,.23,.9);
   vec3 f0=mix(vec3(.042),albedo,metallic);
   float s=visibility(world,n);
   float nv=max(dot(n,v),.0);
   vec3 c=key(n,v,light,f0,r,albedo)*vec3(1.34,1.23,1.08)*power*s;
   c+=key(n,v,normalize(vec3(.76,.35,.60)),f0,max(.5,r),albedo)*vec3(.22,.28,.30);
   c+=key(n,v,normalize(vec3(.74,.72,-1.)),f0,max(.44,r),albedo)*vec3(.92,1.04,1.05);
   vec3 R=reflect(-v,n);
   float sky=.5+.5*n.y;
   float panel=pow(max(0.,dot(R,normalize(vec3(-.65,.74,.4)))),7.)
     +.7*pow(max(0.,dot(R,normalize(vec3(.95,.16,-.45)))),12.);
   vec3 env=mix(vec3(.08,.078,.058),vec3(.43,.51,.54),sky)+vec3(1.2,1.03,.85)*panel;
   c+=env*mix(f0,vec3(.8),pow(1.-nv,4.))*(1.-.48*r);
   c+=albedo*mix(vec3(.085,.079,.062),vec3(.30,.36,.38),sky)*(1.-.72*metallic);
   c*=mix(.75,1.,s)*mix(.67,1.,smoothstep(0.,.075,world.y));
   c+=vec3(.16,.084,.022)*highlight;
   c+=vec3(.34,.48,.43)*pow(1.-nv,3.)*(.25+.55*sky);
   c=c*(1.+c*.11)/(1.+c*.79);
   outColor=vec4(pow(max(c,vec3(0.)),vec3(1./2.2)),1.);
 }`;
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
  [m.pos,m.norm].forEach((v,i)=>{if(!v)return;buffer(gl.ARRAY_BUFFER,v);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,3,gl.FLOAT,false,0,0);});
  m.elements=buffer(gl.ELEMENT_ARRAY_BUFFER,m.indices);
  m.bytes=m.indices.BYTES_PER_ELEMENT;m.type=[0,gl.UNSIGNED_BYTE,gl.UNSIGNED_SHORT,0,gl.UNSIGNED_INT][m.bytes];
  gl.bindVertexArray(null);return m;
 }
 const parts=model.geometries.map(upload),ground=upload({pos:new Float32Array([-2,-.003,-2,2,-.003,-2,2,-.003,2,-2,-.003,2]),indices:new Uint16Array([0,1,2,2,3,0])});
 const demos=window.HORNS.horns.map(h=>{const d=hornDemo(h);for(const k of ['skin','rings','spine','handles','dots'])upload(d[k]);return d});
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
 const copper=parts.find(m=>m.name==='copper'),shade=parts.find(m=>m.name==='shade');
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
  function material(m){
   const b=s.copper&&[6,7,9].includes(m.id);
   const mat=b?((m.name==='fold'?shade:copper)??m):m;
   gl.uniform3fv(paint.base,mat.color);
   gl.uniform1f(paint.roughness,mat.rough);gl.uniform1f(paint.metallic,mat.metal);gl.uniform1f(paint.highlight,s.selected===m.id ? .46 : 0);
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

