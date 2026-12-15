"""Compile matched camera plates and evidence panels. No retouching of the renders."""
from pathlib import Path
from hashlib import sha256
import json, csv, struct, os
root=Path(__file__).resolve().parent
os.chdir(root)
raw='01_史料/铜版图/V02_海晏堂西面（第10图）.jpg'
gallery=Path('对照图');gallery.mkdir(exist_ok=True)
cases=[
('坐像与独立小座','整像斜视','M01', (2328,2967,343,379),'第十图可辨双角、宽袖、斜向长物与座面。小座下方还有一层共用长台。','双角起势、眼睑和袖褶一并调整。高低手、膝部高差与三层小座沿用核准图。','斜视依座角估计。远耳和长物的投影仍有差异，未改动小座与持物的位置。'),
('羊首的斜向轮廓','斜看羊首','M01', (2436,2975,119,112),'一角较直，一角斜展。近耳下垂，眼缘向前下方收尖，口鼻前伸。','收弱等距环纹，改变两角的中段曲率。上眼缘并入眉弓，鼻翼过渡改为连续曲面。','眼神由眼裂与眼睑塑造。原图不支持精确眼轴或角纹数，远耳仍按正面图补全。'),
('双角与额顶','正面双角','D01', (2435,2974,108,88),'两角尖的相对高差与张开方向清楚。正面宽度及根部截面无法直接量取。','保留两角尖的设计坐标。调整角根入额的位置，用变截面曲线使角身逐渐收尖。','前后错开量取自设计。角根厚薄、额面宽度及两耳背面属于三维推定。'),
('侧面额鼻与下颌','侧看口鼻','D02', (2461,3016,93,78),'额面向前下方延伸，鼻端略钝，下唇与下颌轮廓有转折。','重排鼻梁至鼻端的横截面。鼻翼内凹，唇线由两侧连过正中，下颌收圆。','文献支持口中出水，未给出孔径。保留可见唇线，没有添加齿列或内部水道。'),
('眼睑、鼻翼与唇线','眉眼特写','D02', (2493,3032,57,49),'可见细长眼形、鼻端暗痕与线状嘴缘。此处放大后仍可看到原版的网点。','压低原来突出的眼眶，降低瞳部镜面反光。去掉颊部刻线和鼻孔凸圈，合拢唇线中缝。','瞳部明暗、两侧鼻孔及凹陷深度按图纸处理。未将版画浅斑解释为瞳孔或眼珠高光。'),
('握持与落掌','手与袖口','D04', (2420,3092,138,121),'高掌靠近斜向长物，低掌落在衣前。袖口遮掩腕部，指端线条有重叠。','食指绕向长物上侧，余指屈收。低掌从掌背分出长短不同的四指，指尖贴合袍面。','握法、指节角度与接触深度为补形。仍称斜向长物，不定器名、材质或装饰。'),
('交领与膝前衣纹','袍服斜视','D04', (2411,3054,196,199),'领部线条交叠，低膝前方有拱起的衣缘。高侧可见沿隆起处下垂的线条。','交领压出叠边。袖褶从肩部转向弯肘，低膝弧下分出收褶，高膝外侧改为较长的垂褶。','版画只能约束衣缘走向。褶数、褶深、背部与袍下腿姿均留作设计推定。'),
('整像的正面关系','正面全身','M02', (2328,2967,343,379),'铜版画提供斜视轮廓，正面按核准设计展开。两掌有高低差，膝前衣隆不等高。','检查角尖外展、两手间距、衣摆承托与小座宽度。材质沿用铜首石身主案。','正面图为复原图纸。总高 1,000 格是相对比例，不能据此换算实物尺寸。'),
('指尖与衣面的接触','俯看双手','D04', (2461,3123,98,83),'原图只有高低手与衣袖遮挡关系，俯看可检查直接视角中看不到的指间空间。','拇指与四指从不同方向靠向长物。低掌四个指尖分别随袍面弯曲，腕部收进袖口。','手与衣、手与持物之间保留接触嵌合。俯视仅供检查模型，不能作为历史视角。')]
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
    else:
        src=f'03_图纸/局部图稿/{code}.svg';design=crop(src,870,402,((435 if i in [3,4,8] else 0),0,435,402))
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
with open('04_复核/九组对照.csv','w',encoding='utf-8-sig') as f:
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
    pair=''.join(f'<figure><figcaption><b>{label}</b>　{version}</figcaption><img src="{r[key]}" alt="{label} · {r["title"]}"></figure>' for key,label,version in [('before','精修前','R2.0'),('after','精修后','R2.1')])
    sheets.append(f'<article data-file="{name}"><header><strong>{num}</strong><h1>{r["title"]}</h1><i>海晏堂　/　未羊坐像　 ·　{r["angle"]}</i></header><div class="pair">{pair}</div><footer><b>改动</b>{r["change"]}<small>对照　{r["code"]}　/　同机位 · 同光照</small></footer></article>')
    notes=''.join(f'<div><b>{label}</b><p>{r[key]}</p></div>' for key,label in [('visible','原图与依据'),('change','模型改动'),('limits','推定与局限')])
    pages.append(f'<section><header><strong>{num}</strong><h1>{r["title"]}</h1><i>未羊坐像　/　A 案 · 铜首石身　　　{r["angle"]}</i></header><main><div class="body" style="--im:{width}px"><aside>{r["refs"]}</aside>{pair}</div><div class="notes">{notes}</div></main><footer>圆明园　/　海晏堂西面 · 第十图　　　V02 为书格数字图，图纸为 R2.0 复原设计。<em>同机位　•　同光照　　{num} / 10</em></footer></section>')
gen('并排.html','九组并排.html',pages=''.join(sheets))
old=read('04_复核/精修前六向投影.json');new=read('05_建模/复核/六向投影.json')
def pct(a,j):return f'{a["stats"][j]["iou"]:.2%}' if len(a["stats"])>j else '—'
stats=''.join(f'<tr><th>{a["name"]}</th><td>{pct(a,0)}</td><td>{pct(b,0)}</td><td>{pct(a,1)}</td><td>{pct(b,1)}</td></tr>' for a,b in zip(old,new))
gen('图册.html','精修图册.html',pages=''.join(pages),stats=stats)
summary=[]
for i,heading,note in [
    (1,'羊首斜视','双角减弱环纹，眉弓与眼睑连为一体，鼻孔外圈收进鼻翼。'),
    (5,'手部近景','高掌握住长物，低掌四指分开落在衣前，袖口保留腕部遮挡。'),
    (6,'袍服斜视','交领与袖缘分层，低膝形成弧形收褶，高膝外侧顺势下垂。')]:
    r=rows[i]
    x,y,w,h=r['box']
    a=crop(raw,8000,4746,r['box'])
    b=crop('03_图纸/可编辑图稿/四分之三.svg',1000,1085,((x-2312)/.376,(y-2961.504)/.376,w/.376,h/.376))
    summary.append(f'<div class="grid line"><div class="cell">{a}</div><div class="cell">{b}</div><img class="scene" src="{r["before"]}"><img class="scene" src="{r["after"]}"></div><p><strong>{heading}</strong>{note}<i>{r["angle"]}</i></p>')
gen('总览.html','史料与精修总览.html',pages=''.join(summary))
