# -*- coding: utf-8 -*-
import json, re, os
HERE=os.path.dirname(os.path.abspath(__file__))
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Image, PageBreak, KeepTogether, NextPageTemplate)

pdfmetrics.registerFont(TTFont('Serif','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'))
pdfmetrics.registerFont(TTFont('Serif-Bold','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('Serif', normal='Serif', bold='Serif-Bold', italic='Serif', boldItalic='Serif-Bold')

blocks=json.load(open(os.path.join(HERE,'blocks.json')))
OUT=os.path.join(HERE,'..','LR2_gamiltonov_kontur.pdf')
os.makedirs(os.path.dirname(OUT),exist_ok=True)

body=ParagraphStyle('body',fontName='Serif',fontSize=13.2,leading=20.5,alignment=TA_JUSTIFY,
                    firstLineIndent=35,spaceAfter=0)
body_ni=ParagraphStyle('body_ni',parent=body,firstLineIndent=0)
h1=ParagraphStyle('h1',fontName='Serif-Bold',fontSize=13.6,leading=20,alignment=TA_LEFT,
                  spaceBefore=12,spaceAfter=6)
h2=ParagraphStyle('h2',fontName='Serif-Bold',fontSize=13.2,leading=20,alignment=TA_LEFT,
                  spaceBefore=8,spaceAfter=4)
formula=ParagraphStyle('formula',parent=body_ni,alignment=TA_CENTER,spaceBefore=4,spaceAfter=4)
cap=ParagraphStyle('cap',fontName='Serif',fontSize=11.4,leading=15,alignment=TA_LEFT,spaceBefore=6,spaceAfter=3)
cover_c=ParagraphStyle('cc',fontName='Serif',fontSize=14,leading=21,alignment=TA_CENTER)
cover_r=ParagraphStyle('cr',fontName='Serif',fontSize=14,leading=21,alignment=TA_RIGHT,rightIndent=30)
cover_cb=ParagraphStyle('ccb',parent=cover_c,fontName='Serif-Bold',fontSize=15)
cover_rb=ParagraphStyle('crb',parent=cover_r,fontName='Serif-Bold')
small=ParagraphStyle('small',fontName='Serif',fontSize=11,leading=15)

TOKEN=re.compile(r'(_\{[^}]*\}|\^\{[^}]*\})')
def rich(text):
    text=(text.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'))
    def rep(m):
        s=m.group(0)
        if s.startswith('_{'): return '<sub>'+s[2:-1]+'</sub>'
        return '<super>'+s[2:-1]+'</super>'
    return TOKEN.sub(rep,text)

doc=BaseDocTemplate(OUT,pagesize=A4,leftMargin=2.5*cm,rightMargin=1.5*cm,topMargin=1.8*cm,bottomMargin=1.8*cm,
                    title='Лабораторная работа №2. Нахождение гамильтонова контура минимальной длины',
                    author='Камаев И. А.')
frame=Frame(doc.leftMargin,doc.bottomMargin,doc.width,doc.height,id='n')
LW,LH=landscape(A4)
lframe=Frame(2.0*cm,1.5*cm,LW-2.0*cm-1.5*cm,LH-3.0*cm,id='l')
def footer(canv,doc_):
    canv.saveState(); canv.setFont('Serif',9)
    canv.drawCentredString(A4[0]/2,1.1*cm,str(canv.getPageNumber()))
    canv.restoreState()
def footer_l(canv,doc_):
    canv.saveState(); canv.setFont('Serif',9)
    canv.drawCentredString(LW/2,0.9*cm,str(canv.getPageNumber()))
    canv.restoreState()
doc.addPageTemplates([PageTemplate(id='p',frames=[frame],onPage=footer,pagesize=A4),
                     PageTemplate(id='land',frames=[lframe],onPage=footer_l,pagesize=landscape(A4))])

story=[]

def make_table(data):
    ncols=len(data[0])
    avail=doc.width
    w0=1.0*cm; wl=1.0*cm
    wmid=min(1.35*cm,(avail-w0-wl)/(ncols-2))
    widths=[w0]+[wmid]*(ncols-2)+[wl]
    rows=[]
    for i,row in enumerate(data):
        r=[]
        for j,v in enumerate(row):
            stl=ParagraphStyle('c',fontName='Serif-Bold' if (i>0 and j==0) else 'Serif',fontSize=10.6,leading=12.6,alignment=TA_CENTER)
            r.append(Paragraph(rich(str(v)),stl))
        rows.append(r)
    t=Table(rows,colWidths=widths,rowHeights=[0.56*cm]*len(rows),hAlign='CENTER')
    t.setStyle(TableStyle([
        ('GRID',(0,0),(-1,-1),0.6,colors.black),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('LEFTPADDING',(0,0),(-1,-1),1),('RIGHTPADDING',(0,0),(-1,-1),1),
        ('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0),
    ]))
    return t

for b in blocks:
    k=b[0]
    if k=='cover':
        for text,style in b[1]:
            if isinstance(style,str): style={'big':True}
            if style.get('big'):
                story.append(Spacer(1,20)); continue
            if not text: continue
            if style.get('right'):
                bold = text in ('Камаев И. А.','Какурина А. В.')
                story.append(Paragraph(rich(text), cover_rb if False else cover_r))
            elif text=='Лабораторная работа №2' or style.get('bold'):
                story.append(Paragraph(rich(text), cover_cb))
            else:
                story.append(Paragraph(rich(text), cover_c))
    elif k=='pagebreak':
        story.append(PageBreak())
    elif k=='h':
        story.append(Paragraph(rich(b[1]),h1))
    elif k=='h2':
        story.append(Paragraph(rich(b[1]),h2))
    elif k=='p':
        style=b[2] if len(b)>2 else {}
        st=body_ni if style.get('noindent') else body
        story.append(Paragraph(rich(b[1]),st))
    elif k=='pl':
        story.append(Paragraph(rich(b[1]),body_ni))
    elif k=='formula':
        story.append(Paragraph(rich(b[1]),formula))
    elif k=='table':
        data,caption=b[1],b[2]
        story.append(KeepTogether([Paragraph(rich(caption),cap), make_table(data)]))
        story.append(Spacer(1,8))
    elif k=='lscape_on':
        story.append(NextPageTemplate('land'))
        story.append(PageBreak())
    elif k=='lscape_off':
        story.append(NextPageTemplate('p'))
        story.append(PageBreak())
    elif k=='img':
        path,w_,c=b[1],b[2],b[3]
        from PIL import Image as PILImage
        fpath=path if os.path.isabs(path) else os.path.join(HERE,path)
        iw,ih=PILImage.open(fpath).size
        width=w_*cm; height=width*ih/iw
        img=Image(fpath,width=width,height=height)
        story.append(KeepTogether([img,Paragraph(rich(c),ParagraphStyle('ic',parent=cap,alignment=TA_CENTER))]))
        story.append(Spacer(1,8))

doc.build(story)
print('saved',OUT,os.path.getsize(OUT))
