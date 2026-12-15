# 海晏堂未羊坐像与小座

2026-12-15　课程项目本地演示版　·　依据 R2.0

[打开单文件演示](未羊坐像_离线演示.html)　|　[打开分文件网页](../06_网页/index.html)　|　[查看操作说明](../06_网页/README.md)

## 先看什么

单文件 HTML 可以复制到另一台电脑独立运行。分文件入口要和旁边的 JavaScript、样式表及 assets 目录一起保留。项目使用原生 WebGL 2。浏览器无法创建图形上下文时会提示并显示渲染图，静态预览不能用于验证交互。

1. 拖动模型转到侧面，滚轮缩放，右键或 Shift 拖动平移。按模型或部件列表选中 R02 双角，查看出处和推定说明。
2. 保持相机不动，切换人身材质。A 铜首石身为选定主案，B 铜首铜身仅用于比较。移动分解滑块、开线框、调灯光，完成后把分解滑块推回零位。
3. 打开“曲面生成”，先看控制点，再看截面环与扫掠过程，最后回到有真实法线和封口的双角。可播放或逐步退回。点击“造像鉴赏”返回整像。

## 文件范围

| 文件 | 用途 |
|---|---|
| 05_建模/羊首完整单体.blend | 可编辑的 Blender 主文件，含 R01–R12 分组、相机及独立棚拍灯光组 |
| 05_建模/整体初模.blend | 首次整合快照，保留早期手部与低采样双角 |
| 05_建模/未羊坐像_A.glb、未羊坐像_B.glb | 两个独立的标准 glTF 二进制模型 |
| 05_建模/geometry、process | 几何脚本、两档实际生成数据与双角试载件 |
| 05_建模/模型与核准图对照.pdf | 7 页对照，清代图版局部、六向渲染、方案和偏差 |
| 06_网页 | 本地网页及可单独部署的演示资源 |
| 07_交付/源码.zip | 包含脚本、核准 SVG、GLB、网站、测试及说明，解压可直接打开 06_网页/index.html |
| 07_交付/未羊坐像_建模与史料全包.zip | 课程内部归档，另含两轮史料、图册、Blender 文件和渲染。原始历史图像不随演示站点发布 |

源码包不重复收录 Blender 存档、离线单文件和大幅渲染。可用下列命令重建当前模型及单文件。历史送审稿的状态按归档时点保留，建模决定见工作区 04_复核/第二次审核记录.md。

## 从代码重建

在项目根目录运行。下面以 macOS 的 Blender 位置为例，已有 Blender 调用命令的环境可以替换可执行文件路径。测试版本为 Blender 5.2.4 LTS Release Candidate，导出使用内置 glTF 插件。建模脚本使用 Blender 自带的 Python，封装与基础验证只用 Python 3 标准库。

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P 05_建模/geometry/probe.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P 05_建模/geometry/build.py -- export audit save ortho full
python3 06_网页/package.py
python3 05_建模/geometry/verify.py
```

命令会重新生成同名产物。需要保留原模型时在副本里运行。省略 ortho 和 full 可跳过渲染。另一次以 block 为唯一参数可生成当前脚本的粗模，历史快照保存在全包。修改双角控制点后先重新运行 probe.py，同步试载件。

可选的投影和浏览器复测依赖 Node.js、Playwright、Chrome 或 Chromium。安装好运行环境后从项目根执行下列命令。使用 Playwright 自带浏览器时可省略 CHROME_PATH。脚本关闭网络请求，并在本机测试 WebGL 2。

```sh
export CHROME_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
node 05_建模/geometry/project.cjs
node 07_交付/验证/check.cjs
```

## 图形学实现

- 第 11 章。horns.py 以四个控制点确定三次贝塞尔中心线。切线给出法平面，将前一环的横轴投到当前平面，再归一化并取叉积构成局部坐标。半径随参数收小，环上加浅浮雕。geometry.js 使用 de Casteljau 插值显示相同中心线，读取真实截面并连接成三角面。plinth.py 依高度改变圆角矩形轮廓，构成束腰与线脚。
- 第 9 章。geometry.js 递归遍历 glTF 节点并累乘父子矩阵。成品是静态网格，分解时从部件编号选取关联位移。颈、角和面部可分看，鼻孔与唇线保持附着。场景按需刷新。
- 第 8 章。engine.js 使用离屏深度纹理与光源空间投影绘制阴影，拾取时以各组编号写入离屏颜色缓冲区。viewer.js 按实际画布像素取样，再平滑移动相机。选择区域随遮挡更新。
- 造型采用手工定义截面、控制网格与程序放样，再用 Blender 的曲面细分、材质和灯光组装。没有使用第三方羊首模型、扫描点云或历史照片贴面。

## 制作中的修正

先前直接共用一组袖口位置会使掌指被膝和衣襟遮住。最终将袖口上抬约 7–9 格、向前约 12–16 格，并以连续曲面连接手掌与四指。颈纹降低浮起幅度，近景调整取景框，避免裁去角尖。模型保留分件嵌入，低手指尖与衣面有局部间隙。用于可视化，未作一体实体打印验收。

## 史料、工具与分工

造型主要依据[故宫藏《海晏堂西面》](https://www.dpm.org.cn/collection/paint/370850.html)同版高清图。材质和出水功能参看[故宫词条](https://www.dpm.org.cn/lemmas/244051.html)及[香港文化博物馆展讯](https://www.info.gov.hk/gia/general/brandhk/0109004.htm)。文献支持的群体特征与单体推定分开记录。R2.0 图纸的背面、进深、双角前后展开、膝下姿势及底面均包含设计假设。颜色、表面纹理及尺度没有实物测量依据。

项目选题、复原标准和两次人工审核由项目提出者确定。建模与可视化代码使用 Codex 辅助制作，Blender 负责几何生成与离线渲染，浏览器运行原生 JavaScript 和 GLSL。测试工具采用 Playwright。课程团队成员姓名及实际分工尚未提供，未代填。未发布到公网，也未向课程系统提交。
