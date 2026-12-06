# -*- coding: utf-8 -*-
import json, re, os
HERE=os.path.dirname(os.path.abspath(__file__))
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

blocks=json.load(open(os.path.join(HERE,'blocks.json')))
OUT=os.path.join(HERE,'..','ЛР2_гамильтонов_контур.docx')
os.makedirs(os.path.dirname(OUT),exist_ok=True)

doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
sec.left_margin=Cm(2.5); sec.right_margin=Cm(1.5)
sec.top_margin=Cm(2.0); sec.bottom_margin=Cm(2.0)

st=doc.styles['Normal']
st.font.name='Times New Roman'; st.font.size=Pt(14)
st.element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
pf=st.paragraph_format
pf.line_spacing=1.5; pf.space_after=Pt(0); pf.space_before=Pt(0)
pf.first_line_indent=Cm(1.25); pf.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY

TOKEN=re.compile(r'(_\{[^}]*\}|\^\{[^}]*\})')
def add_rich(p, text, size=14, bold=False):
    for part in TOKEN.split(text):
        if not part: continue
        if part.startswith('_{'):
            r=p.add_run(part[2:-1]); r.font.subscript=True
        elif part.startswith('^{'):
            r=p.add_run(part[2:-1]); r.font.superscript=True
        else:
            r=p.add_run(part)
        r.font.size=Pt(size); r.font.name='Times New Roman'; r.bold=bold

def set_cell_borders(cell):
    tcPr=cell._tc.get_or_add_tcPr()
    borders=OxmlElement('w:tcBorders')
    for edge in ('top','left','bottom','right'):
        el=OxmlElement(f'w:{edge}')
        el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'6')
        el.set(qn('w:space'),'0'); el.set(qn('w:color'),'000000')
        borders.append(el)
    tcPr.append(borders)

def add_table(data, widths):
    nrows=len(data); ncols=len(data[0])
    t=doc.add_table(rows=nrows, cols=ncols)
    t.style='Table Grid'
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    for i,row in enumerate(data):
        for j,val in enumerate(row):
            cell=t.cell(i,j)
            cell.width=Cm(widths[j])
            p=cell.paragraphs[0]
            p.paragraph_format.first_line_indent=Cm(0)
            p.paragraph_format.line_spacing=1.0
            p.paragraph_format.space_after=Pt(0)
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            add_rich(p,str(val),size=12,bold=(i>0 and j==0))
    # column widths for all cells
    for row in t.rows:
        for j,cell in enumerate(row.cells):
            cell.width=Cm(widths[j])
    return t

TABNO=[0]
for b in blocks:
    kind=b[0]
    if kind=='cover':
        for text,style in b[1]:
            if isinstance(style,str): style={'big':True}
            p=doc.add_paragraph()
            p.paragraph_format.first_line_indent=Cm(0)
            p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.RIGHT if style.get('right') else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing=1.5 if not style.get('big') else 1.0
            if text: add_rich(p,text,size=16 if style.get('right') or 'Лабораторная' in text or '«' in text else 14,bold=style.get('bold',False))
    elif kind=='pagebreak':
        doc.add_page_break()
    elif kind=='h':
        p=doc.add_paragraph()
        p.paragraph_format.first_line_indent=Cm(0)
        p.paragraph_format.space_before=Pt(14)
        p.paragraph_format.space_after=Pt(6)
        p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.keep_with_next=True
        add_rich(p,b[1],size=14,bold=True)
    elif kind=='h2':
        p=doc.add_paragraph()
        p.paragraph_format.first_line_indent=Cm(0)
        p.paragraph_format.space_before=Pt(10)
        p.paragraph_format.space_after=Pt(4)
        p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.keep_with_next=True
        add_rich(p,b[1],size=14,bold=True)
    elif kind=='p':
        text=b[1]; style=b[2] if len(b)>2 else {}
        p=doc.add_paragraph()
        if style.get('noindent'): p.paragraph_format.first_line_indent=Cm(0)
        add_rich(p,text)
    elif kind=='pl':
        p=doc.add_paragraph()
        p.paragraph_format.first_line_indent=Cm(0)
        add_rich(p,b[1])
    elif kind=='formula':
        p=doc.add_paragraph()
        p.paragraph_format.first_line_indent=Cm(0)
        p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
        add_rich(p,b[1])
    elif kind=='table':
        data,caption=b[1],b[2]
        # caption
        p=doc.add_paragraph()
        p.paragraph_format.first_line_indent=Cm(0)
        p.paragraph_format.space_before=Pt(8)
        p.paragraph_format.space_after=Pt(3)
        p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.keep_with_next=True
        add_rich(p,caption,size=12)
        ncols=len(data[0])
        avail=17.0
        w0=1.1; wl=1.1
        wmid=min(1.35,(avail-w0-wl)/(ncols-2))
        widths=[w0]+[wmid]*(ncols-2)+[wl]
        add_table(data,widths)
        # spacing after table
        p=doc.add_paragraph()
        p.paragraph_format.first_line_indent=Cm(0)
        p.paragraph_format.line_spacing=0.6
        r=p.add_run('')
        r.font.size=Pt(6)
    elif kind=='lscape_on':
        s2=doc.add_section(WD_SECTION.NEW_PAGE)
        s2.orientation=WD_ORIENT.LANDSCAPE
        s2.page_width=Cm(29.7); s2.page_height=Cm(21.0)
        s2.left_margin=Cm(2.0); s2.right_margin=Cm(1.5)
        s2.top_margin=Cm(1.5); s2.bottom_margin=Cm(1.5)
    elif kind=='lscape_off':
        s3=doc.add_section(WD_SECTION.NEW_PAGE)
        s3.orientation=WD_ORIENT.PORTRAIT
        s3.page_width=Cm(21.0); s3.page_height=Cm(29.7)
        s3.left_margin=Cm(2.5); s3.right_margin=Cm(1.5)
        s3.top_margin=Cm(2.0); s3.bottom_margin=Cm(2.0)
    elif kind=='img':
        path,w,cap=b[1],b[2],b[3]
        p=doc.add_paragraph()
        p.paragraph_format.first_line_indent=Cm(0)
        p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next=True
        p.add_run().add_picture(os.path.join(HERE,path),width=Cm(w))
        p2=doc.add_paragraph()
        p2.paragraph_format.first_line_indent=Cm(0)
        p2.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_after=Pt(6)
        add_rich(p2,cap,size=12)

doc.save(OUT)
print('saved',OUT, os.path.getsize(OUT))
