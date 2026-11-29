from pathlib import Path
p=Path(r'E:/UnityHub/Wind/Archive/BambooLearning20261125/build_guide.py')
s=p.read_text(encoding='utf-8-sig')
s=s.replace("h('三个 Mask 不要混用',2)","h('三项控制不要混用',2)")
s=s.replace("a.paragraph_format.left_indent=Inches(.12)","a.paragraph_format.left_indent=Inches(.12);a.paragraph_format.keep_together=True")
s=s.replace("eq(['t = t_min + h × (t_max − t_min)'])","eq(['t = ', sub('t','min'), ' + h × (', sub('t','max'), ' − ', sub('t','min'), ')'])")
s=s.replace("def eq(nodes):", "def sub(base,index):\n    s=OxmlElement('m:sSub');e=OxmlElement('m:e');sp=OxmlElement('m:sub');e.append(mr(base));sp.append(mr(index));s.extend([e,sp]);return s\ndef eq(nodes):")
s=s.replace("out=ROOT/'ASE_HDRP竹叶材质学习讲义.docx';doc.save(out)","""# Remove inherited title rules and keep short tables together.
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
        label,url=para.text.split('\\n',1)
        para.clear()
        link=OxmlElement('w:hyperlink');link.set(qn('r:id'),doc.part.relate_to(url,RT.HYPERLINK,is_external=True))
        r=OxmlElement('w:r');pr=OxmlElement('w:rPr');co=OxmlElement('w:color');co.set(qn('w:val'),'24536A');pr.append(co);r.append(pr);tx=OxmlElement('w:t');tx.text=label+'  点击查看';r.append(tx);link.append(r);para._p.append(link)
out=ROOT/'ASE_HDRP竹叶材质学习讲义.docx';doc.save(out)""")
p.write_text(s,encoding='utf-8')
