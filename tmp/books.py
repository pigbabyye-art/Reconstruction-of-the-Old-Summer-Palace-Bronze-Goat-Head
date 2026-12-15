from parts import *
import os
from html import escape as E
from urllib.parse import quote
svg='可编辑图稿/未羊_整体读图.svg'
def refs(*ids):
 return ' '.join(f'<a class="ref" target="_blank" href="{E(src[i]["url"])}" title="{E(src[i]["title"])}">{i}</a>' for i in ids)
def url(i):return quote('../'+src[i]['raw'])
def view(i,w,h,x=0,y=0,frac=1,focus=''):
 iw,ih=Image.open(src[i]["raw"]).size;y=y*ih/iw
 return f'<div class="plate" style="width:{w}px;height:{h}px"><img style="left:{-w*x/frac:.2f}px;top:{-w*y/frac:.2f}px;width:{w/frac:.2f}px" src="{url(i)}">{focus}</div>'
def photo(i,w,h):return f'<img class="photo" src="{url(i)}" style="width:{w}px;height:{h}px;object-fit:cover">'
def drawing(w,h):return f'<img alt="据西面第十图绘制的单向整体读图" style="width:{w}px;height:{h}px;object-fit:contain;display:block;" src="{svg}">'
def cap(t):return '<div class="cap">'+t+'</div>'
def box(t,content):return '<aside><b>'+t+'</b><div>'+content+'</div></aside>'
def line(t,s):return '<div class="line"><b>'+t+'</b><p>'+s+'</p></div>'
def row(a,b):return '<div class="grid"><div>'+a+'</div><div>'+b+'</div></div>'
def title(k,h,sub=''):return '<div class="tag">'+k+'</div><h1>'+h+'</h1>'+('<p class="stand">'+sub+'</p>' if sub else '')
def tbl(headers,rows,widths=None):
 return '<table>'+('' if not widths else '<colgroup>'+''.join(f'<col style="width:{w}%">' for w in widths)+'</colgroup>')+'<thead><tr>'+''.join(f'<th>{x}</th>' for x in headers.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{i}</td>' for i in r)+'</tr>' for r in rows)+'</tbody></table>'
def writebook(name,pages,width,height,section):
 style="""@page{size:WWpx HHpx;margin:0}*{box-sizing:border-box} :root{--green:#174b48;--copper:#994726;--tone:#f7f5ef;--line:#c7d0c9;--ink:#203835}
 body{margin:0;background:#d1d4cf;font-family:"PingFang SC","Hiragino Sans GB",sans-serif;color:var(--ink);font-size:20px;line-height:1.66;-webkit-print-color-adjust:exact;print-color-adjust:exact}
 section{margin:0 auto;width:WWpx;height:HHpx;background:#fcfbf7;padding:40px 64px 55px;break-after:page;position:relative;overflow:hidden}
 section:last-child{break-after:auto}
 header,footer{display:flex;align-items:center;justify-content:space-between;color:#557067;font-weight:500;font-size:15px;letter-spacing:1.4px}
 header{border-top:3px solid var(--green);padding-top:12px;margin-bottom:32px}
 footer{position:absolute;left:64px;right:64px;bottom:29px;border-top:1px solid #a2b1ab;padding-top:10px;font-size:14px}
 footer span:last-child{color:#224b42;font:bold 17px Georgia;letter-spacing:2px}
 .tag{font:600 16px/1.6 "PingFang SC",sans-serif;letter-spacing:2.4px;color:var(--copper);margin-bottom:8px}
 h1,h2,.big{font-family:"Songti SC","STSong","Hiragino Sans GB",serif;color:#133f3d;letter-spacing:1px}
 h1{font-size:43px;margin:0 0 20px;line-height:1.25}h2{font-size:28px;margin:27px 0 10px;line-height:1.3}
 .stand{font-size:21px;color:#455a54;line-height:1.7;margin:0 0 21px}p{margin:6px 0 12px}b{font-weight:600;color:var(--green)}
 .plate{position:relative;overflow:hidden;background:#ebeae3}.plate img{position:absolute;display:block;height:auto}
 img{display:block}.photo{object-position:center}.cap{font-size:16px;line-height:1.62;color:#516961;margin:9px 0 15px}
 .ref{font:bold 14px Arial;color:#924626;letter-spacing:.15px;border-bottom:1px solid #bd856a;display:inline-block;margin-right:3px;vertical-align:1px;text-decoration:none}
 aside{display:block;background:#ecf0e9;border-left:4px solid #307365;padding:16px 22px;margin:19px 0;font-size:19px;line-height:1.65}
 aside b{display:block;margin-bottom:4px}
 .grid{display:flex;gap:28px;align-items:flex-start}.grid>div{flex:1;min-width:0}
 table{border-collapse:collapse;width:100%;table-layout:fixed;font-size:18px;line-height:1.58;margin:18px 0 23px}
 th{text-align:left;font-weight:500;background:#204d48;color:#f9fbf8;padding:10px 14px}
 td{vertical-align:top;padding:13px 14px;border-bottom:1px solid #d0d8d1}
 tr:nth-child(even) td{background:#f2f2eb}td:first-child{font-weight:600;color:#194a46}
 .line{border-top:1px solid var(--line);padding:14px 0 10px}
 .line>b{font-size:21px}.line p{margin:4px 0 5px;font-size:19px;line-height:1.65}
 .band{display:flex;justify-content:space-between;align-items:center;background:#174b48;color:white;padding:18px 27px;margin:20px 0}
 .band strong{font-size:23px;font-weight:550}.note{font-size:16px;color:#526861}
 .mark{position:absolute;box-sizing:border-box;outline:3px solid #b44224;box-shadow:0 0 0 6px #ffffffbb}
 .labels{height:44px;position:relative;color:var(--green);font-size:18px}
 .labels span{position:absolute;transform:translateX(-50%);top:7px}
 .labels .key{background:#9d442a;padding:0 16px;color:white}
 .sep{font-size:15px;font-weight:500;color:#9a492b;letter-spacing:2px}
 .pair{display:flex;justify-content:space-between;align-items:start;gap:27px}
 .light{color:#84502e}.mini td,.mini th{padding:9px 13px;font-size:17px}
 .tight td{padding:10px 14px}
 .sourcelist{display:grid;grid-template-columns:1fr 1fr;gap:18px 28px}
 .sourcelist div{font-size:17px;line-height:1.6;border-top:1px solid #b0bdb4;padding-top:11px}
 .sourcelist a{color:#834528;font-weight:600;text-decoration:none}
 .sourcelist p{margin:3px 0 0}
 @media screen{section{margin:20px auto;box-shadow:0 5px 16px #15201a22}}""".replace('WW',str(width)).replace('HH',str(height))
 txt='<!doctype html><html lang="zh-CN"><head><meta charset="UTF-8"><title>'+name+'</title><style>'+style+'</style></head><body>'
 for i,body in enumerate(pages,1):
  txt+=f'<section><header><span>长春园　 /　 西洋楼　 /　 海晏堂</span><span>{section}　 ·　 第一轮审核</span></header><main>{body}</main><footer><span>未羊坐像　 ·　 研究稿 1.0　 /　 2026.12.14　 /　 内部考证</span><span>{i:02d} / {len(pages):02d}</span></footer></section>'
 (F/(name+'.html')).write_text(txt+'</body></html>')
def mark(x,y,w,h):return f'<div class="mark" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>'
pages=[]
pages.append(title('第一、二阶段　｜　形制考证报告','圆明园海晏堂 · 未羊坐像','羊首、承托身像与石质小座的整体形制研究')+
'<div class="pair"><div>'+drawing(490,565)+'</div><div style="width:306px;padding-top:20px">'+
line('定位','面向海晏堂西立面，羊在画面左列，从中央贝壳向外数第四尊。相邻的蛇与鸡帮助确认位置。'+refs('V01','T03'))+
line('形貌','建议保留两支细长尖角、前伸口鼻、交叠袍领和一膝较高的坐势。手前有长条形物，名称待考。'+refs('V02'))+
line('边界','单体止于像下小座的下缘。下方贯通多尊的装饰长台仅作环境参照。'+refs('V02','P01'))+'</div></div>'+
box('本轮可以确认到什么程度','位置、图上轮廓与组合关系已有可复查的依据。羊像细部主要来自同一幅铜版图。旧照片能检查遗址关系，未能提供羊首原件的多角度照片。精确尺寸、背面、持物名称和身像材质仍需保留不确定性。')+
'<div class="band"><strong>45 条资料记录</strong><strong>11 份图像文件</strong><strong>19 项部位判断</strong></div>'+
cap('条目包含同源图版、原图与局部、现代研究及待核线索。编号可点击查看出处，详细定位见《来源索引》。本页草图为单一视角的研究性转绘，色彩仅区分部件。'))
pages.append(title('01　 /　 方位与图版','先认西立面，再从贝壳数起','第十图的题签位于右上。面对西立面向东看，北在画面左侧。池后中央的大贝壳与相邻两列生肖提供了稳定的方位参照。')+
view('V02',832,494,focus=mark(249,306,23,44))+cap('V02　《海晏堂西面》十，全图。红框圈出本次研究的未羊位置。可见题签、楼梯、贝壳与两列生肖。'+refs('V02','V06'))+
line('馆藏锚点','故宫博物院将此景著录为故00009172-10/20。故宫藏本图像 V01 与书格镜像 V02 均可见左列羊形。两个数字版本来自同一图版，只能算一条历史图像依据。'+refs('V01','V07'))+
line('采用哪个历史状态','以清代西面第十图所绘的完整使用状态为工作目标。故宫讲座纪要记组图于 1781 年启动，1786 年完成。这个范围说明绘刻时间，不能推算羊首的具体铸造日期。'+refs('V05'))+
line('排除另一座海晏堂','国家图书馆陈健辨明，样式雷排架 332-0050:2 属光绪时期西苑的同名楼。其生肖持莲花电灯，不宜据此为本像补画灯具。'+refs('V06')))
labels='<div class="labels">'+''.join(f'<span class="{("key" if i==2 else "")}" style="left:{x}%">{name}</span>' for i,(name,x) in enumerate(zip('猪鸡羊蛇兔牛',[15,29,44,56.5,70.7,83])))+'</div>'
pages.append(title('02　 /　 羊位核对','内侧第四尊，外侧第三尊','内侧以中央贝壳为起点。下面保留图面原方向，左边是北列外端，右边靠近贝壳。')+
view('V02',832,311,.237,.615,.174,mark(310,35,118,211))+labels+
cap('V02　画面北列。可先找到右端的牛角、兔耳与蛇颈，再向外找到羊首及鸡喙。文字标签是本次辨读，原版无逐像题名。'+refs('V02','S01','T03'))+
view('V01',832,262,.246,.581,.177)+cap('V01　故宫藏本对应位置。邻像、座面及楼梯方向与上图一致。另一印本的清晰度能辅助读图，不能验证背面。'+refs('V01'))+
box('为何不直接从图片左端数第四尊','故宫词条列北组牛、兔、蛇、羊、鸡、猪。北京市政府转载的《北京晚报》说明从内向外读。出版图录的次序也相符。正常西面图上左端是外端，若从那里数第四尊，会落到蛇位。'+refs('S01','T03','P10'))+
cap('定位结论针对画面和原有排列。尚无证据把今天散落的某块石件唯一归给羊位。'))
pages.append(title('03　 /　 面部与姿态','轮廓能读到哪一步','本页只判断第十图实际画出了什么。图中墨线、阴影和遮挡都可能影响读法。以下两处为同图局部。')+
'<div class="pair"><div>'+view("V02",371,416,.289,.624,.047)+cap('V02　未羊局部。斜持物伸向画面左上。')+'</div><div style="width:426px">'+line('头部　H01–H05','两支细长尖角分别向画面左后和上方延伸。近耳下垂，面部向右，口鼻较长。不同投影长度不足以证明角本身不对称。')+line('身像　B01–B03','颈下可见多道弧线。袍领斜叠、双袖宽，双手一高一低。画面右侧衣下隆起，左侧衣摆折向座面。按一侧支膝理解，不指定被衣物遮蔽的脚位。')+'</div></div>'+
'<div class="pair"><div>'+view('V02',371,245,.285,.627,.094)+cap('V02　羊、蛇、兔的局部。兔前可见放射状的扇骨。')+'</div><div style="width:426px">'+line('持物　B04','羊像所持长物外端圆钝，靠手处收窄。同图兔像的开扇有放射扇骨，这里没有相同结构。另一件生肖玉雕的书卷、展览说明的玉笏都不能据此直接定名。'+refs('T11','T12'))+'</div></div>'+
box('工作处理','保留尖角与细长持物的可见轮廓，暂不补扇轴、卷芯、刻字、环形盘角或复杂须毛。角的立体弧度、品种和精细表面不在本轮定稿范围。'+refs('V02','T05','T07')))
pages.append(title('04　 /　 石座和池岸','单体的底座止于哪里','版画中的小座随每尊身像重复，下方的长台则横贯多尊。先分清两层，才能决定模型的下界。')+
view('V02',832,248,.237,.657,.174)+cap('V02　座面下可见分立的薄板、内收弧面和底缘。更低的通长线脚与重复框饰没有逐尊断开。'+refs('V02'))+
view('P01',832,310)+cap('P01　摩尔摄海晏堂残址，布里斯托大学文章图 10，著录 J-00413。画面较清楚的是右侧长台，羊位所在左翼遮挡严重。'+refs('P01'))+
line('建议的单体范围　C01–C02','包括羊像下方的小座，暂以近矩形顶板、内收腰部和较宽的下缘表达。把长台仅画成环境线。未见小座背面，不能断言四边造型完全相同。')+
line('尺寸边界　C03','郭黛姮的著作节选提到石雕基座约高一米，未给出起止位置及羊位实测。不能将这一数值赋给独立小座，也不能用版画纸幅直接换算雕像尺寸。'+refs('S08','V01')))
def pairphoto(i,j,caption,caption2):
 return row(photo(i,402,262)+cap(caption+refs(i)),photo(j,402,262)+cap(caption2+refs(j)))
pages.append(title('05　 /　 旧照的时间界限','遗址可查，原像细部不可查','以下照片拍摄于 1860 年以后，贝壳、阶梯和池壁有助定位，断石未必还在原处。')+
pairphoto('P03','P02','P03　奥尔默，1873 年。MIT 图说明确提到生肖像已缺失。','P02　摩尔，约 1877 年。与上页 P01 局部为同一底图，不能重复计证。')+
pairphoto('P05','P08','P05　查尔德，图说署 1877 年。西入口与贝壳可见，两翼不完整。','P08　喜仁龙，图说署 1922 年。残壁状况不能直接用于复原盛时表面。')+
box('本轮实际查阅的图像范围','共留存 7 份旧照图像，摩尔全景和局部合并后为 6 个画面。另两幅为图说署 1919 年的甘博远景和 1922 年喜仁龙远景。采访中提到的 21 张照片属于其他研究团队的整理数量。'+refs('P07','P09','S13','V10'))+
cap('照片为文献阅读版，完整画幅与具体使用限制见影像辨识表。P03 所用图像版本来自中国摄影出版社图文，MIT 页面用于核对内容和年代。'))
pages.append(title('06　 /　 文字记录与材料','铜首有据，身像材质有保留','不同史料承担不同的证明任务。群像的称呼、同组实物的检测与专门针对未羊的证据须分别使用。')+
tbl('材料与位置|能够支持|不能据此确定',[
('古伯察，1858 年<br>第四卷第 95 页<br>'+refs('T09'),'记蒋友仁、水钟与十二动物，分列池两侧，水由口中射向池内。','作者没有说明亲见羊像。文中没有给出羊角、出水孔或身像尺寸。'),
('官书及档案研究<br>'+refs('T06','T07','V05'),'长春园环境、其他水法铜兽、组画绘制与刻印过程。','别处喷泉的铜羊不能直接当作未羊。未核得羊像专属制造清单。'),
('蓄水楼考古简报<br>'+refs('T08'),'供水建筑和系统调整的线索，附内务府奏案出处。','水管调整不能推出羊像换形。未提供羊首内部管径。'),
('故宫与国博<br>'+refs('S01','S10','S05'),'故宫分述铜首与石身。同组兔、鼠、马首可作铜质与工艺参照。','马首成分、兔首耳形及牛首高度都不能移用于羊首。'),
('身像材质异议<br>'+refs('S04','S07','S09'),'有机构说明主张石质身像。管理处早期访谈及新闻综述保留材质疑问。','目前未见羊位检测或具名残件。群像统称铜像也不能单独证明全身为铜。'),
('当代复原与仿件<br>'+refs('T02','S11','S12'),'可辨认现代制作方式以及对历史版画和同组实物的借用。','同一图像的现代再造不能拿来独立证明原作。')
],[25,35,40])+
box('本轮取舍　H06、B05、C04','草图用暖色区分铜首，灰绿色表示暂按石质理解的身像。颈下弧线、衣领与座面仅描述外观，不据此画出焊口、榫眼和暗管。若发现可确证的原件分析或材料支领档案，再修订。')+
cap('史料可证范围以逐项说明为准。古籍转录和论文所引档案不等于调阅了档案原件。'))
pages.append(title('07　 /　 复核路径','从草图回到原始材料','点选下列条目的题名可打开来源。其余条目、传递关系、时间和限制见随附 CSV。工作文件中的编号与本报告、图册一致。')+
'<div class="sourcelist">'+''.join(f'<div><a href="{E(src[i]["url"])}">{i}　{n}</a><p>{z}</p></div>' for i,n,z in [
('V01','故宫博物院 · 西面第十图','核馆号、原题和铜版图中羊位。'),
('V02','第十图高清数字版','按左上角原点，定位横向 2312–2688、纵向约 2962–3370 像素。'),
('V05','故宫学研究院 · 陈辉讲座','第二部分说明制图时间、起稿和刻制。'),
('V06','国家图书馆 · 两座海晏堂','第 36 页。辨明长春园与西苑两处建筑。'),
('S01','故宫博物院 · 海晏堂大水法','查北组生肖、石台与分材说明。'),
('T03','北京市政府 · 海晏堂兔首','查从内向外的北列顺序。'),
('T09','澳门虚拟图书馆 · 古伯察','第四卷第 95 页。检索 douze animaux。'),
('T08','北京市文物局 · 蓄水楼简报','查刊页 88–89 的水法系统史料。'),
('P01','布里斯托大学 · 摩尔旧照','图 10，J-00413。对照石台及破损。'),
('P03','MIT · 奥尔默 1873 年图说','西面照片图说标明生肖像缺失。'),
('P10','中国摄影出版社 · 旧照图录','核查全景、不同年代影像及图说。'),
('S08','郭黛姮 · 海晏堂节选','图 4–5 之间。基座估值缺少量测界线。'),
('V08','文史广东 · 五首重聚展报道','2023 年报道列羊首为下落不明。'),
('V09','杭州网 · 兽首的凝望','2026 年展览专题仍将羊首列为下落不明。')
])+'</div>'+box('本次请审核整体方向','请结合《整体草图与争议对照》确认羊位、姿态、单体下界和保留意见。没有可靠尺寸或另一视角时，宁可保留未知，不把图面比例和暂用配色写成史实。'))
writebook('形制考证报告',pages,960,1360,'考证报告')
art=[]
art.append(title('图版一　 /　 同向读图','从原版局部到整体草图','两图均沿用第十图的方位，面部朝画面右侧。右图把姿态、服装和小座从相邻生肖及建筑背景中分离出来。')+
'<div class="pair"><div>'+view('V02',540,594,.289,.624,.047)+cap('01　V02 原始数码图局部。局部放大只便于读线，不增加有效细节。'+refs('V02'))+'</div><div>'+drawing(576,594)+cap('02　第一轮矢量草图。暖色、灰绿仅作分区，虚线标出遮挡处的推定延伸。')+'</div></div>'+
'<div class="note">原图以放大阅读窗口呈现。草图为同一视角的形制解释，不能作为第二份独立证据。</div>')
art.append(title('图版二　 /　 轮廓与部位','哪些线条可以先保留')+
'<div class="pair"><div style="width:577px">'+drawing(567,650)+cap('图示只表达轮廓与连接。底部浅色斜带表示相邻长台，不计入单体。')+'</div><div style="width:543px">'+
line('01　角与耳　·　H01–H03','按画面表达两支细尖角及近耳下垂的轮廓。远侧轮廓短小，暂不展开为可测的三维角度。')+line('02　口鼻与颈　·　H04–H06','保留前伸口鼻、口缝与颈下弧线。暖色用来区分头部，不指定铜色与合金配方。')+line('03　衣袍与持物　·　B02–B04','画面左侧露出的长条物外端圆钝，内端经过上方手部。仅保留此形，不作玉笏、书卷或折扇定名。')+line('04　坐势　·　B01、B05','画面右侧衣下轮廓上提，低侧衣摆沿座面铺开。暂按一膝较高理解，另一腿的实际折法仍未知。')+line('05　小座　·　C01–C04','薄板出挑，腰部内收，底缘外展。邻座挡住的部分用红褐色虚线，不在小座上复刻下层长台的整排框饰。')+'</div></div>')
art.append(title('图版三　 /　 争议与选择','保留哪些解释，暂缓哪些细节','本轮有材料和器名上的分歧。尚未查到第二种具有直接羊位依据的完整外形，暂交一套主体轮廓。')+
'<div class="pair"><div>'+view('V02',350,230,.302,.626,.021)+cap('头部　·　角在图面上细长，背向未知。')+'</div><div>'+view('V02',350,230,.300,.647,.022)+cap('持物　·　上端收圆，手前有横向分界。')+'</div><div>'+view('V02',384,230,.292,.671,.046)+cap('台座　·　左边受邻座遮挡，下方长台连续。')+'</div></div>'+
'<div class="tight">'+tbl('分歧|本轮建议|替代解释和限制|何时改图',[
('身像材料','以铜首、石身为工作读法。'+refs('S01'),'“铜像”可泛指整组。早期访谈记录了人身材质未定的意见。'+refs('S04','S09'),'能定位到原像的检测报告、残件或清册。'),
('手前长物','保留略收分的条状外形。'+refs('V02'),'笏、卷、闭扇仍可讨论。玉雕类比及群像说明不足以确定。'+refs('T11','T12'),'原图题识或逐像器物清单。'),
('单体下界','小座下缘止，长台只作背景。','把长台分割成独立高柜会加入未证实的分界。'+refs('P01','S08'),'原位测绘和石件编号能对应羊位。'),
('体量比例','按画面同向比例控制草图。','角尖至小座下缘的投影高度记为 100，座面前角约在 83 处。该比例含透视影响。','有可靠标尺和可比视角才换算实物尺寸。')
],[15,23,37,25])+'</div>'+cap('比例读点见《检索日志》。此处以画面上方向下计，草图版号与报告均为 1.0。'))
writebook('整体草图与争议对照',art,1280,1080,'整体读图')
