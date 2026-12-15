'use strict';
const $=id=>document.getElementById(id), pressed=(id,on)=>$(id).setAttribute('aria-pressed',String(on));
const partInfo=[
 ['材质依据','羊首参照同组马首的红铜，石身与小座参照同园汉白玉。原件的成分及表面状态仍待证实。'],
 ['额面与颊部','M01 · D02　版画可见额鼻走势。另一侧眼眶、面宽为推定。'],
 ['双角','M01 · D01　版画可见两道尖角。根部厚度及前后间距为设计值。'],
 ['耳叶','M01 · D01　近耳下垂，远耳横展。依据画面调整耳尖高差，实际俯仰及厚度推定。'],
 ['口鼻','M01 · D02　据原图缩短眼鼻间距，保留唇线。出水有记载，孔径及内部结构不明。'],
 ['头颈','M01 · D03　版画有颈部横线。后颈接领和具体横线数未获证实。'],
 ['袍身与交领','M02 · D03　文献支持石身主案。交领收束和背部为推定。'],
 ['衣袖与双手','M03 · D04　版画可读高低手势。腕部厚度和手指弯曲为设计值。'],
 ['斜向持物','M01 · D04　依斜视校正伸出方向。握点沿用图纸，器名、截面、材质仍未定。'],
 ['膝前衣褶','M01 · D04　衣袍隆起按高膝解释。不能确证衣下腿姿。'],
 ['座面与上板','M04 · D05　版画可见上沿。板缘、厚度和转角按图纸补足。'],
 ['束腰','M02 · D05　版画示中段内收。凹弧曲率和连续转角为设计值。'],
 ['底板','M04 · D05　单体取至小座下界。底面、接缝与榫孔不明。']
];
async function start(){
 const canvas=$('viewport'),model=unpack(window.YANG,window.ALTERNATE,window.ORIGINAL);
 window.YANG=window.ALTERNATE=window.ORIGINAL=null;
 const render=await createEngine(canvas,model,(n,total)=>{
  $('status').textContent='正在载入表面贴图 · '+n+' / '+total;
 }), steps=document.querySelectorAll('.steps button');
 const state={textured:true,demo:false,step:2,sweep:.75,control:true,wire:false,spin:false,split:0,copper:false,
  selected:0,focus:[0,1,0],height:2.72,yaw:-.49,pitch:.18,ortho:false,angle:-43*PI/180,power:1};
 let dirty=false,tween=null,play=null,previous=0;
 const narrow=()=>innerWidth<=830;
 const fit=()=>max(1,(narrow()?(state.demo?1.14:.74):1.32)/(canvas.clientWidth/canvas.clientHeight));
 function paint(t){
  dirty=false;const dt=min(70,t-previous);previous=t;
  if(play){
   const progress=(t-play)/6200;
   if(progress>=1){togglePlay();setStep(3)}
   else{
    const phase=progress<.16?0:progress<.47?1:2;
    if(phase!==state.step)setStep(phase);
    const u=phase===1?(progress-.16)/.31:phase===2?(progress-.47)/.53:0;
    state.sweep=clamp(u,0,1);$('sweep').value=100*state.sweep;displaySweep();
   }
  }
  if(tween){
   const u=clamp((t-tween.t)/450,0,1),v=u*u*(3-2*u);
   state.focus=mix(tween.from,tween.to,v);state.height=tween.a*(1-v)+tween.b*v;
   if(u>=1)tween=null;
  }
  if(state.spin&&!state.demo){state.yaw+=.00039*dt;$('preset').value='free'}
  canvas.parentElement.classList.toggle('detail',!state.demo&&(state.height<2.45||state.selected!==0));
  canvas.parentElement.classList.toggle('macro',!state.demo&&($('preset').value==='free'&&state.height<2.05));
  render(state);
  if(play||tween||state.spin&&!state.demo)request();
 }
 function request(){if(!dirty){dirty=true;requestAnimationFrame(paint)}}
 function viewDefaults(){
  let height=state.demo?.62:2.73,focus=state.demo?[0,1.847,.014]:[0,state.ortho?1:.855,0];
  if(!state.demo&&state.split){height+=state.split*.77;focus[1]+=.205*state.split}
  if(narrow())height*=1.09;
  height*=fit();
  return {height,focus};
 }
 function resize(){
  const scale=min(devicePixelRatio,1.8,2304/max(canvas.clientHeight,canvas.clientWidth));
  canvas.width=Math.round(canvas.clientWidth*scale);canvas.height=Math.round(canvas.clientHeight*scale);
  if($('preset').value==='oblique'&&!state.selected)Object.assign(state,viewDefaults());
  else if(['head','base'].includes($('preset').value))preset($('preset').value);
  request();
 }
 function select(id){
  state.selected=id;$('partSelect').value=id;
  $('partTitle').textContent=(id?'R'+String(id).padStart(2,'0')+' · ':'')+partInfo[id][0];
  $('partNote').textContent=partInfo[id][1];
  $('references').hidden=!id;
  $('source').href=[4,6].includes(id)?'https://www.dpm.org.cn/lemmas/244051.html':'https://www.dpm.org.cn/collection/paint/370850.html';
  $('source').textContent=[4,6].includes(id)?'S01 故宫词条 ↗':'V01 故宫图版 ↗';
 }
 function spin(on){state.spin=on;pressed('spin',on);request()}
 function frame(center,h){
  tween={from:state.focus,to:center,a:state.height,b:h,t:performance.now()};
  request();
 }
 function back(){
  select(0);
  const d=viewDefaults();frame(d.focus,d.height);$('preset').value='free';
 }
 function preset(name){
  tween=null;spin(false);if(!state.demo)select(0);
  $('preset').value=name;
  const angle={oblique:[-.49,.18],front:[0,0],back:[PI,0],left:[PI/2,0],right:[-PI/2,0],top:[0,PI/2-.0001],under:[0,-PI/2+.0001],head:[-.86,.179],base:[-.35,.18]}[name];
  [state.yaw,state.pitch]=angle;state.ortho=!['head','base','oblique'].includes(name);
  Object.assign(state,viewDefaults());
  if(name==='head'){
   state.height=.84*max(fit(),(narrow()?1.02:1.50)*canvas.clientHeight/canvas.clientWidth);
   state.focus=[0,1.69+state.split*.36,.03];
   $('partTitle').textContent='羊首 · 红铜参照';
   $('partNote').textContent='同组马首含铜约 98%、铅约 1%，另有铁和锌。羊首的色泽、抛光和微小起伏为推定。';
  }
  if(name==='base'){
   state.height=1.74*max(1,(narrow()?1.1:1.90)*canvas.clientHeight/canvas.clientWidth);
   state.focus=[0,.21,0];
   $('partTitle').textContent='小座 · 汉白玉参照';
   $('partNote').textContent='同园汉白玉以白云石为主，呈细粒结构。小座石种未定，纹带与晶粒分布按材质推演。';
  }
  request();
 }
 function pick(x,y){
  if(state.demo)return;
  const rect=canvas.getBoundingClientRect();
  const id=render(state,[Math.floor((x-rect.left)*canvas.width/rect.width),canvas.height-1-Math.floor((y-rect.top)*canvas.height/rect.height)]);
  if(state.selected===id){back();return}
  choose(id);
 }
 function choose(id){
  if(!id||!model.bounds[id]){back();return}
  spin(false);select(id);$('preset').value='free';
  const {lo,hi}=model.bounds[id],offset=offsets[id];
  frame(add(mix(lo,hi,.5),mul(offset,state.split)),clamp(Math.hypot(...sub(hi,lo))*1.16,.54,2.39)*max(fit(),(narrow()?1:1.65)*canvas.clientHeight/canvas.clientWidth));
 }
 function material(b){
  state.copper=b;pressed('a',!b);pressed('b',b);
  $('evidence').textContent=b?'B　低置信 · 铜首铜身':'A　主案 · 铜首石身';request();
 }
 function finish(mapped){
  state.textured=mapped;pressed('legacy',!mapped);pressed('mapped',mapped);
  request();
 }
 function displaySweep(){$('sweepOut').textContent=Math.round(state.sweep*100)+'%'}
 function setStep(k){
  state.step=k;
  steps.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===k)));
  const labels=[['中心线','取四个控制点。反复线性插值，求出三次 Bézier 曲线上各点。'],['截面环','沿切线平移局部坐标架。抽取部分环线展示向角尖缩小的截面。'],['曲面扫掠','将相邻截面的对应点连成三角形。滑动进度查看每段连接。'],['双角成品','显示成品网格。角长与后掠量来自设计，表面浅纹只表达起伏。']];
  $('partTitle').textContent=labels[k][0];$('partNote').textContent=labels[k][1];
  $('sweep').disabled=k===0||k===3;$('control').disabled=k===3;
  if(k===0||k===3){state.sweep=k===3?1:0;$('sweep').value=100*state.sweep}
  else if(!play&&!state.sweep){state.sweep=.75;$('sweep').value=75}
  displaySweep();request();
 }
 function togglePlay(){
  play=play?null:performance.now();$('play').textContent=play?'停止播放':'播放过程';request();
 }
 function mode(demo){
  if(play)togglePlay();select(0);state.demo=demo;
  $('finish').hidden=demo;$('curveTools').hidden=!demo;$('mainTools').hidden=demo;
  $('headView').hidden=$('baseView').hidden=demo;
  $('heading').textContent=demo?'双角成形':'未羊坐像';
  $('label').textContent=demo?'参数曲面　/　R02':'长春园　/　北列第四尊';
  $('subtitle').innerHTML=demo?'三次 Bézier 曲线<br>沿中心线扫掠变截面':'清 · 乾隆时期<br>海晏堂十二生肖水法';
  pressed('look',!demo);pressed('learn',demo);if(demo)setStep(2);
  preset('oblique');
 }
 function zoom(f){
  tween=null;state.height=clamp(state.height*f,.115,7);$('preset').value='free';request();
 }
 function move(x,y,pan){
  tween=null;spin(false);
  if(pan){
   const right=[cos(state.yaw),0,-sin(state.yaw)],up=[-sin(state.yaw)*sin(state.pitch),cos(state.pitch),-cos(state.yaw)*sin(state.pitch)];
   state.focus=add(state.focus,mul(sub(mul(up,y),mul(right,x)),state.height/canvas.clientHeight));
  }else{state.yaw-=x*.009;state.pitch=clamp(state.pitch+y*.008,-PI/2+.0001,PI/2-.0001)}
  $('preset').value='free';request();
 }
 const fingers=new Map();let tap=null;
 canvas.oncontextmenu=e=>e.preventDefault();
 canvas.onpointerdown=e=>{
  canvas.setPointerCapture(e.pointerId);fingers.set(e.pointerId,[e.clientX,e.clientY]);
  tap=fingers.size===1&&e.button===0?[e.clientX,e.clientY]:null;
 };
 canvas.onpointermove=e=>{
  if(!fingers.has(e.pointerId))return;
  const before=[...fingers.values()],p=fingers.get(e.pointerId),q=[e.clientX,e.clientY];
  fingers.set(e.pointerId,q);const after=[...fingers.values()];
  if(tap&&Math.hypot(...sub(tap,q))>=4)tap=null;
  if(fingers.size===2){
   const dist=a=>max(1,Math.hypot(...sub(a[1],a[0])));zoom(dist(before)/dist(after));
   move((q[0]-p[0])*.5,(q[1]-p[1])*.5,true);
  }else if(!tap)move(q[0]-p[0],q[1]-p[1],e.shiftKey||e.buttons!==1);
 };
 canvas.onpointerup=e=>{if(tap)pick(e.clientX,e.clientY);tap=null;fingers.delete(e.pointerId)};
 canvas.onpointercancel=canvas.onlostpointercapture=e=>{fingers.delete(e.pointerId);tap=null};
 canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(exp(clamp(e.deltaY*.0014,-.34,.34)))},{passive:false});
 canvas.onkeydown=e=>{
  const action={ArrowLeft:()=>move(10,0,false),ArrowRight:()=>move(-10,0,false),ArrowUp:()=>move(0,10,false),ArrowDown:()=>move(0,-10,false),'+':()=>zoom(.84),'=':()=>zoom(.84),'-':()=>zoom(1.18),r:()=>preset('oblique'),R:()=>preset('oblique')}[e.key];
  if(action){e.preventDefault();action()}
 };
 for(const id of Object.keys(model.bounds)){
  const option=document.createElement('option');option.value=id;
  option.textContent='R'+id.padStart(2,'0')+'　'+partInfo[id][0];$('partSelect').append(option);
 }
 $('partSelect').onchange=e=>choose(+e.target.value);
 $('preset').onchange=e=>preset(e.target.value);
 $('reset').onclick=()=>preset('oblique');$('plus').onclick=()=>zoom(.8);$('minus').onclick=()=>zoom(1.25);
 $('look').onclick=()=>mode(false);$('learn').onclick=()=>mode(true);$('return').onclick=back;
 $('a').onclick=()=>material(false);$('b').onclick=()=>material(true);
 $('legacy').onclick=()=>finish(false);$('mapped').onclick=()=>finish(true);
 $('spin').onclick=()=>spin(!state.spin);
 for(const key of ['control','wire'])$(key).onclick=()=>{state[key]=!state[key];pressed(key,state[key]);request()};
 $('split').oninput=e=>{
  state.split=e.target.value*.01;$('splitOut').textContent=e.target.value+'%';
  select(0);tween=null;Object.assign(state,viewDefaults());request();
 };
 $('play').onclick=togglePlay;
 steps.forEach((button,i)=>button.onclick=()=>{if(play)togglePlay();setStep(i)});
 $('sweep').oninput=e=>{if(play)togglePlay();state.sweep=e.target.value*.01;displaySweep();request()};
 $('lighting').onclick=()=>{$('lamp').hidden=!$('lamp').hidden};
 $('dismissLight').onclick=()=>{$('lamp').hidden=true};
 function light(){
  state.angle=+$('angle').value*PI/180;state.power=+$('power').value/100;
  $('angleOut').textContent=$('angle').value+'°';$('powerOut').textContent=$('power').value+'%';request();
 }
 $('angle').oninput=$('power').oninput=light;
 $('defaultLight').onclick=()=>{$('angle').value=-43;$('power').value=100;light()};
 $('stats').textContent='WebGL 2　 /　'+Object.keys(model.bounds).length+' 部件　 /　'+model.geometries.reduce((n,m)=>n+m.indices.length/3,0).toLocaleString('en-US')+' 三角形';
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();$('status').hidden=false;$('status').textContent='图形上下文丢失，请刷新页面重新载入。'});
 new ResizeObserver(resize).observe(canvas);resize();$('status').hidden=true;request();
}
$('about').onclick=()=>$('details').showModal();$('close').onclick=()=>$('details').close();
if(!document.fullscreenEnabled)$('full').hidden=true;
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
function still(message){
 document.body.classList.add('still');
 $('status').hidden=false;$('status').textContent='静态渲染预览 · '+message;
 $('stats').textContent='A · 铜首石身';
}
start().catch(e=>{still(e.message);console.warn(e.message)});

