from pathlib import Path
import math,csv, re,html
from assemble import T,F,D,O,B,names,table,raw,new
L=F/'局部图稿';L.mkdir(exist_ok=True)
table(F/'比例与定位点.csv',[['图号','标志','正面横坐标X','自角尖向下Y','左侧横坐标Z（前小后大）','俯视纵坐标720-Z','限定范围','依据','说明']]+[
 ['M02–04',a,x,y,z,720-z if type(z)==int else '—',m,b,n] for a,x,y,z,m,b,n in [
 ('中心线',400,'0–1000',400,'共用图框','设计','正面与俯视图右为像左，背面横坐标800-X，右侧横坐标800-Z'),
 ('像左角尖',554,'0（线心1.8）',479,'高点','H02','原图只限两角投影，前后错开量为设计'),
 ('像右角尖',246,8,433,'次高点','H02','保持分读，实际角尖高差未知'),
 ('像左角根',444,119,380,'根部中心约值','H02','与耳根分层，隐入额顶'),
 ('像右角根',356,125,354,'根部中心约值','H02','根部接触宽度暂定'),
 ('额顶',400,115,'—','额心','H01','不含角'),
 ('双眼','350 / 450',175,337,'中心附近','H03','不取眼内浅斑为眼轴，背视不可见'),
 ('耳端','277 / 523',215,456,'下缘','H03','近耳趋势可见，另一耳在正面按近似对称补全'),
 ('鼻端',400,'235–252',243,'最前点附近','H04','两鼻孔仅为设计'),
 ('唇线',400,'263–270',270,'口部区域','H04','功能定位，不定孔径或深度'),
 ('颈领交界',400,'265–350','—','前缘与后缘不同','H05 B02','领缘包颈，不画装配缝'),
 ('肩部','205 / 595','300–325','—','左右肩弧','B02','不同投影见到不同轮廓点'),
 ('长物外端',200,'345–375',181,'端面区','B04','保留向上倾斜的长物，未定器名'),
 ('高掌',465,478,238,'掌心附近','B03','像左手，拇指与四指分配推定'),
 ('高侧衣隆',553,460,165,'高度及最前缘分列','B01','高度参照高膝顶部，前缘是整条腿的包络，非同一点'),
 ('低掌',390,575,208,'掌心附近','B03','像右手，落在低侧衣前'),
 ('低侧衣隆',279,620,158,'高度及最前缘分列','B01','侧图为约606–640，非骨点'),
 ('后衣外缘',400,'—',602,'背部最后缘','U01','俯视衣摆左右极值84和718'),
 ('衣摆与座面','约84–718',830,'约156–602','外包络','C01','局部曲线容许约两格线宽搭接'),
 ('上板','65–735','830–865','130–670','宽670，深540','C01','厚35，距上缘15格设一横线'),
 ('束腰端部','86–714','865–967','151–649','宽628，深498','C01','高102，以简化凹弧内收'),
 ('束腰内凹处','约104–696','约916','169–631','宽约592，深约462','C01','线型自拟'),
 ('下板','75–725','967–1000','140–660','宽650，深520','C01 C02','厚33，底为单体边界'),
 ('高宽深','670','1000','540','总包络','C03','均为绘图单位，非历史量测。底板外描线占约1.7格。')
]])
# Layout uses vector callouts and linked editable views.
drawings=[
('角根与耳叶','H02 · H03','正面',(214,-12,372,281),[(356,119,32,34,1),(523,215,405,353,2)],'左侧',(268,-12,260,281),[(380,121,539,79,1),(456,215,773,338,2)],
'额顶与角根','两角从额顶两侧起，角尖向外、向后收。侧图错开角尖，俯视同步。','耳叶避让','近耳向下是读图依据。双耳展开量、耳背和根部厚度均由设计补足。','纸面候选','可沿贝塞尔中心线逐段缩小截面。线纹表达弯曲方向，未指定角环数。'),
('眼眶、鼻端与口部','H01 · H03 · H04','正面',(282,130,236,192),[(348,175,40,50,1),(400,266,361,358,2)],'左侧',(211,119,209,198),[(335,174,740,46,1),(264,268,562,353,2)],
'眼与鼻','以眶缘定位眼形。鼻端前伸，鼻孔和对侧眼的形状属推定。','出水位置','以唇线中部标出出水区域。口端黑线不能判断闭合状态，暂不画圆孔。','暂留未知','S01 和 T09 支持口部出水。齿列、内管、孔径与内部水路均缺羊像实测。'),
('颈部如何进入袍领','H05 · H06 · B02','正面',(247,195,306,246),[(399,302,52,208,1),(432,383,389,351,2)],'背面',(239,166,322,300),[(399,302,548,84,1),(460,298,791,300,2)],
'头颈外廓','颈部向下延至交领内，上下略收。横向线条表示起伏，不提取具体环数。','领缘覆盖','前领交叠，后侧以浅弧收拢。像后领与颈根均缺直接视角。','分界读法','A 案在领口附近切换材质。B 案保留同一交界。颜色分界不代表榫缝。'),
('两手、长物与衣势','B01 – B04','正面',(128,285,544,448),[(463,475,373,52,1),(387,579,65,347,2)],'右侧',(254,295,460,462),[(549,475,801,108,1),(592,578,740,363,2)],
'高掌与长物','像左手握持，外端抬向像右上方。只留长条轮廓，短纹不解释成箍环。','低掌与袍褶','低手落在衣前。画右隆起按高膝解释，另一侧压低。布褶随包络收放。','可调整部位','掌指弯曲、器端厚度及膝下空间均属设计。不露足，不添加器名或纹饰。'),
('小座剖面与转角','C01 – C04',None,None,None,None,None,None,
'由上至下','上板 35 格，束腰 102 格，底板 33 格，共 170 格。各层只有相对关系。','俯看一角','上板比底板每边外伸 10 格。腰端再退 11 格，中段收至约 39 格。','可见边界','保留简化凹弧和直角转折。没有剖切实测，不指定石种、拼装、埋管和孔槽。'),
('同一领口，两种材质','B05 · H06','正面',(207,224,386,360),[(403,321,42,75,1),(523,464,360,354,2)],'正面',(207,224,386,360),[(403,321,486,75,1),(523,464,808,354,2)],
'共同部分','两案头颈均按铜质，持物保持中性色。领口轮廓、手势和接触面完全共用。','替换部分','只改变袍服、衣下体量和双手的设色。左为 A 石身，右为 B 铜身。','证据权重','S01 与 Q4 分述头身。B 作为较弱解释保留，不能用色差判断原物成分。')]
section='''<g id="section"><defs><pattern id="cut" patternUnits="userSpaceOnUse" width="9" height="9" patternTransform="rotate(35)"><path d="M0 0V9" stroke="#64837c" stroke-width="1.3"/></pattern></defs>
<g stroke="#254844" stroke-width="2.4" fill="#d5e0d8">
<path d="M94 53H363V109H128Q94 102 94 77Z"/>
<path d="M128 109Q187 196 128 272H363V109Z"/>
<path d="M110 272H363V325H110Z"/></g>
<path d="M94 53H356V325H110V272H128Q187 196 128 109Q94 102 94 77Z" fill="url(#cut)"/>
<path d="M94 77H365M110 288H363M28 53H94M28 109H128M28 272H110M28 325H110M41 53V325" fill="none" stroke="#435e59" stroke-width="1.5"/>
<path d="M364 50V131L353 145L374 160L354 175L364 187V330" fill="none" stroke="#244644" stroke-width="2.7"/>
<g text-anchor="middle" font-size="18" fill="#173b39" font-family="PingFang SC,sans-serif"><text x="69" y="87">35</text><text x="75" y="198">102</text><text x="73" y="304">33</text><text x="221" y="378">局部竖剖　／　缘口向左</text>
<text x="661" y="378">俯视转角　／　虚线示下层</text></g></g>
<g id="corner" transform="translate(512 53)"><path fill="#dce4da" stroke="#244644" stroke-width="3" d="M0 270V0H290V270" /><g stroke="#ab5034" stroke-width="2" fill="none" stroke-dasharray="9 6">
<path d="M30 270V30H290M63 270V63H290M117 270V117H290"/></g><g font-size="20" fill="#703e28" font-family="PingFang SC,sans-serif"><text x="129" y="24">10　下板</text><text x="129" y="56">21　腰端</text><text x="129" y="108">≈ 39　腰中</text></g><path stroke-width="1.4" stroke="#244644" fill="none" d="M0 165H117M0 156V174M117 156V174"/></g>'''
def panel(n,box,points,index,alt=False):
 s=((B if alt else D)/(n+'.svg')).read_text()
 inside=s[s.index('<defs>'):s.rindex('</svg>')]
 # Nested blocks carry their own SVG ids and prefixed CSS class names
 pref='p'+str(index)+'_'
 inside=re.sub(r'id="([\w-]+)"',lambda m:'id="'+pref+m[1]+'"',inside)
 inside=inside.replace('url(#','url(#'+pref)
 def scope(m):
  return '<style>'+re.sub(r'([^{}]+)\{',lambda k:','.join('#'+pref+'part '+re.sub(r'#(?=\w)', '#'+pref,sel.strip()) for sel in k[1].split(','))+'{',m[1])+'</style>'
 inside=re.sub('<style>(.*?)</style>',scope,inside,flags=re.S)
 x=12+435*index;y=12;w=410;h=378
 a,b,c,d=box;sc=min(w/c,h/d)
 v=f'<svg id="{pref}part" x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{a} {b} {c} {d}" overflow="hidden">'+inside+'</svg>'
 for u,vv,xx,yy,j in points:
  ax=x+w/2+(u-a-c/2)*sc;ay=y+h/2+(vv-b-d/2)*sc
  v+=f'<g fill="#ac492b" stroke="#fffbef" stroke-width="1.5"><path stroke="#ac492b" stroke-width="1.9" d="M{ax} {ay}L{xx} {yy}"/><circle cx="{ax}" cy="{ay}" r="4.8"/><circle cx="{xx}" cy="{yy}" r="14"/><text x="{xx}" y="{yy+6}" font-family="Arial" fill="white" stroke="none" text-anchor="middle" font-size="17">{j}</text></g>'
 return v
for i,r in enumerate(drawings,1):
 q='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 870 402" width="870" height="402"><title>D%02d · %s｜复原设计图 · R2.0</title><desc>分区放大。各图格为设计约定。标注指示设计部位，背侧与内部为推定。</desc><path d="M435 10V392" stroke="#ccd6ce" stroke-dasharray="5 6"/>'%(i,r[0])
 q+=section if i==5 else panel(*r[2:5],0)+panel(*r[5:8],1,i==6)
 (L/('D%02d.svg'%i)).write_text(q+'</svg>')

v02=next(Path('01_史料/铜版图').glob('V02*'))
p01=next(Path('01_史料/历史照片').glob('P01*'))
tig=next(Path('01_史料/同组兽首').glob('G4*'))
jade=next(Path('01_史料/类比器物/Met42102').glob('*-023.jpg'))
urls={r[0]:r[10] for r in raw(Path('01_史料/来源索引.csv'))[1:]}
urls.update({r[0]:r[4] for r in raw(Path('02_形制/专项考证/专项来源索引.csv'))[1:]})
def ref(code,label):
 return f'<a href="{html.escape(urls[code])}">{code}　{label}</a>'
def im(src,c='',alt=''):
 return f'<img class="{c}" src="../{src}" alt="{alt or Path(src).stem}">'
def vw(name,alt=False):
 return (B if alt else D)/(name+'.svg')
def cut(x=0,y=0,w=1000,h=1085,ov=False,root=False):
 pref='' if root else '../'
 return f'''<div class="window" style="aspect-ratio:{w}/{h}"><img class="under" src="{pref}{v02}" alt="第十图局部" style="position:absolute;width:{8000*100/(.376*w):.9f}%;height:auto;left:{-100*(2312+.376*x)/(.376*w):.9f}%;top:{-100*(2961.504+.376*y)/(.376*h):.9f}%">'''+(f'<img id="over" style="position:absolute;width:{1000*100/w}%;left:{-x*100/w}%;top:{-y*100/h}%;height:auto;opacity:.95" src="{pref}{O}/斜视轮廓.svg" alt="复核轮廓">' if ov else '')+'</div>'
css='''@page{size:297mm 210mm;margin:0}*{box-sizing:border-box}body{margin:0;background:#dce2dc;color:#1c403c;font:16px/1.62 "PingFang SC",sans-serif;print-color-adjust:exact;-webkit-print-color-adjust:exact}section{width:296.9mm;height:209.9mm;padding:30px 42px 29px;position:relative;background:#fbf9f2;margin:0 auto;break-after:page;overflow:hidden}section:last-child{break-after:auto}header,footer,.row,.bar,.pair,.strip{display:flex;justify-content:space-between;align-items:center;gap:20px}header{font-size:13px;letter-spacing:2px;color:#496a62;padding-bottom:10px;border-bottom:1.6px solid #204843}header em,small,.id{font:600 13px/1.5 Arial,"PingFang SC";letter-spacing:1.5px;color:#994328}h1,h2,h3,p,figure{margin:0}h1{font:700 34px/1.55 "Songti SC",serif;letter-spacing:1.4px;margin:12px 0 2px}h1 span{font:500 14px/1.6 "PingFang SC";letter-spacing:.6px;float:right;padding-top:17px;color:#5a7268}h2{font:700 24px/1.45 "Songti SC",serif;margin:8px 0 10px}h3{font-size:17px;letter-spacing:.4px}p{color:#425951}p+p{margin-top:10px}footer{position:absolute;bottom:23px;left:42px;right:42px;border-top:1px solid #b3c1b3;padding-top:10px;color:#54675f;font-size:12.4px}footer b{color:#234b44;font:600 13px Arial;letter-spacing:1px}main{margin-top:12px}.row{align-items:start}.pair{flex:1;gap:0;justify-content:space-evenly}.art{display:block;width:100%;height:100%;object-fit:contain}figure{position:relative;min-width:0}figcaption{text-align:center;font-size:14px;color:#455c53;margin-top:9px}aside{width:288px;flex:none}aside article{border-top:1px solid #b6c9be;padding:14px 0}aside article p{font-size:15.5px;margin-top:5px}aside b,.hot,strong{color:#9e452c}.note{background:#e6ede4;color:#234d45;padding:14px 18px;font-size:15px}.field{position:relative;background:#f3f2e9}.chart{height:499px;position:relative}.chart .art{position:relative;z-index:1}.grid{position:absolute;inset:0;width:100%;height:100%}.strip{margin:16px 0 0;gap:18px;align-items:start}.strip article{flex:1;border-top:1px solid #9cae9f;padding:12px 4px 0}.strip h3{font-size:16.5px;margin-bottom:6px}.strip p{font-size:15px}.window{position:relative;overflow:hidden;width:100%}.window img{max-width:none}a{color:#275e56;text-underline-offset:4px}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.38}td,th{border-bottom:1px solid #d5dacf;padding:7px 8px;text-align:left}th{font-size:13px;letter-spacing:.4px;background:#e3eae1}td:first-child{color:#964028;font-weight:600}th:first-child,td:first-child{padding-left:12px}.mark{position:absolute;border:2px solid #b23414;box-shadow:0 0 0 1px #fff5df;left:28.9%;top:62.4%;width:4.7%;height:8.596%}.mark:before{content:"未羊";position:absolute;padding:3px 8px;top:-30px;left:-2px;white-space:nowrap;font-size:13px;background:#a14128;color:white}.magnify{display:flex;align-items:center;justify-content:center;width:100%}.caption{font-size:14px;color:#5a665e;margin-top:9px}.bar{padding:10px 0;border-bottom:1px solid #b4bfb1} .bar p{font-size:14.4px}.bar h3{width:112px;flex:none;color:#9c462b}.bar p{flex:1}.photo{height:284px;background:#eeede5}.row>figure{flex:1}.row>figure.fixed{flex:none} @media screen{section{margin:18px auto;box-shadow:0 2px 6px #152e291a}}'''
def sheet(code,title,right,body,foot):
 series={'D':'局部详图','M':'多视图','C':'史料与图纸对照册'}[code[0]]
 return f'<section><header><b>长春园　／　海晏堂　·　未羊</b><span>{series}　 <em>{code}</em></span></header><h1>{title}<span>{right}</span></h1><main>{body}</main><footer><span>{foot}</span><b>R2.0　 /　{code}</b></footer></section>'
def file(dest,content):
 dest.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>未羊坐像与小座 · '+dest.stem+' · R2.0</title><style>'+css+'</style><body>'+content+'</body></html>')
def paneltext(t,p):
 return '<article><h3>'+t+'</h3><p>'+p+'</p></article>'
def card(t,p):return '<div class="bar"><h3>'+t+'</h3><p>'+p+'</p></div>'
def strip(*items):
 return '<div class="strip">'+''.join(paneltext(t,p) for t,p in items)+'</div>'
def fig(inner,caption,w='',c=''):
 return f'<figure class="{c} {"fixed" if w else ""}" style="width:{w}">{inner}<figcaption>{caption}</figcaption></figure>'
def imagebox(f,height):
 return f'<div style="height:{height}px">'+im(f,'art')+'</div>'
def plot(name,variant=False,plan=False):
 grid='<svg class="grid" viewBox="0 0 800 '+('640' if plan else '1000')+'" fill="none" stroke="#507468" opacity=".50" stroke-width="1.4" stroke-dasharray="8 8"><path d="M400 0V1000'
 for level in ([50,320,590] if plan else [2,175,460,620,830,998]):grid+=f'M0 {level}H800'
 return '<div class="chart" '+('style="height:320px"' if plan else '')+'>'+grid+'"/></svg>'+im(vw(name,variant),'art')+'</div>'
def notes(*items):
 return '<aside>'+''.join(paneltext(t,p) for t,p in items[:-1])+'<div class="note">'+items[-1]+'</div></aside>'
common='复原设计图　·　以造像自身区分左右。线稿与颜色用于说明设计，未测得绝对尺寸或原色。'
m=sheet('M01','未羊坐像与小座','复原设计图　／　第一次审核 v1.1 后的二维展开',
 '<div class="row">'+fig(imagebox(vw('四分之三'),492),'四分之三视图　·　取第十图原有斜向，未假设 45°','370px')+fig(imagebox(vw('正面'),492),'正面设计　·　正对坐像','325px')+
 notes(('从哪幅图出发','左图沿用《海晏堂西面》第十图的投影关系。下方浅色长台只交代环境，单体到小座下沿。'),('如何读右图','角、口鼻、长物及座体层次沿用已确认的方向。正面展开、身后体量和衣褶均为推定。'),('颜色与虚线','赭色示铜，青灰示石，长物浅色示材质未定。红褐虚线特别标明受遮挡或不确定处。'),'实线也包含设计补全。只有左图可与第十图逐线叠合，右图不能当作第二份历史证据。')+'</div>',common)
m+=sheet('M02','正面与背面','复原设计图　／　立面共用 1,000 格标高',
 '<div class="row">'+fig(plot('正面'),'正面　·　画右为像左')+fig(plot('背面'),'背面　·　画左为像左')+notes(('定位基准','最高角尖为 0，底边为 1,000。中线 X = 400。侧面与正背立面沿用同一标高。'),('衣势不对称','高掌、高侧衣隆在像左。换到背面后出现在画左，背部只按袍服包络收拢。'),('背面如何补全','不添加辫发、尾部、腰带、扣结及服饰图案。背侧曲线和下摆收拢方式仍可调整。'),'水平参考线从上到下经过角尖、眼线、高低衣隆、座面和座底。详见《比例与定位点》。')+'</div>',common)
m+=sheet('M03','从两侧看向座中','复原设计图　／　观察位置按造像自身左右命名',
 '<div class="row">'+fig(plot('左侧'),'左侧　·　鼻朝画左，高掌在近侧')+fig(plot('右侧'),'右侧　·　鼻朝画右，低掌在近侧')+notes(('口鼻与额角','鼻向前，角向后。两角尖故意错开以便辨读。角长、后掠量和根部厚度均未实测。'),('手与衣袖','左视高袖遮住低手。右视低袖在前，持物从其后抬起。不要把两个投影中的物件长度直接相减。'),('袍身与小座','侧面上板深 540 格，前后缘为 130、670。衣摆在其内接触座面，不延伸到共用长台。'),'横向记录自前向后递增的 Z 值。右侧图取 800 − Z，垂向保持不变。')+'</div>',common)
m+=sheet('M04','座面、衣摆与底边','复原设计图　／　平面图等比例并列，图框 800 × 640 格',
 '<div class="row">'+fig(plot('俯视',plan=True),'俯视　·　前方在下，画右为像左')+fig(plot('仰视',plan=True),'仰视　·　前方在上，画右为像左')+'</div>'+strip(('平面定位','俯视横坐标沿用正面，纵坐标取 720 − Z。仰视沿左右轴翻转，轮廓相同。'),('小座两层边缘','上板 670 × 540 格，下板 650 × 520 格。仰视所见外圈是上板出挑。'),('斜纹表示缺证','底部只规定外边界。斜纹不代表石纹或内芯，未画榫孔、排水槽、金属件。')),'复原设计图　·　从上方和底部看到的形状均属设计推定。俯、仰两图使用相同显示比例。')
m+=sheet('M05','只改变人身材质','复原设计图　／　相同尺度、相同视角，A 与 B 共用全部轮廓',
 '<div class="row">'+fig(plot('正面'),'A　铜首石身　·　主方案')+fig(plot('正面',True),'B　铜首铜身　·　低置信对照')+notes(('主方案的依据','故宫博物院 S01 和香港文化博物馆展讯 Q4 均分述头、身材质。优先采用石身。'),('保留铜身的原因','S04 记录了人身实证不足的问题，M4 讨论材质异说。未见能直接确认这尊羊像铜身的材料。'),('不随方案改变','头颈、小座、持物、连接位置和姿势共用。七幅图均保留两案，仰视只见小座，画面相同。'),'两案保留至三维比较。此页仅用设色标记分支，未推定铜锈、石种或反射参数。')+'</div>',common)
file(F/'多视图.html',m)
d=''
for i,r in enumerate(drawings,1):
 title,ids,a,_,_,b,_,_,t1,p1,t2,p2,t3,p3=r
 lbl={5:'竖剖及角部均为设计示意，放大率不同　·　斜线只区分剖切范围',6:'A　铜首石身　　　　　　　　　　　　　　　　B　铜首铜身'}.get(i,f'{a}局部　　　　　　　　　　　　　　　{b}局部')
 d+=sheet(f'D{i:02}',title,f'复原设计图　／　{ids}',fig(imagebox(L/('D%02d.svg'%i),390),lbl)+strip((('01　' if i!=5 else '')+t1,p1),(('02　' if i!=5 else '')+t2,p2),(t3,p3)),'复原设计图　·　局部放大只为阅读。线条明暗不代表历史纹饰，部位编号与《部位证据表》一致。')
file(F/'局部详图.html',d)

def neat(headers,rows):
 return '<table><tr>'+''.join('<th>'+v+'</th>' for v in headers)+'</tr>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</table>'
def inset(n,coords):
 x,y,w,h=coords
 return '<div style="position:relative;overflow:hidden;aspect-ratio:%s/%s"><img style="position:absolute;width:%s%%;height:auto;left:%s%%;top:%s%%" src="../%s"></div>'%(w,h,100000/w,-x*100/w,-y*100/h,vw(n))
def loop(heading,rec,cap):
 return '<div class="row">'+''.join(fig(img,c) for img,c in rec)+'</div>'+f'<div class="note" style="margin-top:23px"><b>{heading}　</b>{cap}</div>'
c=sheet('C01','从全图找到未羊','历史版画　／　《海晏堂西面》第十图',
 '<div class="row">'+fig('<div style="position:relative">'+im(v02,'art')+'<div class="mark"></div></div>','V02 全幅加定位框　·　图像未翻转，框线在独立图层','703px')+fig(cut(),'北列未羊　·　V02 等比例局部')+'</div><div class="note" style="margin-top:18px">面向楼前中央贝壳，取画面左侧一列，从贝壳向外数第四尊。蛇在其内、鸡在其外。'+ref('V01','故宫馆藏著录')+' 与 '+ref('V02','本次读图底本')+' 对应同一版面，不能算两个独立目击视角。原始图像文件另附。</div>','V01 故00009172-10/20　·　V02 书格公开图版 8,000 × 4,746 px　·　羊位另参 S01、T03。')
c+=sheet('C02','在相同视角核对轮廓','V02 × M01　／　青色为实线，朱色为遮挡补线',loop('对位方法',[(cut(),'第十图原始局部'),(inset('四分之三',(0,0,1000,1085)),'四分之三复原设计图'),(cut(ov=True),'叠图　·　暂隐排线与环境')],'斜视图直接据版画整理。三栏共用同一窗口，仅等比缩放和平移。透视使远角与远耳缩短，邻座遮住左下部分。无法从单幅版画确定相机焦距、准确方位角或身体进深。')+'<p class="caption">斜视图内坐标 (u, v) 对应 V02 像素 (2312 + 0.376u, 2961.504 + 0.376v)。不作局部拉伸或透视校正。</p>','图上同源校核　·　此页不能证明从其他方向观看时的真实形状。')
def three(box):
 return '<div class="row" style="margin-bottom:13px">'+fig(cut(*box),'V02　原图细节')+fig(inset('四分之三',box),'M01　复原设计图')+fig(cut(*box,ov=True),'同视角叠线')+'</div>'
c+=sheet('C03','角、耳与口部','K01 – K07　／　对应 D01、D02、D03',three((304,25,362,315))+card('两处修订','近耳尖向左上移，远耳尖收短。偏差分别从 2.26、2.27 下降至 0.18、0.19 像素。两处使用同一组读数，不能作为独立检验。')+card('眼与唇线','眼内两处浅斑难分，按眼眶画左尖定位。K05 差 1.72 像素。口部转折 K07 差 1.44 像素，保留线口，不据此决定张口幅度。')+card('不同角度','双角在画面上一斜一立，近耳较低。正面和俯视中的间距、耳长、额宽与鼻孔轮廓只约束设计。'),'图中无羊首背面证据　·　S01、T09 支持群像口部出水，不能给出未羊喷口尺寸。')
c+=sheet('C04','袖口、长物与座前缘','K08 – K18　／　对应 D04、D05',
 '<div class="row">'+fig(cut(268,315,471,348),'持物穿过画左袖前，低手位于其下')+fig(cut(268,315,471,348,True),'复原设计图叠线　·　K08 – K12')+fig(imagebox(vw('四分之三'),240),'M01　相邻衣片与座面')+'</div>'+
 '<div class="row" style="margin-top:16px">'+fig(cut(343,681,635,303),'近角上沿 K14 至座底 K18')+fig(cut(343,681,635,303,True),'复原设计图叠线　·　K13 – K18')+fig('<div class="note" style="font-size:14px">外端 K08 的横向位置接近，纵向差约 1.59 像素。短纹照录，器名留白。远角 K15 遮挡重，差 2.17 像素，不能据此定板宽。下层线脚延续至邻座。</div>','长台从单体中排除')+'</div><p class="caption">上板近角至座底的图面高差约占整像 17%。正面暂取 170 格。凹弧、线脚和接缝无法由正投影实测。</p>','K14 至 K18 的图面高差约 56 像素，K01 至 K18 约 335 像素。两段深度可能不同，所占比例仅供构图。')
c+=sheet('C05','如何理解 18 个点的偏差','V02 原始像素　／　距离取两方向差值的平方和开根',
 '<div class="row"><div style="width:680px">'+neat(['编号','所取特征','首稿 px','本稿 px','可读性'],[(r[0],r[1],f'{float(r[6]):.2f}',f'{r[13]:.2f}',r[14]) for r in new[1:]]).replace('<table>','<table class="compact">')+'</div>'+notes(('平均距离','首稿 1.25，本稿 1.01 像素。修订后中位数 0.95，最大值 2.17，位于遮挡的远角 K15。'),('保留偏差','眼眶 K05、口线 K07、持物 K08 和下板 K17 的距离略大于估读半径。曲线平缓、刻线并行或交界难分，保留原读法。'),('为何不归零','这些点来自同一张图。读线有不确定性，继续逐点挪动会把刻线粗细误当结构差异。'),'估读半径只提示辨认难度。小数用于复算，不能解释为亚像素精度，更不能换算为实物误差。')+'</div>',
 '逐点坐标、方向差、估读半径及改动见《斜视校点.csv》。原始 18 点全部保留。')
c+=sheet('C06','哪些材料能独立补证','照片与实物　／　按对象区分，避免重复计证',
 '<div class="row">'+fig(imagebox(p01,229),ref('P01','摩尔旧照 · 图 10'),'404px')+fig(imagebox(tig,229),ref('Q1','图 4 · 同组虎首'))+fig(imagebox(jade,229),ref('M1','大都会 · 玉羊斜面'))+'</div>'+
 strip(('旧照能核验长台连续','右侧残存的长线脚较清楚，未羊所在侧遮挡多。P02 与此为同一照片。不能从残迹还原羊座背面。'),('同组实物能检验读图方法','其他生肖的口部说明细线可能简化立体结构。虎、猪或马的口腔、毛发、铜成分不能移到羊首。'),('玉雕仅供题材比较','可比较羊首人身、宽袍、坐势与持物。来源、年代和用途均需区分，不复制玉雕背面或器物细节。'))+
 '<div class="note" style="margin-top:17px">未发现能独立核对这尊未羊完整外形的第二个历史视角。'+ref('S01','故宫词条')+'、'+ref('Q4','香港展讯')+' 分述铜首和石身，两份记述的上游关系未定。'+ref('T09','古伯察，卷四第 95 页')+' 可补证口部出水。</div>','P01 皇家不列颠哥伦比亚博物馆 J-00413，依布里斯托大学研究图说　·　G4 苏富比图录封面　·　M1 02.18.730a–l。')
c+=sheet('C07','其余六面可以核对什么','图纸一致性　／　全部采用设计格，缺证处不作史实验收',
 '<div class="row">'+''.join(fig(imagebox(vw(n),149),n) for n in names[:6])+'</div><div style="height:16px"></div>'+
 neat(['跨图项目','共同约束','仍属推定或保留的差异'],[
 ('M02 正背','中线 400，背面 X′ = 800 − X','背部领口、袖后、下摆收束。衣缘允许线宽搭接。'),
 ('M03 左右','眼约 175、耳端 215、座面 830','高掌与低掌的可见范围随遮挡变化。指节仅示意。'),
 ('M04 俯视','两角尖 (246, 287) 与 (554, 241)','对应左视横坐标 433、479。错开是造型选择。'),
 ('M04 仰视','上板宽深 670 × 540，下板 650 × 520','底板空白区缺证。不可读作已知无孔。'),
 ('D04 袍摆','正、俯外廓约 X = 84 至 718','膝前衣褶按各方向整理，无衣下解剖依据。'),
 ('D05 座体','35 + 102 + 33 = 170，共用底界','线脚形状、石种、可拆性与实际连接方式未知。'),
 ('M05 / D06','A 与 B 共享路径，仅替换人身设色','A 石身优先。B 铜身依据较弱，保留至模型阶段。')])+'<div class="note" style="margin-top:16px">第二次审核待确认。请核看角耳与口部、左右手与衣势、小座边界、两案共用关系。通过后才进入三维阶段。</div>','本页为复原设计图。拟建部件、方案及未决点另见《拟建部件与方案表.csv》和《逐项比对.csv》。')
css+='.compact td,.compact th{font-size:14px;line-height:1.25;padding:5px 9px}.compact tr:nth-child(4),.compact tr:nth-child(5){background:#f4e6d6}'
file(O/'史料与图纸对照册.html',c)

