"""Common report rendering with matching DOCX, PDF and Markdown content."""
from pathlib import Path
from html import escape
import json
import numpy as np
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def write_docx(pages,path,brief=False):
    d=Document();s=d.sections[0]
    s.page_width=Inches(8.5);s.page_height=Inches(11)
    s.top_margin=Inches(.62);s.bottom_margin=Inches(.62);s.left_margin=Inches(.65);s.right_margin=Inches(.65)
    styles=d.styles
    for name in ['Normal','Body Text']:
        styles[name].font.name='Arial';styles[name].font.size=Pt(10 if not brief else 10.3)
        styles[name].paragraph_format.space_after=Pt(6)
        styles[name].paragraph_format.line_spacing=1.04
    styles['Title'].font.name='Arial';styles['Title'].font.size=Pt(20 if brief else 21)
    styles['Title'].font.color.rgb=RGBColor(0,0,0)
    styles['Title'].paragraph_format.space_after=Pt(8)
    styles['Heading 1'].font.name='Arial';styles['Heading 1'].font.size=Pt(15)
    styles['Heading 1'].font.color.rgb=RGBColor(0,0,0)
    styles['Heading 1'].paragraph_format.space_after=Pt(7)
    styles['Heading 2'].font.name='Arial';styles['Heading 2'].font.size=Pt(11.5)
    styles['Heading 2'].font.color.rgb=RGBColor.from_string('176B95')
    styles['Heading 2'].paragraph_format.space_before=Pt(6);styles['Heading 2'].paragraph_format.space_after=Pt(5)
    for i,(title,blocks) in enumerate(pages):
        if i:d.add_page_break()
        d.add_paragraph(title,'Title' if i==0 else 'Heading 1')
        for kind,v in blocks:
            if kind in ['p','note']:
                pp=d.add_paragraph(v)
                if kind=='note':
                    for rr in pp.runs:rr.font.size=Pt(8);rr.font.color.rgb=RGBColor.from_string('4D5961')
                    pp.paragraph_format.space_after=Pt(5)
            elif kind=='h':d.add_paragraph(v,'Heading 2')
            elif kind=='image':
                pathim,height=v
                from PIL import Image as PILImage
                im=PILImage.open(pathim);ratio=im.width/im.height
                height=min(height,7.2/ratio)
                d.add_picture(pathim,height=Inches(height),width=Inches(height*ratio))
                d.paragraphs[-1].paragraph_format.space_after=Pt(3)
            elif kind=='table':
                heads,rows,widths=v;t=d.add_table(rows=1,cols=len(heads));t.autofit=False
                widths=widths or [1]*len(heads);widths=[w/sum(widths)*7.2 for w in widths]
                for j,x in enumerate(heads):t.rows[0].cells[j].text=str(x)
                header=t.rows[0]._tr.get_or_add_trPr();repeat=OxmlElement('w:tblHeader');header.append(repeat)
                for row in rows:
                    cells=t.add_row().cells
                    for j,x in enumerate(row):cells[j].text=str(x)
                for ri,row in enumerate(t.rows):
                    pr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');pr.append(cant)
                    for j,c in enumerate(row.cells):
                        c.width=Inches(widths[j]);tcPr=c._tc.get_or_add_tcPr()
                        shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E9F1F5' if ri==0 else ('F5F7F8' if ri%2==0 else 'FFFFFF'));tcPr.append(shade)
                        for pp in c.paragraphs:
                            pp.paragraph_format.space_after=Pt(2);pp.paragraph_format.space_before=Pt(2);pp.paragraph_format.line_spacing=1.0
                            for rr in pp.runs:rr.font.size=Pt(8.4 if len(heads)>=5 else 8.8);rr.bold=(ri==0)
                # Make grid and cell widths agree; prevents Word/LibreOffice from retaining equal columns.
                for j,w in enumerate(widths):t.columns[j].width=Inches(w)
                d.add_paragraph().paragraph_format.space_after=Pt(1)
    footer=s.footer.paragraphs[0];footer.alignment=2
    rr=footer.add_run('Polk County BRFSS  |  ');rr.font.name='Arial';rr.font.size=Pt(8)
    fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
    d.core_properties.title=pages[0][0];d.core_properties.author='';d.core_properties.subject='Iowa BRFSS descriptive survey analysis'
    # Remove inherited Word template paragraph rules, including the default Title rule.
    for element in [d.styles.element,d.element]:
        for border in element.xpath('.//w:pBdr'):border.getparent().remove(border)
    d.save(path)

def write_pdf(pages,path,brief=False):
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    if Path(font).exists():
        pdfmetrics.registerFont(TTFont('Audit',font));pdfmetrics.registerFont(TTFont('AuditBold',bold));face,bface='Audit','AuditBold'
    else:face,bface='Helvetica','Helvetica-Bold'
    sty={'body':ParagraphStyle('body',fontName=face,fontSize=9.1 if not brief else 9.6,leading=12.8,spaceAfter=6),
         'note':ParagraphStyle('note',fontName=face,fontSize=7.1,leading=9.5,textColor=colors.HexColor('#4D5961'),spaceAfter=5),
         'title':ParagraphStyle('title',fontName=bface,fontSize=19,leading=23,spaceAfter=9),
         'h1':ParagraphStyle('h1',fontName=bface,fontSize=14,leading=18,spaceAfter=8),
         'h2':ParagraphStyle('h2',fontName=bface,fontSize=10.8,leading=14,spaceAfter=5,spaceBefore=5,textColor=colors.HexColor('#176B95')),
         'cell':ParagraphStyle('cell',fontName=face,fontSize=7.3,leading=9.4),
         'head':ParagraphStyle('head',fontName=bface,fontSize=7.3,leading=9.4)}
    story=[]
    for i,(title,blocks) in enumerate(pages):
        if i:story.append(PageBreak())
        story.append(Paragraph(escape(title),sty['title' if i==0 else 'h1']))
        for kind,v in blocks:
            if kind in ['p','note','h']:story.append(Paragraph(escape(v),sty[{'p':'body','note':'note','h':'h2'}[kind]]))
            elif kind=='image':
                from PIL import Image as PI
                p,hgt=v;im=PI.open(p);hgt=min(hgt,7.2*im.height/im.width)
                story.append(Image(p,height=hgt*72,width=hgt*72*im.width/im.height));story.append(Spacer(1,4))
            elif kind=='table':
                heads,rows,widths=v;weights=widths or [1]*len(heads)
                widths=[w/sum(weights)*7.2*72 for w in weights]
                data=[[Paragraph(escape(str(x)),sty['head']) for x in heads]]+[[Paragraph(escape(str(x)),sty['cell']) for x in row] for row in rows]
                tt=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
                tt.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9F1F5')),
                                        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F5F7F8')]),
                                        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),
                                        ('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
                story.extend([tt,Spacer(1,6)])
    def footer(canv,doc):
        canv.setFont(face,7);canv.setFillColor(colors.HexColor('#59666E'))
        canv.drawRightString(7.85*72,.34*72,f'Polk County BRFSS  |  {doc.page}')
    doc=SimpleDocTemplate(str(path),pagesize=(8.5*72,11*72),leftMargin=.65*72,rightMargin=.65*72,
                           topMargin=.62*72,bottomMargin=.62*72,title=pages[0][0],author='')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

def write_md(pages,path):
    text=[]
    for i,(title,blocks) in enumerate(pages):
        text+=['# '+title,'']
        for kind,v in blocks:
            if kind in ['p','note']:text+=[v,'']
            elif kind=='h':text+=['## '+v,'']
            elif kind=='image':text+=['![Figure](../outputs/figures/'+Path(v[0]).name+')','']
            elif kind=='table':
                heads,rows,_=v;text+=['| '+' | '.join(heads)+' |','| '+' | '.join(['---']*len(heads))+' |']
                text+=['| '+' | '.join(str(s).replace('|','/') for s in row)+' |' for row in rows];text+=['']
    path.write_text('\n'.join(text))
