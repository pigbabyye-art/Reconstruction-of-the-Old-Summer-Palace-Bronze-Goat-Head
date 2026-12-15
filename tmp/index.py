from pathlib import Path
import json,csv,shutil,hashlib,html,re
from urllib.parse import quote
from PIL import Image
from collections import Counter
D=Path('01_史料')
F=Path('02_形制')
def savecsv(path,header,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as w:
  a=csv.writer(w);a.writerow(header.split('|'));a.writerows(rows)
def load(k):return json.load(open('tmp/'+k+'_sources.json'))
src={x['id']:x for key in ['stone','text','photo'] for x in load(key) if x['id'] not in ['T01','T04','T13','S15']}
for s in src.values():
 for k,v in s.items():
  if isinstance(v,str):s[k]=v.replace('T01','S01').replace('T04','S08').replace('T13','S03').replace('S15','T07')
src['T07']['locator']='刊页100（PDF第7页）景观性铜器段及附表乾隆十五年三月十三日、十一月十三日两条'
src['T03']['family']='北列内外次序的现代解说，和S01不能计作两份清代记载'
base='https://shuge.7rs.net/'+quote('古图/西洋楼透视图铜版画.20幅.清乾隆年间内府雕版.图片/')
def add(i,t,by,date,url,loc,kind,claim,limit,fam,local=''):
 src[i]=dict(id=i,title=t,by=by,date=date,url=url,locator=loc,kind=kind,claim=claim,limit=limit,family=fam,local=local)
add('V01','圆明园铜版画册·海晏堂西面','故宫博物院','清代，组图1786年完成，见 V05','https://www.dpm.org.cn/collection/paint/370850.html','故00009172-10/20，右上题名，正中大贝壳左侧六像','清代铜版图，馆藏页面及图像均已核','楼前贝壳两翼各有一列坐像。可识北列羊位与台面轮廓。','馆方著录纵65、横100厘米指版画。铜版画只能直接证明图中表现。','西面十','tmp/prints/dpm.jpg')
for i,n,f,a,z in [('V02','10.海晏堂西面.jpg','west','第十图，8000×4746像素，右上中文题名与左列羊位','另一个数字版本可辨角、袖、持物外形及小座层次。'),('V03','11.海晏堂北面.jpg','north','第十一图，右上题名与建筑朝向','北侧为楼体和庭院，未提供羊像北侧近观。'),('V04','13.海晏堂南面.jpg','south','第十三图，右上题名与建筑朝向','南侧为楼体和庭院，未提供羊像南侧近观。')]:
 add(i,n[3:-4]+'（第'+n[:2]+'图）','书格公开镜像，西洋楼透视图铜版画图组','清代图版，数字文件目录标2015',base+quote(n),a,'历史版画数字图，已查全图','本次读图。'+z,'数字镜像非原馆著录，未独立确认所藏印本。'+('与 V01 是同一图版，不能按两次历史观察计。' if i=='V02' else '仅作同册视角核查，不用于羊的侧面定型。'),'西面十' if i=='V02' else '同册其他图版','tmp/prints/'+f+'.jpg')
add('V05','连延楼阁仿西洋——圆明园西洋楼铜版图的制作和价值','故宫博物院，陈辉主讲','2026-07-17 讲座','https://www.dpm.org.cn/learing_detail/379500.html','故宫学研究院明清史研究所系列讲座，第二、三部分','清档研究讲座纪要','组画于1781年启动、1786年完成，伊兰泰起稿，造办处参与绘刻。','纪要用于说明图版形成时间和性质，未认定羊位尺寸。','造办处制图研究')
add('V06','国家图书馆“收藏”的两座“海晏堂”','陈健，国家图书馆','网站文件目录2010年11月','https://www.nlc.cn/migrated/www.nlc.cn/newhxjy/wjsy/wjls/wjqcsy/wjd20q/d20qysltdjs/201011/P020101123720458074795.pdf','刊页36，样式雷排架332-0050:2','馆藏辨析，已核PDF','长春园海晏堂西向。光绪朝西苑另有同名建筑，仿生肖持莲花电灯。','排架332-0050:2为中海另一建筑的立面，不能给长春园喷泉定型。','两处海晏堂辨析')
add('V07','Fragmented Bodies, Substitute Bodies','Patricia J. Yu，Getty Research Journal 21','2026','https://www.getty.edu/publications/getty-research-journal/21/fragmented-bodies-substitute-bodies/','图2，Getty Research Institute 86-B26695，DOI 10.59491/EIWD4479','学术文章及馆藏图注','同题西立面第十图著录，正文明确兽首附着穿袍人身。','为同图图像的释读，不能充当另一角度的独立观测。','西面十')
add('V08','时隔163年！五兽首首次重聚圆明园','文史广东，转南方+','2023-10-26','https://www.gdwsw.gov.cn/xwzx/yw/content/post_34060.html','五首重聚展报道中“下落不明”段','机构网站展览报道','点名羊首当时下落不明。','流传状态属时间敏感信息，不能证明不存在早期图像。','2023年重聚展报道')
add('V09','兽首的凝望','杭州网，浙江省博物馆展览专题','2026年专题','https://z.hangzhou.com.cn/2026/ssdnw/index.html','逐件去向中的“羊首铜像”','地方媒体展览专题','专题仍将羊首列为下落不明。','报道未提供原器细节，专题配图无原物身份保证。','2026年杭州展览报道')
add('V10','在数字世界里，“重现”昔日圆明园','清华大学转载周思雅《新京报》','2022年','https://www.tsinghua.edu.cn/info/1182/97060.htm','“重返海晏堂”一节','原团队采访转载','记研究团队整理21张海晏堂历史照片并记录生肖座台。','与 S13 同文，21 是报道中的团队统计，不是本次获取量。','周思雅2022新京报采访')
for i,x in src.items():
 x['group']={'V01':'版10','V02':'版10','V07':'版10','S06':'版10解读','T05':'版10解读','T10':'版10转述','T12':'版10展释','V03':'版11','V04':'版13','T02':'版10再造','S16':'牛首及版10解读','P01':'摩尔01','P02':'摩尔01','P03':'奥尔默01','P04':'奥尔默01','P05':'查尔德01','P06':'查尔德01','P07':'甘博01','P08':'喜仁龙01','P09':'喜仁龙02','V10':'新京报01','S13':'新京报01','S05':'马首检测01','S14':'马首检测01'}.get(i,i)
 x['access']='仅检索文字，原页访问受限' if i in ['S02','S03','T12'] else '已核公开PDF检索文本' if i=='T05' else '已核图文，下载连接另有超时' if i=='T02' else '已核可访问页面、图版或著录，范围见定位与限制'
 x['raw']=''
 if x.get('local'):
  q=Path(x['local']);dest=D/('铜版图' if i[0]=='V' else '历史照片')/(i+'_'+x['title'].replace('/','-')+q.suffix)
  if not dest.exists():shutil.copyfile(q,dest)
  x['raw']=str(dest);x['size']=' × '.join(map(str,Image.open(dest).size))
  x['sha']=hashlib.sha256(dest.read_bytes()).hexdigest()
  x['imgurl']=('https://ggzl-img.dpm.org.cn/ggbwg8/0e55a09e20d24504abc327b219087938.jpg' if i=='V01' else x['url'] if i[0]=='V' else 'https://hpchina.blogs.bristol.ac.uk/files/2022/05/9.-J-00413.png' if i=='P01' else 'https://imagepphcloud.thepaper.cn/pph/image/101/682/'+q.stem.split('-')[1]+q.suffix)
order=sorted(src,key=lambda i:('VPTS'.index(i[0]),int(i[1:])))
savecsv(D/'来源索引.csv','编号|题名|机构或作者|时间及口径|来源类型|证据组|同源关系或材料属性|页码图号及定位|可用判断|边界及异议|链接|本地路径（项目根目录起）|核验方式|查阅日期|使用范围',[[src[i][k] for k in 'id title by date kind group family locator claim limit url raw access'.split()]+['2026-12-14','课程内部考证，公开展示前逐项核对图像使用条件'] for i in order])
imginfo={'V01':('西立面，向东看；原图含装裱边','左列外起第三可定位，细节较小'),'V02':('同版西立面，带法文页号','图像定位首选，单一视角'),'V03':('建筑北面','不可辨羊位'),'V04':('建筑南面','不可辨羊位'),'P01':('西面局部，贝壳和两翼残台','羊位侧遮挡，另一翼分格可见'),'P02':('西面全景，与 P01 同底','无可辨原像'),'P03':('西面，林木遮挡','中轴贝壳仍在，像已缺失'),'P05':('西入口与贝壳近景','没有可用羊像细节'),'P07':('喷水池远景','不以孤立石件定羊座'),'P08':('残壁与贝壳','未能定羊位边界'),'P09':('西面远景','不提供原像背面')}
imgs=[src[i] for i in order if src[i]['raw']]
savecsv(D/'影像辨识表.csv','编号|名称|证据组|时间|作者及出处|构图与视角|辨识结果|不能证明|分辨率|像素处理|网页定位|来源页|图像地址|本地文件|SHA256|使用范围',[[s['id'],s['title'],s['group'],s['date'],s['by'],*imginfo[s['id']],s['limit'],s['size'],'来源文件原样保存，P01 为原网页所刊局部；PDF 仅缩放或选定视窗',s['locator'],s['url'],s['imgurl'],s['raw'],s['sha'],'内部核对，未经逐件授权核查不打包公开'] for s in imgs])
print(len(src),len(imgs))
