from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont
import math, json

ROOT=Path(r'E:/UnityHub/Wind/Archive/BambooLearning20261125')
ROOT.mkdir(parents=True,exist_ok=True)
FONT=r'C:/Windows/Fonts/msyh.ttc'
BOLD=r'C:/Windows/Fonts/msyhbd.ttc'
def font(n,b=False): return ImageFont.truetype(BOLD if b else FONT,n)
def arrow(d,a,b,color='#4b6570',w=5):
    d.line([a,b],fill=color,width=w)
    t=math.atan2(b[1]-a[1],b[0]-a[0]); l=17
    d.polygon([b,(b[0]-l*math.cos(t-.45),b[1]-l*math.sin(t-.45)),(b[0]-l*math.cos(t+.45),b[1]-l*math.sin(t+.45))],fill=color)
def light_diagram():
    im=Image.new('RGB',(1600,670),'white'); d=ImageDraw.Draw(im)
    d.rounded_rectangle((140,250,1460,465),35,fill='#e3efdf',outline='#69845c',width=3)
    d.text((1230,335),'叶片内部',font=font(31),fill='#33492c')
    arrow(d,(270,60),(520,250),'#b98116',7); d.text((100,45),'入射光',font=font(33,True),fill='black')
    arrow(d,(520,250),(740,65),'#b98116',6); d.text((755,68),'表面反射',font=font(31,True),fill='black')
    d.line([(520,250),(575,340),(650,305),(730,370),(820,320),(890,250)],fill='#558449',width=6)
    arrow(d,(890,250),(1015,90),'#558449',6); d.text((1060,105),'散射后从附近出来',font=font(29),fill='black')
    d.line([(650,305),(710,420),(800,380),(930,465)],fill='#396d97',width=6)
    arrow(d,(930,465),(1090,610),'#396d97',6); d.text((1120,565),'透过另一面',font=font(31,True),fill='black')
    d.line([(575,340),(420,405)],fill='#8a7068',width=4); d.text((195,490),'一部分能量被吸收',font=font(28),fill='#604c45')
    d.text((55,615),'示意图：真实材料内部会发生许多次散射，不是沿折线只走几步。',font=font(25),fill='#555555')
    im.save(ROOT/'light.png')
def flow_diagram():
    im=Image.new('RGB',(1600,650),'white'); d=ImageDraw.Draw(im)
    boxes=[(35,30,480,170,'表面贴图','颜色  法线  Mask Map'),(35,240,480,380,'Thickness 图','每个位置的厚薄'),(35,450,480,600,'Diffusion Profile','材料内部传播规则'),(650,70,1100,220,'HDRP 表面光照','计算漫反射与高光'),(650,350,1100,530,'SSS 与 Transmission','扩散附近的光  计算透过的光'),(1260,230,1570,400,'合成画面','表面细节与透光')]
    for x1,y1,x2,y2,t,s in boxes:
        d.rounded_rectangle((x1,y1,x2,y2),18,fill='#f0f4f5',outline='#7d969f',width=3)
        d.text(((x1+x2)/2,(y1+y2)/2-30),t,font=font(31,True),fill='black',anchor='mm')
        d.text(((x1+x2)/2,(y1+y2)/2+24),s,font=font(24),fill='#324952',anchor='mm')
    arrow(d,(480,100),(650,140)); arrow(d,(480,310),(650,405)); arrow(d,(480,525),(650,475)); arrow(d,(875,220),(875,350)); arrow(d,(1100,145),(1260,270)); arrow(d,(1100,440),(1260,360))
    im.save(ROOT/'flow.png')
def curve_diagram():
    im=Image.new('RGB',(1600,650),'white');d=ImageDraw.Draw(im)
    x0,y0,x1,y1=160,70,1500,530
    d.line((x0,y0,x0,y1,x1,y1),fill='#555555',width=3)
    for i in range(6):
        y=y1-(y1-y0)*i/5;d.line((x0,y,x1,y),fill='#dddddd',width=1);d.text((x0-20,y),f'{i/5:.1f}',anchor='rm',font=font(24),fill='black')
        x=x0+(x1-x0)*i/5;d.text((x,y1+15),str(i),anchor='mt',font=font(24),fill='black')
    for D,col in [(1,'#397495'),(3,'#708a42')]:
        pts=[]
        for j in range(501):
            t=j/100;T=.25*(math.exp(-t/D)+3*math.exp(-t/(3*D)));pts.append((x0+(x1-x0)*t/5,y1-(y1-y0)*T))
        d.line(pts,fill=col,width=6)
    d.text((190,86),'D = 1 mm',font=font(27,True),fill='#397495');d.text((190,132),'D = 3 mm',font=font(27,True),fill='#708a42')
    d.text((830,615),'厚度 t（mm）',anchor='mm',font=font(28),fill='black')
    d.text((15,20),'透过比例',font=font(26),fill='black')
    d.text((650,35),'同样厚度下，传播距离更长的通道通常保留更多光',font=font(26),fill='black')
    im.save(ROOT/'transmission.png')
light_diagram();flow_diagram();curve_diagram()

doc=Document(); sec=doc.sections[0]
sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=Inches(.7);sec.left_margin=sec.right_margin=Inches(.8)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Caption']:
    s=doc.styles[name];s.font.name='Microsoft YaHei';s._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Microsoft YaHei');s.font.color.rgb=RGBColor(0,0,0)
doc.styles['Normal'].font.size=Pt(11)
doc.styles['Normal'].paragraph_format.line_spacing=1.18
doc.styles['Normal'].paragraph_format.space_after=Pt(7)
for name,size in [('Title',25),('Heading 1',17),('Heading 2',13),('Heading 3',11)]:
    s=doc.styles[name];s.font.size=Pt(size);s.font.bold=True;s.paragraph_format.space_before=Pt(15);s.paragraph_format.space_after=Pt(7)
doc.styles['Caption'].font.size=Pt(9);doc.styles['Caption'].paragraph_format.space_after=Pt(10)
doc.core_properties.title='ASE HDRP 竹叶材质学习讲义'
doc.core_properties.subject='从光照直觉到 SSS Transmission 与 Diffusion Profile'
doc.core_properties.author=''
# Page number for navigation
p=sec.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run();fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');r._r.addnext(fld)

def p(t,style=None): return doc.add_paragraph(t,style)
def h(t,level=1): doc.add_heading(t,level)
def bullet(t): p(t,'List Bullet')
def code(t):
    a=p(t);a.paragraph_format.left_indent=Inches(.12);a.paragraph_format.keep_together=True
    for r in a.runs:r.font.name='Consolas';r.font.size=Pt(10)
    return a
def fig(name,cap):
    a=p('');a.paragraph_format.keep_with_next=True;a.add_run().add_picture(str(ROOT/name),width=Inches(6.7));p(cap,'Caption')
def table(headers,rows,widths):
    t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    for col,w in zip(t.columns,widths):col.width=Inches(w)
    borders=OxmlElement('w:tblBorders')
    for edge in ['top','left','bottom','right','insideH','insideV']:
        e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
    t._tbl.tblPr.append(borders)
    for i,head in enumerate(headers):t.rows[0].cells[i].text=head
    rep=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(rep)
    for row in rows:
        for cell,txt in zip(t.add_row().cells,row):cell.text=str(txt)
    for ri,row in enumerate(t.rows):
        cant=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(cant)
        for ci,cell in enumerate(row.cells):
            cell.width=Inches(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pr=cell._tc.get_or_add_tcPr();m=OxmlElement('w:tcMar')
            for side in ['top','left','bottom','right']:
                e=OxmlElement('w:'+side);e.set(qn('w:w'),'90');e.set(qn('w:type'),'dxa');m.append(e)
            pr.append(m);sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'DCE8EC' if ri==0 else ('F5F7F8' if ri%2==0 else 'FFFFFF'));pr.append(sh)
            for para in cell.paragraphs:
                para.paragraph_format.space_after=Pt(2);para.paragraph_format.line_spacing=1.1
                for run in para.runs:run.font.size=Pt(10);run.bold=ri==0
    p('')

def mr(text):
    r=OxmlElement('m:r');t=OxmlElement('m:t');t.text=text;r.append(t);return r
def frac(top,bottom):
    f=OxmlElement('m:f');n=OxmlElement('m:num');de=OxmlElement('m:den');n.append(mr(top));de.append(mr(bottom));f.extend([n,de]);return f
def sup(base,power):
    s=OxmlElement('m:sSup');e=OxmlElement('m:e');sp=OxmlElement('m:sup');e.append(mr(base));sp.append(mr(power));s.extend([e,sp]);return s
def sub(base,index):
    s=OxmlElement('m:sSub');e=OxmlElement('m:e');sp=OxmlElement('m:sub');e.append(mr(base));sp.append(mr(index));s.extend([e,sp]);return s
def eq(nodes):
    para=p('');om=OxmlElement('m:oMath');
    for n in nodes:om.append(n if not isinstance(n,str) else mr(n))
    para._p.append(om);para.paragraph_format.space_after=Pt(10)

p('ASE HDRP 竹叶材质学习讲义','Title')
p('从光照直觉到 SSS 与透光计算','Subtitle')
p('学习对象  王一丞    项目  Bamboo_D    日期  2026年11月25日')
p('这份讲义帮助你理解 ASE 的 HDRP Lit 模板，并把原场景竹子的外观接到自己的风动 Shader 上。先记住一句话：贴图告诉 Shader 表面是什么样，Diffusion Profile 告诉 HDRP 光进入材料后怎样传播，风动负责改变模型的形状和朝向。')
p('实现基准：项目中的 Unity 6000.6.7f1、HDRP 17.6.0、ASE 1.9.9.14。正文先讲直觉，后讲接线，第七章再看算法。第一次阅读不需要背公式。')
h('阅读顺序',2)
for s in ['1 光照到叶片以后去了哪里','2 表面参数以及 Normal 和 Bent Normal','3 Material Type 各模式的用途','4 SSS 与 Transmission 的分工','5 Thickness Map 怎样描述厚薄','6 Diffusion Profile 与 BambooLeaves 实例','7 HDRP 怎样计算散射和透光','8 在 ASE 中搭建与验证','9 参数速查与资料位置']:p(s)
h('1 光照到叶片以后去了哪里')
p('想象拿手电筒照一片叶子。一小部分光在表面反弹，形成亮点；另一部分进入叶片，在内部绕来绕去。有些被吸收，有些从附近的位置出来，还有些从另一面出来。你看到的颜色，就是这些结果一起到达眼睛。')
fig('light.png','图 1  用一片叶子区分表面反射 内部散射和透射')
p('表面反射负责高光和环境反射。内部散射让受光区域显得柔和；如果不同颜色的光能传播不同距离，柔和的边缘还会带颜色。透射让背光的薄叶片变亮。叶片不是因为变成透明玻璃才透光。')
p('真实材料中的散射和透射属于同一段光传播过程。实时引擎为了速度，把它们拆成可以单独开关和调节的计算。HDRP 用 SSS 处理屏幕上的扩散效果，用 Transmission 处理光穿过材料后的贡献。[L3–L5]')
h('先区分三种透明相关功能',2)
table(['功能','你会看到什么','竹叶中的用途'],[
('Alpha Clipping','像剪纸一样，某些像素直接不画','把方形面片裁出叶子的轮廓'),
('Transparent 混合','表面颜色与后面的画面混合','普通叶片轮廓不必使用这一模式'),
('Transmission','背面的灯光穿过材料，使表面变亮','表现薄叶片的背光效果')],[1.5,2.7,2.5])
p('因此叶片可以同时采用 Opaque、Alpha Clipping 和 Transmission。Opaque 描述绘制流程，Transmission 描述光照行为，它们并不矛盾。')

h('2 表面参数以及 Normal 和 Bent Normal')
h('颜色和微小表面结构',2)
p('Base Color 像颜料，描述材料本身的颜色。Smoothness 描述表面的微小结构有多整齐：高值让反射更集中，低值让高光更宽、更散。Metallic 决定采用金属还是非金属的反射关系；竹叶是非金属，不应为了变亮就提高金属度。')
p('AO 是环境遮蔽量，可以理解成“这个角落周围被挡住了多少”。它不是直接光阴影贴图，也不是把所有光照统一涂黑的开关。Coat Mask 则控制额外的清漆反射层；原竹子没有使用这一层。')
h('Normal 是表面朝向',2)
p('把一张平纸想象成很多非常小的镜片。Normal Map 告诉 Shader 每片小镜片偏向哪里，因此光照会出现凹凸；它本身不增加顶点，也不会改变轮廓。Height 位移才会实际移动几何。')
p('切线空间是贴在表面上的小坐标系：T 沿 UV 的一个方向，B 沿另一个方向，N 指向表面外侧。切线空间法线 (0, 0, 1) 表示“不额外偏转”。图里的颜色是编码，需要解包成方向。')
code('UV0 → Normal Map 采样并解包一次 → 主节点 Normal')
p('当前 ASE HDRP Lit 模板的 Normal Space 默认是 Tangent；项目的 Bamboo_A_Normal 也按切线空间使用。Texture Sample 已启用 Unpack Normal 时，不要再接第二次解包。Vertex Normal 是另一回事：它是物体空间的顶点法线输入，用于形变后的几何朝向。[L1–L2]')
h('Bent Normal 是更容易接收到环境光的方向',2)
p('假设你站在有屋檐的角落。AO 回答“头顶能看到的天空有多少”；Bent Normal 回答“没被挡住的天空主要在哪个方向”。它是对可见方向的汇总，不是叶片弯曲后的法线，也不负责风动。')
p('Bent Normal 可让间接漫反射和环境反射遮蔽更符合周围遮挡。效果依赖当前环境光、AO 和 Specular Occlusion 设置，不保证一接上就发生明显变化。直接灯光的表面凹凸仍主要由普通 Normal 控制。')
code('UV0 → Bamboo_A_BNM 采样并解包一次 → Bent Normal')
p('项目的 BNM 已导入为 Normal Map，sRGB 关闭。ASE 的 Bent Normal 路径会把切线空间方向转换到世界空间；为了保持清楚，这个项目的 Normal Space 继续选 Tangent。普通 Normal 和 Bent Normal 各接自己的端口，不要相加或互相替代。[L1–L2]')
table(['输入','回答的问题','是否改变模型轮廓'],[
('Normal','这个像素的表面朝哪里','否'),('Bent Normal','未被遮挡的环境主要在哪边','否'),('AO','环境遮挡有多强','否'),('Height 位移','表面顶点要移多少','是，取决于几何细分')],[1.4,3.9,1.4])

h('3 Material Type 各模式的用途')
p('Lit 是一套光照框架，Material Type 决定其中启用哪种材料模型。它不是质量等级，SSS 也不是比 Standard 更高级的万能选项。当前 ASE 模板提供以下六种模式。[L1]')
table(['模式','多解决了什么','直观例子'],[
('Standard','基本金属度工作流','竹竿 木头 塑料 金属'),
('Subsurface Scattering','表面附近的散射扩散，可再启用 Transmission','皮肤 蜡 叶片'),
('Translucent','透射，但不增加 SSS 的屏幕空间扩散','薄纸 薄叶片'),
('Anisotropy','高光随表面切线方向拉长','拉丝金属 有方向纹理的表面'),
('Iridescence','薄膜干涉造成随角度变化的颜色','肥皂膜 昆虫翅膀'),
('Specular Color','直接指定反射颜色的工作流','需要控制反射颜色的材质')],[1.9,3.2,1.6])
p('Anisotropy 用 Tangent 和 Anisotropy 输入控制高光方向及拉伸。Iridescence 的 Thickness 是薄膜厚度，不等于叶片 Transmission 的厚度。Specular Color 的颜色是反射颜色，也不是 Base Color 的替代品。')
p('对当前任务，竹竿沿用 Standard 的基础光照；叶片以原材质的 SSS 加 Transmission 为还原目标。若以后只想保留背光透射，可比较 Translucent 的视觉效果和成本，但这属于取舍，不应把它称为完全还原原材质。')
p('另外还有 Surface Type 的 Opaque／Transparent、双面、Alpha Clipping，以及顶点细分等选项。这些是独立维度，选了 SSS 不会自动把叶片轮廓裁好。')

h('4 SSS 与 Transmission 的分工')
h('SSS 让光从附近出来',2)
p('SSS 是 Subsurface Scattering 的缩写，中文叫次表面散射。像把手电筒紧贴手指：亮的地方不只是一点，旁边也会泛出柔和的光。关键是光进入的位置和出来的位置不完全相同。')
p('HDRP 的常规实时 SSS 先保留一份待散射的漫反射光照，再按材料的扩散规则，在屏幕空间采样附近的光并重新组合。它不会把高光、UI 和整张最终画面一起模糊。镜头距离、像素覆盖与采样预算都会影响可见细节。[L3–L5]')
h('Transmission 让背光穿过来',2)
p('叶片背后的灯原本不直接照亮正面。开启 Transmission 后，HDRP 会根据材料厚度、扩散配置、灯光和阴影，估算能穿到观察侧的光。它通常不会让你清楚看见叶片后面的物体，也不等于玻璃折射。')
p('SSS 模式可以关闭 Transmission，只保留扩散。Translucent 模式保留透射而没有 SSS 的屏幕空间扩散。原 Bamboo_Leaf_A 同时启用了两者。[L1–L2]')
h('三项控制不要混用',2)
table(['控制项','0 的含义','增加数值的主要作用'],[
('Subsurface Mask','该处不进行 SSS 扩散','在当前 HDRP 实现中增大有效扩散尺度'),
('Transmission Mask','该处不贡献透射','增强允许通过的透射贡献'),
('Thickness','不是关闭透射开关','通常更厚，透过的光更少')],[1.9,2.2,2.6])
p('Subsurface Mask 不是“透光透明度”。当前源码把它用于缩放扩散范围，而透射厚度单独计算。因此只降低 SSS Mask，不代表叶片一定少透光。[L4–L5]')

h('5 Thickness Map 怎样描述厚薄')
p('Thickness Map 像一张厚薄地图：叶脉可以厚一点，叶肉可以薄一点。它不把模型挤出厚度，也不改变网格。对薄面片，即使几何厚度为零，仍能用它指定光照计算使用的有效厚度。')
code('UV0 → Bamboo_A_Thickness → R 通道 → Thickness')
p('进入 Thickness 端口的是归一化数值，通常为 0 到 1。Diffusion Profile 的 Min-Max Thickness 把它换算成毫米。公式是线性插值：')
eq(['t = ', sub('t','min'), ' + h × (', sub('t','max'), ' − ', sub('t','min'), ')'])
p('h 是 Shader 实际采到的 R 值，t 是用于透射的厚度。BambooLeaves 的范围为 0 到约 20.506 mm，因此 h 为 0、0.5、1 时，对应约 0、10.253、20.506 mm。这是原资源的美术参数，不是对真实竹叶厚度的测量。[L2–L4]')
p('通常厚度增大，透射减少。但 h 为 0 只代表映射到最小厚度；最小厚度不为零时，黑色也不是零厚度。最终亮度还取决于灯光、表面颜色、Transmission Mask 与 Profile。')
h('这张图的 sRGB 设置需要单独注意',2)
p('厚度属于数据，常规制作时应在线性空间采样。但原 Bamboo_A_Thickness 的导入设置确实打开了 sRGB。为了先对齐原材质，先保持相同设置，再做统一调整。不要只改一边后判断 Shader 是否一致。')
p('上面的 h 指采样后的数值，不是图片编辑器里看到的灰度。sRGB 开启时，图片中约 0.5 的灰度可能转成约 0.214 的线性值；代入当前范围约为 4.39 mm。它不是前面 h=0.5 的 10.253 mm。')

h('6 Diffusion Profile 与 BambooLeaves 实例')
p('把 Thickness 看成“这块海绵有多厚”，Diffusion Profile 就是“这是什么海绵”：光能在里面走多远，哪些颜色走得更远，透出去时带什么色。这是一个 Unity 配置资源，可以被多个材质共用，不是一张图片。')
h('在哪里找以及如何连接',2)
p('在 Unity 的 Project 搜索框输入 BambooLeaves。完整资源位置为：')
code('Assets/SampleSceneAssets/Settings/DiffusionProfiles/\nBambooLeaves.asset')
p('在 ASE 创建 Diffusion Profile 节点，选择这份资源，将输出接到主节点同名端口。节点输出的是用于查找配置的标识，不是颜色或厚度，也不要手填资源里的 hash 数值。')
p('材质引用 Profile 还不够：相机正在使用的 HDRP 配置也要允许 SSS／Transmission，并让该 Profile 进入有效列表。检查 HDRP 设置以及生效 Volume 中的 Diffusion Profile List；模板预览与实际场景的环境不一定相同。[U1]')
h('这些参数分别在控制什么',2)
table(['参数','直观含义','调整时会发生什么'],[
('Scattering Distance','红 绿 蓝三种光各能扩散多远','距离更大，扩散更宽，通常也更容易穿过同样厚度'),
('Transmission Tint','透射光的额外染色','改变透射颜色与强度，不是 Base Color'),
('Min-Max Thickness','把贴图 0～1 映射到多少毫米','范围增大，通常会削弱透光'),
('World Scale','一个世界单位对应多少米','改变扩散与模型大小的比例'),
('Index of Refraction','界面的折射率，用来决定基础反射','影响 Fresnel 反射，不会自动开启玻璃折射'),
('Texturing Mode','颜色贴图在扩散之前还是之后参与','影响纹理细节是否一起变柔和'),
('Transmission Mode','厚物体还是薄面片的透射处理','决定怎样使用贴图厚度和阴影信息')],[1.9,2.25,2.55])
p('Scattering Distance 中的 RGB 是不同颜色光的传播距离，不是拿这个颜色直接涂叶子。绿色分量大，表示绿光倾向传播得更远。UI 可能把它表现为带强度的颜色；内部会将颜色分量乘以一个倍率，再转换为扩散核参数。')
h('你的 BambooLeaves 具体是什么设置',2)
table(['项目','已保存的值','怎么理解'],[
('散射颜色及倍率','RGB 约 (0.749, 0.677, 0.0754)\n倍率约 1.335','相乘后有效 D 约 (1.000, 0.904, 0.101) mm'),
('Transmission Tint','(1, 1, 1)','不额外染色；透射本身仍可能有颜色'),
('厚度范围','0～20.506 mm','用于把 Thickness 端口换成有效厚度'),
('World Scale','1','一个 Unity 世界单位按一米解释'),
('IOR','1.4','正入射界面反射率约 2.78%'),
('Texturing Mode','Pre and Post-Scatter','颜色分担在扩散前后，纹理较柔和'),
('Transmission Mode','Thin Object','适合双面叶片或纸张')],[1.65,2.3,2.75])
p('这些来自原资源，不是建议给所有植物照抄的通用数值。红绿传播距离比蓝大，不意味着最终必然红：最终颜色还会结合叶片 Base Color、照明、厚度和观察方向。[L2–L4]')
h('两个模式再说清楚',2)
p('Pre and Post-Scatter：颜色在散射前后分别参与，颜色纹理会有一定柔化。Post-Scatter：先扩散光，再应用颜色，通常更能保留颜色纹理的清晰度。')
p('Thin Object：把模型当薄面片，使用贴图给出的厚度，并对前后面的照明和阴影作薄物体近似。Thick Object：对于有阴影的直接光，还可能从阴影贴图估计穿过的厚度；间接光和没有阴影的灯仍使用烘焙厚度。这不是切到 Thick 就会把网格变厚。[L3–L4]')

h('7 HDRP 怎样计算散射和透光')
p('这一章是进阶内容。先看数据流，再看三个小计算。下面解释的是当前项目常规实时 HDRP 路径，不是逐条追踪真实光子的离线路径追踪。')
fig('flow.png','图 2  贴图与扩散配置分别提供数据 由 HDRP 完成光照计算')
h('7 1 从散射距离得到核参数',2)
p('对红、绿、蓝分别计算。用 D 表示有效散射距离，S 表示形状参数：')
eq(['S = ',frac('1','D')])
p('D 大，S 小，光随距离衰减得慢；D 小，S 大，扩散集中在附近。源码会给倒数作上限处理，避免零距离产生无限大。[L4]')
h('7 2 SSS 在屏幕上怎样扩散',2)
p('先把光照分开：保留要参与散射的漫反射照明，表面高光走自己的路径。每个需要 SSS 的像素读取自己的 Profile、Subsurface Mask 和深度，计算扩散半径对应多少屏幕像素。靠近镜头时同样的毫米范围可能覆盖更多像素。')
p('接着在附近选择多个采样点。距离越近、越符合扩散核的样本，贡献通常越大；深度差也参与权重，避免把远处背景不加区别地糊进来。当前实现还处理 Profile 边界，并按采样预算决定实际样本数。最后归一化累加结果，与颜色及其他光照合成。[L5]')
code('示意算法（帮助理解，不是逐行照抄源码）\n对每个需要 SSS 的像素：\n    读取 Profile、SSS Mask、深度和待扩散光照\n    将毫米半径换算为屏幕像素半径\n    按扩散分布选择附近样本\n    依据距离、深度和材料边界计算权重\n    累加 样本光照 × 权重，再归一化\n    应用颜色，合成表面高光与其他贡献')
p('它与普通高斯模糊的关键区别：扩散核来自材料，RGB 可以有不同范围；采样范围使用物理尺度；深度和材质边界参与处理。因为依赖屏幕数据，薄面片、遮挡、离屏信息和有限采样都会影响结果，不能当作真实体积内部求解。')
p('当前 EvalBurleyDiffusionProfile 函数使用如下形式，对 RGB 分别求值：')
eq(['K(r) = ',frac('S','8π'),' [',sup('e','−Sr'),' + ',sup('e','−Sr/3'),']'])
p('r 是以毫米衡量的距离。这里 K 是源码在极坐标采样和重要性采样配套流程中使用的形式；完整滤波还乘以采样概率的倒数并归一化。不要把它当作可直接对整张画面卷积的普通二维核，也不要遗漏采样测度后与其他文献中的含 1/r 形式直接比较。[L3、L5]')
h('7 3 Transmission 怎样随厚度衰减',2)
p('Thickness 先经 Profile 映射为 t。当前 HDRP 的 ComputeTransmittanceDisney 使用两个指数项。把内部预乘还原后，每个颜色通道可写成：')
eq(['T(t) = ',frac('C','4'),' [',sup('e','−St'),' + 3',sup('e','−St/3'),'] M'])
p('C 是 Transmission Tint，M 是 Transmission Mask，S=1/D。T 表示透过比例这一中间量，不是最终像素颜色。最终还要与灯光、方向、阴影及材料的其他数据一起计算。源码为提高效率使用 exp2，但数学意义是同样的指数衰减。[L3–L4]')
p('例子：取某个通道 D=1 mm，C=1，M=1。厚度 t 为 0、1、3 mm 时，T 约为 1、0.629、0.288。越厚越暗；同样厚度下，D 越大通常越透光。')
fig('transmission.png','图 3  根据上述透射公式计算 C 和 M 均为 1 这是参数示例 不是竹叶实测')
p('课堂里常见的 Beer-Lambert 单指数衰减可以帮助建立“厚度增加，光减少”的直觉，但不能把它直接说成这里完整的实现。当前 HDRP 用的是上面这组 Disney／Burley 相关的双指数近似。')
h('7 4 两个容易误会的计算关系',2)
p('第一，SSS Mask 与 Thickness 在当前实现中为方便美术控制而解耦。前者调扩散尺度，后者调透射厚度；不能靠降低 SSS Mask 来代替增加 Thickness。')
p('第二，IOR=1.4 并不是“透光率 1.4”。正入射的介质界面反射近似为：')
eq(['F₀ = ',sup('( (n − 1) / (n + 1) )','2'),' ≈ 0.0278  （n = 1.4）'])
p('它表示约 2.78% 的基础界面反射比例。斜视时反射还会增强。叶片内部吸收和透射要另外计算，不能用 1−F₀ 当作最终透射亮度。')

h('8 在 ASE 中搭建与验证')
h('先还原静态叶片 再合并风动',2)
p('为便于比较，先把风动强度暂时设为零，在相同灯光、曝光和相机位置下比较原材质与自制材质。改变一个功能后就观察一次，避免同时改模板、法线和透光而无法判断原因。')
code('HDRP Lit\nMaterial Type = Subsurface Scattering\nTransmission = On\nSurface Type = Opaque\nAlpha Clipping = On，阈值先用原值 0.3\nDouble Sided = On，原叶片使用 Mirror 法线处理\nNormal Space = Tangent')
table(['数据','ASE 输出端口','说明'],[
('Albedo RGB','Base Color','原贴图颜色'),('Albedo A','Alpha','用于叶片轮廓裁剪'),
('Normal 解码 XYZ','Normal','切线空间，解码一次'),('BNM 解码 XYZ','Bent Normal','环境遮挡方向'),
('Mask Map G','Ambient Occlusion','不要把 AO 当直射阴影'),('Mask Map A','Smoothness','不是 B 通道'),
('Thickness R','Thickness','不进行法线解码'),('Diffusion Profile 节点','Diffusion Profile','选择 BambooLeaves'),
('常数 1','Subsurface Mask 和 Transmission Mask','先与原设置对齐'),('常数 0','Coat Mask','原竹子无清漆层')],[2.1,2.1,2.5])
p('原竹竿使用 Standard 工作流时，Mask Map 的 R 还接 Metallic；B 是 Detail Mask，不是 Smoothness。原竹竿另有高度位移与细分，这些属于几何细节，不是叶片 Thickness 的替代。')
h('三个短实验比盲目调参更有效',2)
p('实验一：只开普通表面光照与正常法线，确认叶片颜色和轮廓正确。再加 BNM，比较间接光或环境反射，不期待它让叶片自动透光。')
p('实验二：用相同 Profile 比较 SSS 模式和 Translucent 模式。在背光处观察透射，在近处的受光过渡观察 SSS 的柔化。两者不要同时改厚度值。')
p('实验三：固定 Profile 与灯光，把 Thickness 暂时换成 0、0.25、0.5、1 的常数，观察透射如何衰减。确认管线有效后再换回贴图。常数 0 也会映射到 Profile 的最小厚度。')
h('接回风动时的数据关系',2)
code('原顶点位置与法线 → 风动形变 → 新位置与几何朝向\nUV0 → 表面贴图 → Lit 光照\nThickness 与 Profile → 散射和透射')
p('风动后，顶点法线与切线方向也需要与形变保持一致，才能让普通法线图和 Bent Normal 的空间变换仍然合理。只移动位置会出现“模型弯了，但光照方向没跟上”的问题。')
p('你当前 TreeWindEvaluate 已计算形变法线，但 ASE 使用的 TreeWind 入口只返回位置，没有把该法线结果接出来。它不是 Thickness 或 Diffusion Profile 可以补偿的事情。这里记录实现关系，不把讲义当作已经完成的 Shader 修改。')
h('关于之前叶片变红的排查结论',2)
p('此前对照只证实：中性 BNM 和单独更换 Profile 没有消除红色，关闭 SSS 与 Transmission 的那次测试恢复绿色。因此当时只把范围缩小到了散射／透光相关路径，尚未确认最终根因。不要记成“BNM 一定导致变红”或“接 BambooLeaves 就一定修好”。材质资源、运行时实例、预览和场景也需要区分。')

h('9 参数速查与资料位置')
table(['想调整的效果','先看哪里','不要混淆'],[
('表面小凹凸','Normal Map 与 Normal Scale','不改变轮廓'),
('环境遮挡方向','Bent Normal 与 AO','不是风动弯曲法线'),
('高光宽窄','Smoothness','不是光源强度'),
('背光透射强弱','Thickness Profile Transmission Mask','不是 Alpha 透明混合'),
('光晕扩散范围','Scattering Distance 与 Subsurface Mask','不是整幅图高斯模糊'),
('颜色纹理清晰度','Texturing Mode','不是贴图分辨率'),
('叶片轮廓','Albedo Alpha 与 Clip Threshold','不是 Thickness'),
('枝条摆动幅度','风动强度与最大旋转角','不是 SSS 或 Bent Normal')],[1.6,3.2,1.9])
h('原始资源位置',2)
p('以下路径相对于 E:/UnityHub/Wind。Project 面板中按文件名搜索通常最快。')
code('Assets/SampleSceneAssets/Textures/General/\n    Bamboo_A_Albedo.png\n    Bamboo_A_Normal.png\n    Bamboo_A_MaskMap.png\n    Bamboo_A_BNM.png\n    Bamboo_A_Thickness.png\n    Bamboo_A_Height.png')
code('Assets/SampleSceneAssets/Materials/General/\n    Bamboo_A.mat\n    Bamboo_Leaf_A.mat\nAssets/SampleSceneAssets/Settings/DiffusionProfiles/\n    BambooLeaves.asset')
h('核对资料',2)
p('本讲义中的模板和算法说明以本地项目源码为主。文中的 L 编号可按下面的路径与函数搜索；U 编号是补充的 Unity 官方概念说明。')
refs=[
('L1 ASE 模板','Assets/AmplifyShaderEditor/Plugins/EditorResources/Templates/HDRP/Lit.shader；查找 Material Type、Normal Space、ASE_BENT_NORMAL、Thickness。'),
('L2 原竹子资产','本章上方的两份材质、六张贴图的 .meta 文件，以及 BambooLeaves.asset。'),
('L3 扩散与透射函数','HDRP 包 Runtime/Material/DiffusionProfile/DiffusionProfile.hlsl；ComputeTransmittanceDisney 与 EvalBurleyDiffusionProfile。'),
('L4 Profile 参数转换','HDRP 包 Runtime/Material/DiffusionProfile/DiffusionProfileSettings.cs；UpdateKernel、UpdateCache。以及 Runtime/Material/SubsurfaceScattering/SubsurfaceScattering.hlsl；FillMaterialTransmission。'),
('L5 SSS 实际滤波','HDRP 包 Runtime/Material/SubsurfaceScattering/SubsurfaceScattering.compute；ComputeBilateralWeight、distScale、sampleBudget、totalIrradiance。'),
('L6 风动实现','Assets/Wind/Shaders&Materials/TreeWind.hlsl；TreeWindEvaluate 与 TreeWind。'),
]
for title,body in refs:p(title+'  '+body)
p('HDRP 包目录：Library/PackageCache/com.unity.render-pipelines.high-definition@49ad9dd6ab9a/。package.json 确认版本为 17.6.0。')
p('U1 Unity 官方 17.0 系列 SSS 概述\nhttps://docs.unity.cn/Packages/com.unity.render-pipelines.high-definition@17.0/manual/skin-and-diffusive-surfaces-subsurface-scattering.html')
p('U2 Unity 官方 17.0 系列 Lit Shader 参数说明\nhttps://docs.unity.cn/Packages/com.unity.render-pipelines.high-definition@17.0/manual/Lit-Shader.html')
# Add bookmarks to chapters for Word navigation, mark source urls readable; headings already populate navigation pane.
for i,para in enumerate(doc.paragraphs):
    if para.style.name=='Heading 1':
        b=OxmlElement('w:bookmarkStart');b.set(qn('w:id'),str(i));b.set(qn('w:name'),'chapter_'+str(i));e=OxmlElement('w:bookmarkEnd');e.set(qn('w:id'),str(i));para._p.insert(0,b);para._p.append(e)
# Keep images with captions and headings with content; natural pagination otherwise.
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            for para in c.paragraphs:para.paragraph_format.keep_with_next=False
# Remove inherited title rules and keep short tables together.
for style in doc.styles:
    for b in list(style._element.iter(qn('w:pBdr'))): b.getparent().remove(b)
for para in doc.paragraphs:
    for b in list(para._p.iter(qn('w:pBdr'))): b.getparent().remove(b)
for t in doc.tables:
    if len(t.rows)<=5:
        for row in t.rows[:-1]:
            for c in row.cells:
                for para in c.paragraphs: para.paragraph_format.keep_with_next=True
# Compact source notes without reducing the main text size.
inside_refs=False
for para in doc.paragraphs:
    if para.text=='核对资料': inside_refs=True
    elif inside_refs:
        para.paragraph_format.space_after=Pt(5)
        para.paragraph_format.line_spacing=1.05
        for r in para.runs:r.font.size=Pt(9.5)
# Turn web reference paragraphs into concise clickable labels.
from docx.opc.constants import RELATIONSHIP_TYPE as RT
for para in doc.paragraphs:
    if para.text.startswith('U1 ') or para.text.startswith('U2 '):
        label,url=para.text.split('\n',1)
        para.clear()
        link=OxmlElement('w:hyperlink');link.set(qn('r:id'),doc.part.relate_to(url,RT.HYPERLINK,is_external=True))
        r=OxmlElement('w:r');pr=OxmlElement('w:rPr');co=OxmlElement('w:color');co.set(qn('w:val'),'24536A');pr.append(co);r.append(pr);tx=OxmlElement('w:t');tx.text=label+'  点击查看';r.append(tx);link.append(r);para._p.append(link)
out=ROOT/'ASE_HDRP竹叶材质学习讲义.docx';doc.save(out)
print(str(out))
print('paragraphs',len(doc.paragraphs),'tables',len(doc.tables),'chars',sum(len(x.text) for x in doc.paragraphs))
