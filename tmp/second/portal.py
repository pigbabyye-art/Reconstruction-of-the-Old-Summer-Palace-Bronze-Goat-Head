from paper import *
import json
info=[
 '正对造像，画右为像左。高掌握住斜向长物，低掌落在衣前。额宽、指节、膝位和袍褶形状为推定。',
 '从身后观看，画左为像左。无羊像背面史料。领缘、背部和衣摆仅补全大形，不添加扣结、辫发和纹章。',
 '从像左观看，鼻朝画左，高袖挡住低手。两角前后错开便于区分，后掠量是设计选择。',
 '从像右观看，鼻朝画右，低袖在前。长物向上抬起，前后深度和掌指位置缺少同角度史料。',
 '图下为前方。衣摆、角尖与座板边界沿用正、侧图定位点。头顶及后颈缺少直接观察。',
 '图上为前方。两案只见同一小座。斜纹表示未见底面资料，不能推断实际有孔或无孔。',
 '沿用第十图的斜视方向。没有对版画进行透视校正，也未设定精确的拍摄角度。左下虚线为遮挡处补线。']
cards=[
 ('M','多视图','5 页','03_图纸/多视图.pdf'),('D','局部详图','6 页','03_图纸/局部详图.pdf'),('C','史料与图纸对照册','7 页','04_复核/史料与图纸对照册.pdf')]
page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>未羊坐像与小座 · 第二次审核</title>
<style>
*{box-sizing:border-box}body{font:16px/1.8 "PingFang SC","Microsoft Yahei",sans-serif;background:#f7f5ec;color:#1b403b;margin:0}header,main,footer{max-width:1200px;margin:auto;padding:0 4%}
header{padding-top:28px}header div,nav,.between,.range,.docs{display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap}header div{border-bottom:2px solid #315e55;padding-bottom:10px;font-size:14px;letter-spacing:1.7px}header b,small,.code{color:#9a4025}h1,h2,h3,p,figure{margin:0}h1,h2,h3{font-family:"Songti SC",serif}h1{font-size:clamp(31px,4.6vw,48px);line-height:1.4;margin:20px 0 7px}h2{font-size:28px}h3{font-size:21px}p{color:#466057;max-width:58em}a{color:#1f6156;text-underline-offset:4px}
nav{margin:12px 0 20px;justify-content:flex-start;gap:10px 27px}nav a{font-size:14px}section{padding:28px 0 36px;border-top:1px solid #9aac9e}.bar{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0}.bar button,button{appearance:none;font:inherit;font-size:15px;background:none;color:#254f49;cursor:pointer;border:1px solid #9bac9f;border-radius:3px;padding:6px 17px}button[aria-pressed=true]{background:#234942;color:white;border-color:#234942}button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #bf5836;outline-offset:2px}
.viewer,.compare,.detail{display:grid;grid-template-columns:1.25fr 1fr;gap:26px;align-items:center}.side{padding:16px 14px 16px 4px}.side p{margin:8px 0 18px}.side .warn, .warn{padding:13px 17px;background:#e5ece1;margin:17px 0;font-size:15px}.side small,.code{font:600 13px/1.5 Arial,"PingFang SC";letter-spacing:2px}.art{background-color:#efeee4;background-image:linear-gradient(#15433308 1px,transparent 1px),linear-gradient(90deg,#15433308 1px,transparent 1px);background-size:28px 28px;display:grid;place-items:center;position:relative;padding:18px}.art img{height:clamp(360px,54vh,600px);width:100%;object-fit:contain;min-width:0;display:block}.art a{position:absolute;bottom:6px;right:10px;font-size:13px;background:#f9f7ef;padding:3px 10px}figcaption{text-align:center;font-size:14px;color:#536a60;margin:9px 0}.compare{grid-template-columns:1fr 1fr;align-items:start;margin-top:19px}.window{position:relative;overflow:hidden;width:100%}.window img{max-width:none}#flat{width:100%;display:block}.range{justify-content:start;background:#e5ece1;padding:14px 20px;margin-top:12px}.range input{flex:1;min-width:90px;accent-color:#a14c2b}.range output{min-width:52px} .detail{grid-template-columns:1.85fr 1fr;gap:28px}.detail img{display:block;width:100%}.docs{margin:16px 0 22px}.docs a{padding:17px;border:1px solid #b4bbaa;flex:1;text-decoration:none}.docs b{display:block;font-size:17px}.docs a:hover,button[aria-pressed=false]:hover{background:#e5ece1}footer{font-size:13px;padding-bottom:32px}.jump a{margin-right:15px;display:inline-block}details{margin-top:18px}summary{cursor:pointer}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;border-bottom:1px solid #bec8ba;padding:6px}td:first-child{color:#9a4025}
@media(max-width:760px){.viewer,.detail{display:block}.side{padding:12px 0}.art img{height:clamp(297px,48vh,435px)}.docs{display:grid;grid-template-columns:1fr}.compare{gap:9px}button,.bar button{font-size:14px;padding:5px 11px}header{padding-top:14px}.range{padding:8px;gap:6px}section{padding:19px 0}.range label{font-size:13px}header div{font-size:12px}.bar{gap:5px}h2{font-size:23px}p{font-size:15px}nav{gap:7px 15px}.art{padding:14px 12px 30px}.side .warn{margin:10px 0}.detail img{margin-top:20px}}
</style><header><div><span>长春园　/　海晏堂</span><b>R2.0　·　待第二次人工审核</b></div><h1>未羊坐像与小座</h1><p>对照清代铜版画检查复原设计。斜视图可以按原图核线，其余六面展示推定的完整形态。</p>
<nav><a href="#views">七个视角</a><a href="#compare">叠合原图</a><a href="#detail">六张详图</a><a href="#docs">图册与审核记录</a></nav></header><main>
<section id="views"><div class="between"><h2>多视图</h2><span class="code">01　/　复原设计图</span></div><div class="bar" id="tabs"></div>
<div class="viewer"><figure class="art"><img id="design" alt="未羊正面复原设计图" src="03_图纸/可编辑图稿/正面.svg"><a id="full" target="_blank" href="03_图纸/可编辑图稿/正面.svg">放大图纸 ↗</a></figure>
<div class="side"><small id="n">M02</small><h3 id="which" aria-live="polite">正面</h3><p id="exp"></p><div class="bar" id="ab"></div><p id="mat"></p><div class="warn">红褐虚线标出部分缺证轮廓。实线也包含设计推定。角尖至座底按 1,000 格绘制，不能换算成实物厘米。</div>
<a href="#compare">查看斜视轮廓与原图的偏差 ↓</a></div></div></section>
<section id="compare"><div class="between"><h2>沿同一幅版画核线</h2><span class="code">02　/　V02 × M01</span></div>
<div class="range"><label for="mix">轮廓透明度调整</label><input id="mix" type="range" min="0" max="100" value="78"><output for="mix" id="amount">78%</output><button id="original">看原图</button></div>
<div class="compare"><figure>'''+cut(ov=True,root=True)+'''<figcaption>第十图原始局部与独立描线层</figcaption></figure><figure><img id="flat" src="03_图纸/可编辑图稿/四分之三.svg" alt="斜视复原设计图"><figcaption>复原设计图　·　A 石身主案</figcaption></figure></div>
<p class="warn">18 个同名点的平均偏差由 1.25 降至 1.01 个原图像素。只调整两处耳尖。最大偏差在受遮挡的座板远角。此项仅检查描线位置，不证明实物形状。</p>
<details><summary>展开 18 个校点的对照读数</summary>'''+neat(['编号','特征','首稿 px','本稿 px'],[(r[0],r[1],r[6],r[13]) for r in new[1:]])+'''</details>
<p class="jump"><a href="'''+str(v02)+'''">V02 全图</a><a href="04_复核/斜视校点.csv">坐标表</a><a href="04_复核/校点方法.md">校点方法</a>'''+ref('V01','故宫藏本')+'''</p></section>
<section id="detail"><div class="between"><h2>逐处看复原依据</h2><span class="code">03　/　局部复原设计图</span></div><div id="dt" class="bar"></div><div class="detail"><figure><a id="dlink" target="_blank"><img id="di" alt="局部图稿"></a><figcaption id="dc"></figcaption></figure><div class="side" id="ds"></div></div></section>
<section id="docs"><h2>图册与审核记录</h2><div class="docs">'''+''.join(f'<a href="{url}"><small>{code}　/　PDF　·　{pg}</small><b>{nm} ↗</b></a>' for code,nm,pg,url in cards)+'''</div>
<p class="jump"><a href="03_图纸/比例与定位点.csv">比例与定位点</a><a href="04_复核/逐项比对.csv">逐项比对</a><a href="04_复核/拟建部件与方案表.csv">拟建部件与方案</a><a href="04_复核/修订记录.md">修订记录</a><a href="04_复核/第二次审核记录.md">第二次审核记录</a></p>
<p class="jump"><a href="第一次审核.html">第一次审核材料</a> <a href="02_形制/专项考证/七尊兽首与未羊专项核查.html">七尊原件与未羊专项考证</a> <a href="01_史料/来源索引.csv">史料索引</a> <a href="02_形制/专项考证/专项来源索引.csv">专项索引</a></p>
<p class="warn">请核看角耳与口部、衣袖与长物、小座下界以及 A、B 两案。认可本版后，请在对话中明确同意进入三维建模。浏览和切换图稿不会记录为批准。</p></section></main>
<footer>2026.12.14　·　计算机图形学课程研究　/　图像来源与使用说明见索引，仅供内部审核。</footer>
<script>
let names='''+json.dumps(names,ensure_ascii=False)+''',info='''+json.dumps(info,ensure_ascii=False)+''',desc='''+json.dumps([[d[0],d[1],*d[8:]] for d in drawings],ensure_ascii=False)+''';
const el=id=>document.getElementById(id);let view=0,branch=0;
function group(id,labels,fn){labels.forEach((t,i)=>{let b=document.createElement("button");b.textContent=t;b.onclick=()=>{[...el(id).children].forEach((o,j)=>o.setAttribute("aria-pressed",String(i===j)));fn(i)};el(id).appendChild(b)});el(id).firstChild.click()}
function render(){let n=names[view],src="03_图纸/"+(branch?"备选铜身/":"可编辑图稿/")+n+".svg";el("design").src=el("full").href=src;el("design").alt=n+"复原设计图";el("n").textContent="M0"+[2,2,3,3,4,4,1][view]+"　/　"+(branch?"B":"A");el("which").textContent=n;el("exp").textContent=info[view];el("mat").textContent=branch?"铜身作为低置信对照保留。只替换人身和双手材质，头、持物、小座及全部轮廓与 A 案一致。":"主案采用铜首石身。故宫词条与香港展讯均分述头、身材质，具体石种和色泽未定。"}
group("tabs",names,i=>{view=i;render()});group("ab",["A　石身主案","B　铜身对照"],i=>{branch=i;render()});
const mix=el("mix");function blend(){el("over").style.opacity=Number(mix.value)/100;el("amount").textContent=mix.value+"%";el("original").textContent=mix.value==="0"?"看叠线":"看原图"}
mix.oninput=blend;el("original").onclick=()=>{mix.value=mix.value==="0"?"85":"0";blend()};blend();
group("dt",["角与耳","口鼻","颈领","衣势与持物","剖面与转角","材质"],i=>{let d=desc[i];el("di").src=el("dlink").href="03_图纸/局部图稿/D0"+(i+1)+".svg";el("di").alt=d[0]+"复原设计图";el("dc").textContent=["正面与左侧","正面与左侧","正面与背面","正面与右侧","缘口向左的竖剖与俯视转角","A 石身与 B 铜身"][i]+"　·　点击放大";el("ds").innerHTML="<small>D0"+(i+1)+"　/　"+d[1]+"</small><h3>"+d[0]+"</h3><p>① "+d[3]+"</p><p>② "+d[5]+"</p><div class=warn>"+d[7]+"</div>"})
</script></html>'''
Path('第二次审核.html').write_text(page.replace('轮廓透明度调整','轮廓不透明度'))

