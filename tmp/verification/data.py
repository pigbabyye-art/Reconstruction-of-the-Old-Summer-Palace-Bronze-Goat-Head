from pathlib import Path
from PIL import Image
from html import escape as e
import hashlib,shutil,csv,json
root=Path.cwd()
D=Path('tmp/verification')
art=Path('01_史料/同组兽首')
dst=Path('02_形制/专项考证')
date='2026-12-14'
def savecsv(dest,rows):
 with dest.open('w',encoding='utf-8-sig') as f: csv.writer(f).writerows(rows)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def readcsv(f):
 with open(f,encoding='utf-8-sig') as s:return list(csv.reader(s))
paths={r[0]:r[10] for r in readcsv('01_史料/来源索引.csv')[1:]}
paths.update({
'Q1':'https://www.getty.edu/publications/getty-research-journal/21/fragmented-bodies-substitute-bodies/',
'Q2':'https://macaudailytimes.com.mo/files/pdf2024/4597-2024-10-31.pdf#page=1',
'Q3':'https://www.gcs.gov.mo/news/detail/zh-hans/N25AaTmUCW',
'Q4':'https://www.info.gov.hk/gia/general/brandhk/0109004.htm',
'Q5':'https://www.christies.com/en/lot/lot-1789540',
'Q6':'https://www.mct.gov.cn/whzx/whyw/202012/t20201201_903422.htm',
'Q7':'https://zyk.bjhd.gov.cn/jbdt/auto4569_51864/auto4569_58656/auto4569/auto4569/202310/t20231023_4625313_hd.shtml',
'Q8':'https://www.chnmuseum.cn/zx/gbxw/201307/t20130718_1590.shtml',
'M1':'https://www.metmuseum.org/art/collection/search/42102',
'M2':'https://www.dpm.org.cn/collection/jade/230799.html',
'M3':'https://digitalarchive.npm.gov.tw/Collection/Detail/48666?dep=U',
'M4':'https://escholarship.org/content/qt9br909b4/qt9br909b4.pdf#page=70',
'M5':'https://hdzx.bjhd.gov.cn/2019/zxyx/szxw/202512/t20251201_4795108_hd.shtml',
'M6':'https://www.bjwmb.gov.cn/wmdt/hdq/10118877.html',
'U1':'https://www.dpm.org.cn/Uploads/File/2018/06/05/u5b166a41a8b82.pdf#page=28',
'U2':'https://wwj.beijing.gov.cn/bjww/resource/cms/article/362762/676814/2019080115351760697.pdf#page=34',
'U3':'https://isprs-archives.copernicus.org/articles/XLII-2-W5/335/2017/isprs-archives-XLII-2-W5-335-2017.pdf#page=4',
'U4':'https://visualizingcultures.mit.edu/garden_perfect_brightness_03/ymy303/e201.htm',
'U5':'https://commons.wikimedia.org/wiki/File:Looting_of_the_Yuan_Ming_Yuan_by_Anglo_French_forces_in_1860.jpg',
'U6':'https://www.dpm.org.cn/Uploads/File/pdf/2d/f5/a4/2df5a4d604e7ed2a46d6f4a610634675.pdf',
'U7':'https://www.tsinghua.edu.cn/info/1182/46587.htm',
'U8':'https://www.info.gov.hk/gia/general/200401/09/0109164.htm',
'U9':'https://wwj.beijing.gov.cn/bjww/resource/cms/article/362762/659344/2018100814164098875.pdf#page=96'})
def l(k,title):return '<a target="_blank" rel="noopener" href="'+e(paths[k])+'">'+title+'</a>'
files={'V02':next(Path('01_史料/铜版图').glob('V02*jpg')),'P01':next(Path('01_史料/历史照片').glob('P01*'))}
for k in ('023','024','025'):files[k]=next(Path('01_史料/类比器物/Met42102').glob('*'+k+'.jpg'))
files['met']=Path('01_史料/类比器物/Met42102/DT5058.jpg')
raws=[['编号','图名','原图来源','页码或图号','图像来源网址或原文件','本地位置','宽','高','原字节SHA-256','范围','核对日']]
def register(k,source,dest,title,ref,loc,uri,terms='本地课程研究。图像版权归原权利人，未核公开转载许可。'):
 if dest.exists():assert digest(dest)==digest(D/source)
 else:shutil.copyfile(D/source,dest)
 files[k]=dest
 with Image.open(dest) as im:w,h=im.size;im.verify()
 raws.append([k,title,paths[ref],loc,uri,str(dest),w,h,digest(dest),terms,date])
for n,title,loc in [(3,'猴、猪｜纽约苏富比，1987','图3，87-P18570，拍品134、135'),(4,'虎｜伦敦苏富比，1989','图4，89-P5233，封面'),(5,'马｜香港苏富比，2007年图录','图5，2771-007，拍品1321，图录不证明交易成交'),(7,'鼠、兔｜Patricia J. Yu 摄于中国国家博物馆，2014','图7，前方玻璃横线横过耳部')]:
 register('G'+str(n),f'gt{n}.jpg',art/('G'+str(n)+'_'+title.split('｜')[0]+'.jpg'),title,'Q1',loc,f'https://www.getty.edu/publications/getty-research-journal/21/iiif/fragmented-bodies-substitute-bodies-fig-{n}/fragmented-bodies-substitute-bodies-fig-{n}/static-inline-figure-image.jpg')
for n,k in [(779,'牛'),(777,'虎'),(781,'猪'),(783,'猴')]:
 register('A'+str(n),f'm{n}.jpg',art/(f'A{n}_'+k+'.jpg'),k+'｜保利美高梅博物馆开幕宣传图，2024-10-31','Q2',f'《Macau Daily Times》当期第1页，图像对象 {n}，原嵌入JPEG字节，未用印刷软蒙版。宣传图仅用于核对可见轮廓。',paths['Q2'])
ad=Path('01_史料/类比器物/故宫青玉十二生肖')
ad.mkdir(exist_ok=True)
for n in [2,3,6]:
 register('J'+str(n),f'jade{n}.jpg',ad/f'故00093610_2016{n}.jpg','故宫青玉十二生肖｜'+{2:'盒与组像',3:'执杆者',6:'提环状器物者'}[n],'M2','故00093610，网页图片2016'+str(n)+'，序号不作生肖次序','https://img.dpm.org.cn/Uploads/Picture/dc/2016'+str(n)+'%5B1024%5D.jpg')
if (D/'mitpic.jpg').exists():
 register('F1','mitpic.jpg',Path('01_史料/铜版图/法国画报1860_杜朗_图录版.jpg'),'杜朗｜法国画报 1860 年 12 月 22 日，MIT 图录版','U4','ymy7121，未核完整原刊',json.load(open(D/'miturl.json'))['mitpic.jpg'])
savecsv(art/'专项图像索引.csv',raws)
# Order follows the two rows, counting from the central shell toward either end.
heads=[
('牛','北一',3065,2991,134,'A779',(.5,.5,1.1),'角下有耳，角尖走向未定','图上两角从额顶向上弯，耳在角下，鼻端前伸。','正面照见双角横展后转折，吻部宽，鼻孔突出。佳士得文字另记角尖向前。','角和耳的上下关系可用。正面与斜侧视角不同，不能从纸面两条曲线还原角的前后弯度。','Q2 Q3 Q5','正面 · 展馆宣传图'),
('兔','北二',2871,2999,147,'G7',(.608,.672,.47),'长耳可靠，开合角未定','两支长耳明显高出头顶，吻部画得尖长。','国博展柜照中耳体厚、有内凹，吻端较钝。玻璃横线穿过耳部。','竖耳这个特征相符。耳根间距、张角和吻长都受视角影响，不能把线间留白当作实际间隙。','Q1 S10 Q8','斜俯视 · 国博展柜右'),
('猪','北六',2119,3118,121,'G3',(.68,.41,.45),'垂耳与长吻相合，口部被简化','大耳垂在面侧，鼻端前突，嘴巴近似一条窄缝。','斜侧照能看到耳叶下垂、鼻盘隆起、上下颌之间的空间和牙齿。','可参考耳叶与脸颊的关系。嘴部的刻线无法给出真实开口高度，也不能据此判断有没有牙齿。','Q1 Q2 Q3','侧向 · 图录右件'),
('鼠','南一',4920,3009,95,'G7',(.29,.58,.328),'窄吻可辨，耳缘不清','眼近圆，吻部向前收尖。耳朵只占很少几道线。','国博展柜左件有细长面部、突眼与竖起的耳廓。玻璃横线遮挡头顶。','两者均能辨出狭长的吻部。图照中耳根均有干扰，不给耳厚和眼球突出量赋值。','Q1 S10 Q8','斜俯视 · 国博展柜左'),
('虎','南二',5083,3014,100,'G4',(.497,.598,.894),'版画难以预示张口幅度','短耳、宽脸，口部主要是短线，未清晰刻出上下齿列。','斜正面照可见宽阔口腔、显露的上下牙齿和颊边毛束。','张口与牙列是最有用的反例。即使图线清楚，也不能把窄口线当作闭口证明。','Q1 Q2 Q3','斜正面 · 图录封面'),
('马','南四',5429,3045,123,'G5',(.5,.531,1.27),'鬃毛可见，发束细节失真风险高','侧向马头有长吻和几道鬃线，嘴前另有线条经过。','正面有分束额发、独立的鼻孔轮廓与细密表面刻纹。','正视图不能校准侧向吻长。可确认版画省略大量细纹，不能由羊颈弧线数倒推毛束数量。','Q1 Q6 S05','正面 · 香港图录'),
('猴','南五',5633,3070,99,'G3',(.266,.408,.408),'眉眼和口周有立体起伏','眼与耳可辨，鼻端短，面中留白较多。','图录斜面照可见圆顶、眉眼外缘连续起伏、鼓出的眼球和张开的嘴。','轮廓可作识别。眼窝深度、唇厚或整圈毛发的边界无法由留白决定。','Q1 Q2 Q3','斜正面 · 图录左件')]
lamb=('羊','北四',2493,3030,137,'023',(.535,.427,.372),'细尖双角仅有单幅图像','可见两支尖角、向下的近耳和前伸口鼻。','玉羊也有长吻，角却从头顶向后下方弯。','右图只作题材比较。没有获得原羊首的另一视角，无法计算角的真实长度和弧度。','V01 M1 M4','斜面 · 清代类比玉雕')
def box(k,s):
 w,h=Image.open(files[k]).size
 x,y,wf=s
 return (round(w*x),round(h*y),round(w*wf))
dat=[['生肖','自贝壳向外位置','V02图框中心x','中心y','显示框边长（像素）','对照图编号','对照图性质','对照框中心x','中心y','显示框边长（像素）','对照角度','版画所见','对照物所见','判断及限制','依据编号','来源地址']]
for key,loc,x,y,dim,obs,coord,brief,a,b,c,sources,view in heads+[lamb]:
 dat.append([key,loc,x,y,dim,obs,'类比玉雕，排除在七首之外' if key=='羊' else '同组传世兽首图像',*box(obs,coord),view,a,b,c,sources,' | '.join(paths[k] for k in sources.split())])
savecsv(dst/'七首与未羊对照坐标.csv',dat)
paths['U10']='https://visualizingcultures.mit.edu/garden_perfect_brightness_03/ymy3_essay_02.pdf#page=2'
for k,n,v,t in [('F1',156,'ymy7121','杜朗_法国画报1860'),('F2',212,'ymy7102','Fortavion_圆明园')]:
 register(k,f'fig{n}.jpg',Path('01_史料/铜版图/'+k+'_'+t+'.jpg'),t+'｜Lillian M. Li 编释，MIT 图录据图','U4',v+'，第2章图录第'+('2' if n==156 else '3')+'页，原嵌入 JPEG '+str(n)+'，未加画。',paths['U10'][:-1]+('2' if n==156 else '3'))
savecsv(art/'专项图像索引.csv',raws)
def vwin(k,b,ratio=1):
 w,h=Image.open(files[k]).size
 x,y,d=b
 ty=(.5-y*ratio/d)*100;tx=(.5-x/d)*100
 return f'width:{100*w/d:.6f}%;left:{tx:.6f}%;top:{ty:.6f}%;'
def crop(k,b,label,ratio=1):
 return f'<button type="button" class="crop" aria-label="{label}" style="aspect-ratio:{ratio}"><img alt="{label}" src="../../{files[k]}" style="{vwin(k,b,ratio)}"></button>'
def full(k,label):
 return f'<button type="button" class="full" aria-label="{label}"><img src="../../{files[k]}" alt="{label}"></button>'
def figures(k,b,label,cap,ratio=1):
 return '<figure>'+(crop(k,b,label,ratio) if b else full(k,label))+'<figcaption>'+cap+'</figcaption></figure>'
def refs(s):return '　'.join(l(k,k) for k in s.split())
def page(i,sub,tile,lead,body,notes=''):
 return f'''<section id="p{i}"><header><span>圆明园　 /　 海晏堂　 ·　 未羊坐像</span><span>第一次审核　 ·　 专项补查　1.1</span></header><main><div class="eyebrow">0{i}　／　{sub}</div><h1>{tile}</h1><p class="lead">{lead}</p>{body}</main><footer><span>{notes}</span><span>0{i}　/　07</span></footer></section>'''
def pair(a,feature=False):
 k,loc,x,y,m,g,b,brief,seen,info,advice,ids,view=a
 im=crop('V02',(x,y,m),k+'位 · 第十图局部')
 real=crop(g,box(g,b),k+' · '+view)
 if feature:
  return f'<div class="unit"><div class="lbl"><b>{k}</b>　{loc}<span>{"类比玉雕" if k=="羊" else "传世兽首"}</span></div><div class="pair">{im}{real}</div></div>'
 return f'''<div class="comparison"><figure>{im}<figcaption>第十图 · {loc}　框宽 {m} px</figcaption></figure><figure>{real}<figcaption>{g}　{view}</figcaption></figure><div><h3>{k}　<span>{brief}</span></h3><p>{seen}{info}</p><p class="judgment">{advice}</p><div class="ref">{refs(ids)}</div></div></div>'''
def callout(title,body):return f'<div class="note"><b>{title}</b><div>{body}</div></div>'
def para(title,body):return f'<h2>{title}</h2><p>{body}</p>'
def line(title,a):return f'<div class="line"><h3>{title}</h3><div>{a}</div></div>'
def bl(k,t):return l(k,t)
register('T07','T07.png',art.parent/'附表三_故宫博物院院刊2013第5期第121页.png','张丽《清宫铜器制造考》续附表三','U1','PDF第28页完整页面渲染，非清代档案原件',paths['U1'])
savecsv(art/'专项图像索引.csv',raws)
