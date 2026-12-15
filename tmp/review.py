from html import escape as E
from parts import *
from base64 import b64encode
imgfile=src['V02']['raw']
options=[('羊位','贝壳向外第四','蛇与鸡之间。按图面从左数是第三尊，向右是池心方向。','A02'),('头部','保留细尖双角','近耳下垂，口鼻前伸。两角投影差别明显，暂不据此指定品种、角的背向或盘曲度。','H02'),('持物','先画外形，暂缓定名','画面左侧长物向上斜伸，外端圆钝。兔像的展开扇骨在羊位没有同等依据。','B04'),('坐势','保留衣下高低差','画面右侧的轮廓较高。手、衣褶与腿相互遮挡，不能确定足部位置。','B01'),('台座','到独立小座下缘为止','红褐虚线补示遮挡处，浅色斜带为下方长台的连续面。不要把整排框饰切成一个高柜。','C02'),('用色','暖色与灰绿用于分区','铜首可据同组材料理解。身像暂依故宫的石身说。未测得羊像原物颜色与配方。','B05')]
def aa(k):return f'<a target="_blank" rel="noopener" href="{E(src[k]["url"])}">{k} {E(src[k]["title"])}</a>'
txt="""<!DOCTYPE html><html lang="zh-CN"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>未羊坐像 · 第一次审核</title><style>
*{box-sizing:border-box}body{background:#f7f5ef;color:#233e39;max-width:1230px;margin:0 auto;padding:22px 4.5vw 50px;font:16px/1.65 "PingFang SC","Hiragino Sans GB",sans-serif}nav{border-top:3px solid #174c46;display:flex;justify-content:space-between;padding-top:12px;letter-spacing:2px;font-size:13px;color:#3c625c}h1,h2,h3{font-family:"Songti SC",serif;color:#183f3b}h1{font-size:clamp(28px,4vw,43px);margin:15px 0 3px}p{margin:4px 0 15px}a{color:#954323;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:4px}a:hover{color:#12796c}
.twocol{display:grid;grid-template-columns:minmax(0,1.24fr) minmax(0,1fr);gap:4.2%;align-items:start;margin:22px 0}.viewer{position:relative;aspect-ratio:1000/1080;background:#fdfcf9;overflow:hidden;touch-action:none;user-select:none;cursor:ew-resize;--cut:51%;box-shadow:0 0 0 1px #cecdbf}img{display:block}.viewer *{position:absolute;pointer-events:none}.under{width:94%;top:.462963%;left:2.3%}.front{inset:0;overflow:hidden;clip-path:inset(0 calc(100% - var(--cut)) 0 0)}.front img{width:2127.659574%;left:-614.893617%;top:-729.29078%;max-width:none}.handle{top:0;bottom:0;left:var(--cut);border-left:2px solid #ac4f2c}.handle span{background:#994322;color:white;position:absolute;top:52%;transform:translate(-50%,-50%);width:38px;height:38px;border-radius:50%;text-align:center;line-height:37px}.controls{display:flex;gap:10px;align-items:center;margin:12px 0 6px;justify-content:space-between}input{accent-color:#1d5149;font:inherit}input[type=range]{width:100%;display:block}.buttons{display:flex;gap:7px;flex-wrap:wrap;margin:7px 0 16px}button{background:transparent;color:#214b47;border:1px solid #9cb1a7;border-radius:4px;font:inherit;font-size:15px;cursor:pointer;padding:7px 12px}button[aria-pressed=true]{background:#204c46;color:white;border-color:#204c46}.small,small{font-size:13px;color:#536a62}h2{font-size:25px;margin:0 0 9px}h3{font-size:23px;margin:5px 0 9px}.focus{border-left:3px solid #b35a36;padding:12px 18px 17px;background:#fffdfa;margin:16px 0 19px;min-height:181px}.focus a{display:inline-block;margin:4px 10px 1px 0;font-size:13px}.summary{line-height:1.85;border-top:1px solid #b3c0b9;padding-top:12px}.below{border-top:1px solid #b3c0b9;padding-top:25px;margin-top:32px}.jump{display:flex;flex-wrap:wrap;gap:7px 21px;font-size:15px}.strip{display:flex;gap:12px;align-items:center;justify-content:space-between;margin:15px 0}input[type=search]{padding:8px 14px;border:1px solid #9bb1a5;background:#fffffb;min-width:60%;max-width:80%;border-radius:4px}summary{cursor:pointer;padding:10px 0}details{border-bottom:1px solid #c3cfc6}details p{font-size:15px}summary b{display:inline-block;font:bold 14px Arial;color:#934520;margin-right:9px}details div{max-width:850px}.source{color:#466767;font-size:14px}
@media(max-width:790px){.twocol{grid-template-columns:1fr;gap:15px}.focus{min-height:auto}nav{font-size:11px;letter-spacing:0}.below{margin-top:14px}.controls button{font-size:14px;padding:6px 8px}}
</style>
<nav><span>海晏堂　 /　 西面第十图</span><span>第一次人工审核　 ·　 研究稿 1.0</span></nav>
<h1>未羊坐像与石座</h1>
<p>拖动竖线，对照左侧铜版图与右侧草图。两图取自同一视角，叠合只帮助检查读图。</p>
<div class="twocol"><div>
<div class="viewer" id="viewer"><img class="under" alt="整体研究草图" src="02_形制/可编辑图稿/未羊_整体读图.svg"><div class="front"><img alt="海晏堂西面十未羊局部" src="RAWFILE"></div><div class="handle"><span>↔</span></div></div>
<div class="controls"><button data-cut="100">看铜版图</button><button data-cut="51">左右对照</button><button data-cut="0">看草图</button></div><input type="range" aria-label="铜版图显示的宽度百分比" min="0" max="100" value="51" id="split">
<div class="small">V02　书格镜像第十图的局部　 /　 可按方向键微调</div></div>
<div><h2>先看整体，再查部位</h2>
<div class="buttons" id="pick">BUTTONS</div>SECTIONS
<div class="summary"><b>建议审核的范围</b><p>本轮只确定单体位置、整体轮廓、坐姿和底座边界。持物名称、背面、真实尺寸和颜色仍待核实。没有第二套可靠轮廓时，不增造替代方案。</p></div>
<div class="jump"><a href="02_形制/整体草图与争议对照.pdf">草图图册 ↗</a><a href="02_形制/形制考证报告.pdf">考证报告 ↗</a><a href="02_形制/审核记录.md">审核清单 ↗</a></div>
</div></div>
<div class="below"><h2>原始资料与核验记录</h2>
<p class="source">45 条资料记录包含同源版本、图说及待核项。点开条目查看证据限制和出处。完整图像文件仅作内部研究，原始来源链接需要联网。</p>
<div class="jump"><a href="01_史料/来源索引.csv">来源索引</a><a href="01_史料/影像辨识表.csv">影像辨识表</a><a href="02_形制/部位证据表.csv">部位证据表</a><a href="01_史料/待核与排除项.md">待核与排除项</a></div>
<div class="strip"><input type="search" id="search" placeholder="检索编号、题名、作者或部位" aria-label="检索来源"><span id="count">45 条</span></div>
LIST</div>
<script>
const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],v=q('#viewer'),sl=q('#split');
function move(n){n=Math.min(100,Math.max(0,n));v.style.setProperty('--cut',n+'%');sl.value=n;q('.handle').hidden=n===0||n===100;all('[data-cut]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.cut===n)))}
function drag(e){const r=v.getBoundingClientRect();move(Math.round((e.clientX-r.x)/r.width*100))}
v.onpointerdown=e=>{v.setPointerCapture(e.pointerId);drag(e)};v.onpointermove=e=>{if(v.hasPointerCapture(e.pointerId))drag(e)};
sl.oninput=()=>move(+sl.value);all('[data-cut]').forEach(b=>b.onclick=()=>move(+b.dataset.cut));move(51);
all('[data-idx]').forEach((b,k)=>b.onclick=()=>{all('.focus').forEach((x,i)=>x.hidden=i!==k);all('[data-idx]').forEach((x,i)=>x.setAttribute('aria-pressed',String(i===k)))});q('[data-idx]').click();
q('#search').oninput=e=>{let n=0;all('details').forEach(d=>{d.hidden=!d.textContent.toLowerCase().includes(e.target.value.trim().toLowerCase());if(!d.hidden)n++});q('#count').textContent=n+' 条'};
</script></html>"""
txt=txt.replace('RAWFILE',imgfile).replace('BUTTONS',''.join(f'<button data-idx="{k}">{item[0]}</button>' for k,item in enumerate(options)))
blocks=''
for lab,heading,desc,c in options:
 r=next(x for x in rows if x[0]==c)
 blocks+=f'<div class="focus"><small>{c}　·　{r[3]}</small><h3>{heading}</h3><p>{desc}</p>'+''.join(aa(i) for i in r[4].split()[:3])+'</div>'
txt=txt.replace("SECTIONS",blocks)
ls=''
for i in order:
 s=src[i]
 local=f'<a href="{s["raw"]}" target="_blank">打开本地图像 ↗</a>　　 ' if s["raw"] else ''
 ls+=f'<details><summary><b>{i}</b>{E(s["title"])}</summary><div><p class="source">{E(s["by"])}　·　{E(s["date"])}<br>{E(s["locator"])}</p><p>{E(s["claim"])}</p><p><b>限制　</b>{E(s["limit"])}</p><p class="source">来源组　{E(s["group"])}　/　{E(s["access"])}</p><p>{local}<a target="_blank" rel="noopener" href="{E(s["url"])}">查看来源 ↗</a></p></div></details>'
Path('第一次审核.html').write_text(txt.replace("LIST",ls))
