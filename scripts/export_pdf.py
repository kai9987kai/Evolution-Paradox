"""Typeset the Markdown paper and empirical paired plot using local packages."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
from markdown_it import MarkdownIt
from pypdf import PdfReader
from reportlab.graphics.shapes import Drawing, Line, Circle, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer

ROOT=Path(__file__).resolve().parents[1]
paper=ROOT/"research/PAPER.md"
styles=getSampleStyleSheet()
styles["BodyText"].leading=14
styles["BodyText"].spaceAfter=6
styles["Heading1"].textColor=colors.HexColor("#214f40")

def inline(tokens):
    out=[]
    for t in tokens:
        if t.type=="text":
            out.append(escape(t.content))
        elif t.type in ("strong_open","strong_close"):
            out.append("<b>" if t.type=="strong_open" else "</b>")
        elif t.type=="link_open":
            out.append("<a color='#245f50' href="+quoteattr(t.attrGet("href"))+">")
        elif t.type=="link_close":
            out.append("</a>")
        elif t.type=="softbreak":
            out.append(" ")
    return "".join(out)

def figure():
    rows=list(csv.DictReader((ROOT/"results/primary_pairs.csv").open()))
    values=[float(r["delta"]) for r in rows]
    lo,hi=min(values),max(values)
    def y(v):return 25+95*(v-lo)/(hi-lo)
    d=Drawing(460,162)
    d.add(String(4,149,"Post-shock population difference, diversity minus rigid",fontSize=12))
    d.add(Line(10,y(0),450,y(0),strokeColor=colors.lightgrey))
    for i,(r,v) in enumerate(zip(rows,values)):
        x=22+i*38
        d.add(Line(x,y(0),x,y(v),strokeColor=colors.seagreen))
        d.add(Circle(x,y(v),2,fillColor=colors.seagreen))
        d.add(String(x-9,y(v)+6,f"{v:+.1f}",fontSize=7))
        d.add(String(x-9,8,r["seed"],fontSize=7))
    return d

def main():
    blocks=[]
    style="BodyText"
    table=None
    for t in MarkdownIt().enable("table").parse(paper.read_text(encoding="utf8")):
        if t.type=="heading_open":
            style="Title" if t.tag=="h1" else "Heading2"
        elif t.type=="paragraph_open":
            style="BodyText"
        elif t.type=="table_open":
            table=[]
        elif t.type=="tr_open":
            table.append([])
        elif t.type=="inline":
            if any(c.type=="image" for c in t.children):
                blocks.append(figure())
            elif table is not None:
                table[-1].append(Paragraph(inline(t.children),styles["Normal"]))
            else:
                blocks.append(Paragraph(inline(t.children),styles[style]))
        elif t.type=="table_close":
            tbl=Table(table,colWidths=[104,72,70,66,76,87],repeatRows=1)
            tbl.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#e0ebdf")),("VALIGN",(0,0),(-1,-1),"TOP"),("LINEBELOW",(0,-1),(-1,-1),.6,colors.grey)]))
            blocks.extend([tbl,Spacer(1,8)])
            table=None
    pdf=paper.with_suffix(".pdf")
    SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=52,rightMargin=52,topMargin=45,bottomMargin=45,title="Evolution Paradox").build(blocks)
    pages=PdfReader(pdf).pages
    assert len(pages)>=2 and "Reproducibility" in "".join(p.extract_text() for p in pages)
    print(f"Verified {len(pages)} pages in {pdf.name}")

if __name__=="__main__":
    main()
