"""Compile matched camera plates and evidence panels. No retouching of the renders."""
from pathlib import Path
from hashlib import sha256
import json, csv, struct, os
root=Path(__file__).resolve().parent
os.chdir(root)
raw='01_史料/铜版图/V02_海晏堂西面（第10图）.jpg'
gallery=Path('对照图');gallery.mkdir(exist_ok=True)
cases=[
('未羊坐像与小座','整像斜视','M01',(2328,2967,343,379),'第十图中未羊位于蛇、鸡之间。耳叶、鼻端及高掌处长物均能辨识。','抬展远耳，收短口鼻，调转手中长物。保持坐姿和独立小座的位置。','远耳、口鼻和持物共用一套空间几何。单幅斜视未能确定所有部位的进深。'),
('远耳展开与口鼻轮廓','羊首斜视','M01',(2436,2975,119,112),'近耳下垂，远耳向画右横展。两耳尖的原图横差约 54、纵差约 28 像素。','远耳向上、向前展开。近耳保持下垂并略向前收，耳尖高差由 10.9 增至 28.7 像素。','原图可见的是外轮廓。耳背、耳腔深度和实际转角没有实测数据。'),
('两耳与双角的正面关系','羊首正面','D01',(2434,2975,114,92),'D01 正面近似对称地补出双耳，M01 原图整理则显示一耳横展、一耳下垂。','优先保留版画的两耳高差，双角、额顶和头颈连接位置不动。','本版正面呈不对称姿态。对照的左栏始终是同一幅清代斜视图，不能当作正面原照。'),
('横展耳与鼻端的侧影','左侧轮廓','D02',(2464,3016,87,77),'D02 描出前伸鼻梁、略钝鼻端和唇线。原图没有提供真正的正侧视。','从眉下至鼻端逐渐收短，保留鼻翼与下唇厚度。横展耳在侧面出现透视缩短。','与 R2.0 侧面设计相比，口鼻较短，耳叶进深也发生变化。图中角度只用于检查。'),
('双耳向前展开的位置','双耳俯视','M04',(2459,3008,84,58),'原画给出双耳与角根的遮挡。M04 俯视是据此补绘的原设计。','远耳向外侧打开，近耳从向后斜伸调整为向下折垂，双角的前后错位保持不变。','耳根与耳尖的进深取自三维试配。图片没有提供可直接量取的俯视角度。'),
('长物的露出长度与方向','持物斜视','M01',(2418,3085,153,126),'原图中长物向画左上方伸出。M01 估读轴线约 22°，外端至高掌指缘横距约 58 像素。','以高掌为支点调整方向。可见中线由 28.0° 降至 21.9°，指缘横距从 36.0 增至 57.1 像素。','相对手掌的关系更接近图纸。外端相对座角的横向偏差仍约 69 像素，详见末页。'),
('握点与拇指的接触','高掌近景','D04',(2417,3092,144,115),'D04 保留高掌握物和宽袖遮腕。原图可见指端交叠，不能确认每指的弯曲角度。','保持原有手势，重新定位长物进入掌中的一端。拇指和四指仍然接触长物。','分件间仍有少量嵌合。长物的名称、截面、材料与表面细节都没有定论。'),
('长物与衣袖的俯视关系','持物俯视','M04',(2417,3085,149,126),'版画中长物在宽袖之前，原来的俯视图将外端推得更靠前。','将外端向像右侧展开并回收进深，检查两手、长物和袖面的相互遮挡。','长物两端进深几乎相同，正侧面看起来较陡。这是向原画斜视靠拢带来的变化。'),
('横展耳的反侧观察','另一侧斜视','D01',(2459,3008,85,60),'清代画面中能读出横耳尖及部分上缘。原图未画出耳腔全貌。','从对侧检查横耳的起伏、耳尖收束和角根遮挡，保留耳腔向前的弧度。','横耳的厚度、内部轮廓与反侧形态均为建模推定。'),
('全身与持物的正面关系','整像正面','M02',(2328,2967,343,379),'M02 规定坐姿、肩宽、双掌位置和小座轮廓。原画中的长物与高掌形成斜向关系。','长物向外伸展，原有掌指、交领、衣褶、高低膝和小座网格逐一保留。','持物外端在正面略向外移。底座上板、束腰、下板保持原位，不作整体平移。'),
('下垂耳与下颌转折','右侧轮廓','M03',(2462,3014,91,79),'版画能读出近耳向下，以及鼻端下缘与嘴部之间的转折。M03 用于检查轮廓。','将口鼻缩短量分摊至鼻梁全段，重新衔接下颌曲线，使下唇保持圆转。','耳叶不再向后伸到原图纸的深度，侧面外轮廓与 R2.0 有所偏离。'),
('眼外尖至鼻端的距离','口鼻近景','D02',(2492,3030,59,53),'第十图中，眼外尖与鼻端的水平距离约 35 像素、纵向距离约 26.5 像素。','在第 02 页的斜视机位核对，眼鼻横距从 46.9 缩至 38.8 像素。此页放大展示侧下颌。','保留嘴部线口，未补造喷嘴孔径或内部结构。眼鼻横距仍比原图多约 3.8 像素。')]
def crop(src,iw,ih,box):
    x,y,w,h=box
    return f'<div class="clip" style="aspect-ratio:{w}/{h};--ratio:{w/h:.6f}"><img alt="图版局部" src="{src}" style="width:{iw/w*100:.6f}%;left:{-x/w*100:.6f}%;top:{-y/h*100:.6f}%"></div>'
def refs(i):
    title,tag,code,box,*_=cases[i]
    if code=='M01':
        src='03_图纸/可编辑图稿/四分之三.svg'
        x,y,w,h=box;design=crop(src,1000,1085,((x-2312)/.376,(y-2961.504)/.376,w/.376,h/.376))
    elif code=='M02':
        src='03_图纸/可编辑图稿/正面.svg';design=crop(src,800,1000,(40,0,720,1000))
    elif code=='M04':
        src='03_图纸/可编辑图稿/俯视.svg';design=crop(src,800,640,((212,161,374,352) if i==4 else (106,104,525,425)))
    elif code=='M03':
        src='03_图纸/可编辑图稿/右侧.svg';design=crop(src,800,1000,(315,81,279,268))
    else:
        src=f'03_图纸/局部图稿/{code}.svg';design=crop(src,870,402,((435 if i in [3,8,11] else 0),0,435,402))
    def panel(link,img,caption):
        return f'<div class="ref"><a href="{link}" target="_blank">{img}</a><span>{caption}</span></div>'
    return panel(raw,crop(raw,8000,4746,box),'V02　清代第十图局部')+panel(src,design,f'{code}　R2.0 核准图')
def sha(p):return sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def png(p):return struct.unpack_from('>II',Path(p).read_bytes(),16)
rows=[]
for i,(title,tag,code,box,visible,change,limits) in enumerate(cases):
    f=next(Path('同机位/精修前').glob(f'{i+1:02d}_*.png'));g=f.parent.parent/'精修后'/f.name
    a=read(f.with_suffix('.json'));b=read(g.with_suffix('.json'))
    assert a==b and png(f)==png(g)==tuple(a['resolution']) and sha(f)!=sha(g)
    az=a['az'];el=a['elev'];angle=f'方位 {az:g}°　俯角 {el:g}°'.replace('-','−')
    rows.append(dict(i=i+1,no=f'{i+1:02d}',title=title,tag=tag,code=code,box=box,visible=visible,change=change,limits=limits,angle=angle,before=str(f),after=str(g),refs=refs(i),name=f.stem,w=png(f)[0],h=png(f)[1],camera=sha(f.with_suffix('.json')),sha_before=sha(f),sha_after=sha(g)))
with open('04_复核/十二组对照.csv','w',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['序号','主题','机位','图纸','V02阅读窗 x y 宽 高','可见及依据','三维调整','推定及差异','配对参数SHA256','前图SHA256','后图SHA256'])
    for row in rows:w.writerow([row[k] for k in 'no title angle code box visible change limits camera sha_before sha_after'.split()])
def render(template):return Path('排版/'+template).read_text()
def gen(template,path,**params):
    s=render(template)
    for k,v in params.items():s=s.replace('@@'+k+'@@',v)
    Path(path).write_text(s)
gen('浏览.html','精修前后对照.html',data=json.dumps(rows,ensure_ascii=False))
pages=[];sheets=[]
for r in rows:
    num=r['no'];name=r['name'];width=min(550,round(605*r['w']/r['h']))
    pair=''.join(f'<figure><figcaption><b>{label}</b>　{version}</figcaption><img src="{r[key]}" alt="{label} · {r["title"]}"></figure>' for key,label,version in [('before','精修前','R2.1'),('after','精修后','R2.2')])
    plate=crop(raw,8000,4746,r['box'])
    renderW=round(500*r['h']/r['w'])
    sheets.append(f'<article data-file="{name}"><header><strong>{num}</strong><h1>{r["title"]}</h1><i>海晏堂　/　未羊坐像　 ·　{r["angle"]}</i></header><div class="pair" style="--height:{renderW}px"><figure><figcaption><b>清代铜版画</b>　第十图</figcaption><div class="plate">{plate}</div></figure>{pair}</div><footer><b>改动</b>{r["change"]}<small>原图为斜视　/　两版模型同机位</small></footer></article>')
    notes=''.join(f'<div><b>{label}</b><p>{r[key]}</p></div>' for key,label in [('visible','原图与依据'),('change','模型改动'),('limits','推定与局限')])
    pages.append(f'<section><header><strong>{num}</strong><h1>{r["title"]}</h1><i>未羊坐像　/　A 案 · 铜首石身　　　{r["angle"]}</i></header><main><div class="body" style="--im:{width}px"><aside>{r["refs"]}</aside>{pair}</div><div class="notes">{notes}</div></main><footer>圆明园　/　海晏堂西面 · 第十图　　　V02 为书格数字图，图纸为 R2.0 复原设计。<em>同机位　•　同光照　　{num} / 14</em></footer></section>')
gen('并排.html','十二组并排.html',pages=''.join(sheets))
old=read('04_复核/R2.1/六向投影.json');new=read('05_建模/复核/六向投影.json')
def pct(a,j):return f'{a["stats"][j]["iou"]:.2%}' if len(a["stats"])>j else '—'
stats=''.join(f'<tr><th>{a["name"]}</th><td>{pct(a,0)}</td><td>{pct(b,0)}</td><td>{pct(a,1)}</td><td>{pct(b,1)}</td></tr>' for a,b in zip(old,new))
gen('图册.html','精修图册.html',pages=''.join(pages),stats=stats)
summary=[]
for i,heading,note in [
    (1,'远耳','远耳由下垂改为横展。斜视中两耳尖的高差从 10.9 增至 28.7 像素，原图约 28 像素。'),
    (11,'口鼻','鼻梁逐步收短。在上行斜视机位下，眼鼻横距由 46.9 缩至 38.8 像素，原图约 35 像素。'),
    (5,'持物','保留原有握点。可见中线倾角从 28.0° 降至 21.9°，图纸估读约 22°。')]:
    r=rows[i]
    x,y,w,h=r['box']
    a=crop(raw,8000,4746,r['box'])
    b=crop('03_图纸/可编辑图稿/四分之三.svg',1000,1085,((x-2312)/.376,(y-2961.504)/.376,w/.376,h/.376))
    summary.append(f'<div class="grid line"><div class="cell">{a}</div><div class="cell">{b}</div><img class="scene" src="{r["before"]}"><img class="scene" src="{r["after"]}"></div><p><strong>{heading}</strong>{note}<i>{r["angle"]}</i></p>')
gen('总览.html','史料与精修总览.html',pages=''.join(summary))
