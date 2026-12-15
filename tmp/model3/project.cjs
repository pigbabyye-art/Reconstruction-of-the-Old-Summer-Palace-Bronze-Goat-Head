const {chromium}=require('/Users/pigbaby/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')
const {pathToFileURL}=require('url'),path=require('path'),fs=require('fs');
(async()=>{
let browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-component-update','--disable-sync','--disable-default-apps','--no-first-run','--enable-unsafe-swiftshader']});
try{
const p=await browser.newPage();await p.route(/^https?:/,r=>r.abort());
await p.goto(pathToFileURL(path.resolve('第二次审核.html')).href)
await p.addScriptTag({content:'(function(){'+fs.readFileSync('06_网页/geometry.js','utf8')+';window.unpack=unpack})()'})
const res=await p.evaluate(async({src,svg})=>{
const parts=unpack(src).geometries;
const c=document.createElement('canvas'),d=document.createElement('canvas');
const gl=c.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true}),ctx=d.getContext('2d',{willReadFrequently:true});
const prog=gl.createProgram();
for(let [k,text] of [[gl.VERTEX_SHADER,'layout(location=0) in vec3 pos; uniform mat3 M; void main(){gl_Position=vec4((M*(pos-vec3(0.,1.,0.))).xy,0.,1.);}'],[gl.FRAGMENT_SHADER,'precision highp float;out vec4 color;void main(){color=vec4(1.);}']]){
 const s=gl.createShader(k);gl.shaderSource(s,'#version 300 es\n'+text);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(prog,s)
}
gl.linkProgram(prog);gl.useProgram(prog);gl.enableVertexAttribArray(0);const loc=gl.getUniformLocation(prog,'M')
const attr=gl.createBuffer(),ib=gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER,attr);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);
let list=[];
for(let [name,x,y] of [['正面',[1,0,0],[0,1,0]],['背面',[-1,0,0],[0,1,0]],['左侧',[0,0,-1],[0,1,0]],['右侧',[0,0,1],[0,1,0]],['俯视',[1,0,0],[0,0,-1]],['仰视',[1,0,0],[0,0,1]]]){
 let w=800,h=y[1]?1000:640;c.width=d.width=w;c.height=d.height=h;gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT)
 gl.uniformMatrix3fv(loc,false,x.flatMap((a,i)=>[a*1000/w,y[i]*1000/h,0]));
 for (let obj of parts){gl.bufferData(gl.ARRAY_BUFFER,obj.pos,gl.STATIC_DRAW);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(obj.indices),gl.STATIC_DRAW);gl.drawElements(gl.TRIANGLES,obj.indices.length,gl.UNSIGNED_INT,0)}
 let pixels=new Uint8Array(w*h*4);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels)
 const im=new Image();im.src='data:image/svg+xml;base64,'+svg[name];await im.decode();ctx.drawImage(im,0,0);let a=ctx.getImageData(0,0,w,h).data
 let bands=y[1]?[[0,1000],[0,264],[264,830],[830,1000]]:[[0,640]]
 let stats=bands.map(([start,end])=>{let both=0,either=0,miss=0,add=0;
  for(let y=start;y<end;y++)for(let x=0;x<w;x++){
   let m=pixels[4*((h-1-y)*w+x)+3]>127,g=a[4*(y*w+x)+3]>127;
   both+=m&&g;either+=m||g;miss+=g&&!m;add+=m&&!g;
  }return {start,end,both,either,miss,add,iou:both/either}
 });if(gl.getError())throw Error('WebGL error');list.push({name,stats})
}return list;
},{src:fs.readFileSync('05_建模/未羊坐像_A.glb').toString('base64'),svg:Object.fromEntries(['正面','背面','左侧','右侧','俯视','仰视'].map(name=>[name,fs.readFileSync('03_图纸/可编辑图稿/'+name+'.svg').toString('base64')]))})
console.log(res.map(r=>[r.name,...r.stats.map(s=>s.iou.toFixed(4))]));fs.writeFileSync('05_建模/复核/六向投影.json',JSON.stringify(res,null,2))
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
