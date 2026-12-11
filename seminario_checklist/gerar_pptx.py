#!/usr/bin/env python3
"""Gera slides_checklist_editavel.pptx (13 slides do seminário CheckList, texto editável) com as falas nas notas.
Conteúdo gerado por IA (Claude). Requer python-pptx.

Uso (na raiz do repositório):
    python seminario_checklist/gerar_pptx.py seminario_checklist/roteiro_apresentacao_en.md seminario_checklist/slides_checklist_editavel.pptx
"""
import re, sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

DARK=RGBColor(0x1B,0x2A,0x41); LIGHT=RGBColor(0xF8,0xF6,0xF1); BLUE=RGBColor(0x2F,0x5D,0x8A)
ORANGE=RGBColor(0xA4,0x4E,0x1E); GRAY=RGBColor(0x4A,0x55,0x68); WHITE=RGBColor(0xFF,0xFF,0xFF)
LINE=RGBColor(0xD9,0xD4,0xC7); HEAD="Georgia"; BODY="Arial"

script = open(sys.argv[1], encoding="utf-8").read()
notes = {}
for m in re.finditer(r"^## Slide (\d+) — .*?\n(.*?)(?=^---|^## If someone)", script, re.S|re.M):
    t = m.group(2).strip()
    t = re.sub(r"\*\*(.*?)\*\*", r"\1", t); t = re.sub(r"\*\[(.*?)\]\*", r"[\1]", t); t = re.sub(r"\*(.*?)\*", r"\1", t)
    notes[int(m.group(1))] = t

prs = Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
blank = prs.slide_layouts[6]

def bg(s, c):
    f=s.background.fill; f.solid(); f.fore_color.rgb=c

def text(s, x,y,w,h, runs, size=18, color=DARK, font=BODY, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False):
    tb=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=tb.text_frame; tf.word_wrap=True
    tf.vertical_anchor=anchor
    for a in ("margin_left","margin_right","margin_top","margin_bottom"): setattr(tf,a,Inches(0.05))
    paras = runs if isinstance(runs,list) else [runs]
    for i,p in enumerate(paras):
        para = tf.paragraphs[0] if i==0 else tf.add_paragraph(); para.alignment=align
        segs = p if isinstance(p,tuple) else (p,)
        for seg in segs:
            if isinstance(seg,str): seg=dict(t=seg)
            r=para.add_run(); r.text=seg["t"]; f=r.font
            f.size=Pt(seg.get("size",size)); f.name=seg.get("font",font); f.bold=seg.get("bold",bold); f.italic=seg.get("italic",italic)
            f.color.rgb=seg.get("color",color)
        if i>0: para.space_before=Pt(6)
    return tb

def box(s,x,y,w,h,fill=WHITE,line=LINE):
    b=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h))
    b.fill.solid(); b.fill.fore_color.rgb=fill
    if line is None: b.line.fill.background()
    else: b.line.color.rgb=line; b.line.width=Pt(1)
    b.shadow.inherit=False; return b

def header(s, kicker, title, size=34):
    bg(s,LIGHT)
    text(s,0.8,0.5,11.7,0.4,kicker,size=14,color=ORANGE,bold=True)
    text(s,0.8,0.85,11.7,1.0,title,size=size,font=HEAD,color=DARK)
    l=s.shapes.add_connector(1,Inches(0.8),Inches(1.85),Inches(2.3),Inches(1.85)); l.line.color.rgb=ORANGE; l.line.width=Pt(3)

def source(s, t):
    text(s,0.8,6.85,11.7,0.4,t,size=11,color=GRAY,italic=True)

def callout(s, runs, y=5.55, h=0.95):
    box(s,0.8,y,11.73,h,fill=DARK,line=None)
    text(s,1.1,y,11.2,h,[runs],size=20,color=WHITE,anchor=MSO_ANCHOR.MIDDLE)

def cards(s, items, y=2.3, h=2.9, num=False):
    n=len(items); gap=0.3; w=(11.73-gap*(n-1))/n
    for i,it in enumerate(items):
        x=0.8+i*(w+gap); box(s,x,y,w,h)
        bar=box(s,x,y,0.09,h,fill=BLUE,line=None)
        paras=[]
        if num: paras.append(dict(t=str(i+1),size=30,font=HEAD,color=ORANGE,bold=True))
        paras.append(dict(t=it[0],size=24,font=HEAD,bold=True,color=DARK))
        for k,line in enumerate(it[1:]):
            paras.append(dict(t=line,size=18 if k==0 else 16,color=GRAY if k==0 else BLUE,italic=(k>0)))
        text(s,x+0.35,y+0.3,w-0.6,h-0.5,[(p,) for p in paras])

def table(s, rows, colw, y=2.3, rowh=0.6, size=18, hl=None):
    sh=s.shapes.add_table(len(rows),len(rows[0]),Inches(0.8),Inches(y),Inches(sum(colw)),Inches(rowh*len(rows)))
    t=sh.table
    for j,w in enumerate(colw): t.columns[j].width=Inches(w)
    for i,r in enumerate(rows):
        for j,v in enumerate(r):
            c=t.cell(i,j); c.text=""; c.fill.solid(); c.fill.fore_color.rgb = DARK if i==0 else (WHITE if i%2 else LIGHT)
            c.vertical_anchor=MSO_ANCHOR.MIDDLE
            p=c.text_frame.paragraphs[0]; run=p.add_run(); run.text=v
            f=run.font; f.size=Pt(size); f.name=BODY; f.color.rgb= WHITE if i==0 else DARK
            f.bold = (i==0 or j==0)
            if hl and (i,j) in hl: f.color.rgb=ORANGE; f.bold=True
            if j>0 and len(rows[0])>2 and colw[j]<3: p.alignment=PP_ALIGN.CENTER
    return t

slides=[]
def new(): s=prs.slides.add_slide(blank); slides.append(s); return s

# 1 cover
s=new(); bg(s,DARK)
text(s,0.9,1.4,11.5,0.4,"PAPER SEMINAR",size=16,color=RGBColor(0xE0,0x8A,0x55),bold=True)
text(s,0.9,1.9,11.5,2.2,"Beyond Accuracy: Behavioral Testing of NLP Models with CheckList",size=44,font=HEAD,color=WHITE)
text(s,0.9,4.3,11.5,0.5,"Ribeiro, Wu, Guestrin & Singh · ACL 2020",size=22,color=RGBColor(0xC9,0xD3,0xE0))
text(s,0.9,5.1,11.5,0.5,"Leonardo · Eduarda · Luis · Valeria",size=22,color=WHITE,bold=True)
text(s,0.9,6.7,11.5,0.4,"AI-generated content (Claude). Review before use.",size=12,color=RGBColor(0x9A,0xA8,0xBB),italic=True)

# 2 problem
s=new(); header(s,"PART 1 · MOTIVATION","The problem: accuracy hides failures")
cards(s,[("Biased test sets","Same biases as the training data"),("One number","Does not show where the model fails"),("Narrow alternatives","One task or one capability at a time")],h=2.7)
callout(s,("BERT: ",dict(t="92.7%",bold=True,color=RGBColor(0xF2,0xA0,0x6E))," on SST-2 — yet fails 85% of “I thought the plane would be awful, but it wasn’t.”"),y=5.3,h=1.2)
source(s,"Ribeiro et al. (2020), §1 and Table 1")

# 3 contributions
s=new(); header(s,"PART 1 · CONTRIBUTIONS","What the paper contributes")
cards(s,[("A method","Test NLP models like software: one skill at a time"),("A free tool","Generates thousands of tests automatically"),("Evidence","Bugs in BERT and in Microsoft, Google, Amazon; users find 3× more bugs")],h=3.9,num=True)
source(s,"Ribeiro et al. (2020), §1 and §6 · github.com/marcotcr/checklist")

# 4 related
s=new(); header(s,"PART 1 · RELATED WORK","Before CheckList: one piece at a time")
table(s,[["Approach","Limitation","Example"],["Accuracy","Only one number","SQuAD leaderboard (Rajpurkar et al., 2016)"],["Robustness and fairness tests","One skill or one task only","Belinkov & Bisk, 2018 · Prabhakaran et al., 2019"],["Challenge sets","Small and hand-made","Naik et al., 2018"],["Knowledge tests","The model knows it, but doesn’t use it","Tenney et al., 2019"]],[3.6,4.0,4.13],y=2.2,rowh=0.62,size=17)
callout(s,(dict(t="CheckList",bold=True)," brings these together, using ideas from ",dict(t="software testing",bold=True),"."),y=5.55,h=0.95)
source(s,"Ribeiro et al. (2020), §1 and §5")

# 5 concepts1
s=new(); header(s,"PART 2 · KEY CONCEPTS","From accuracy to behavioral testing")
cards(s,[("Held-out accuracy","% correct on unseen examples","One number for everything"),("Behavioral testing","Black box: inputs → outputs","One behavior per test")],h=2.8)
callout(s,("Like a school report card per subject, not just the final grade.",),y=5.4,h=1.0)
source(s,"Ribeiro et al. (2020), §1; Beizer (1995)")

# 6 concepts2
s=new(); header(s,"PART 2 · KEY CONCEPTS","Capabilities, perturbations, metamorphic tests")
cards(s,[("Capability","A skill the task needs","Negation: “not poor” ≠ negative"),("Perturbation","A controlled input change","Chicago → Dallas"),("Metamorphic test","Compare outputs, no answer key","Same city swap → same sentiment")],h=3.9)
source(s,"Ribeiro et al. (2020), §2; Segura et al. (2016)")

# 7 concepts3
s=new(); header(s,"PART 2 · KEY CONCEPTS","The tasks and models")
table(s,[["Task","The model must…"],["Sentiment analysis","label text positive, negative or neutral"],["Quora Question Pairs","decide if two questions are duplicates"],["Reading comprehension","answer a question from a paragraph (SQuAD)"]],[4.0,7.73],y=2.2,rowh=0.62,size=18)
callout(s,(dict(t="BERT / RoBERTa: ",bold=True),"pretrained Transformer language models, fine-tuned per task. A ",dict(t="masked LM",bold=True)," fills in a hidden word: “I really [mask] the flight.”"),y=5.15,h=1.35)
source(s,"Ribeiro et al. (2020), §1 and §3")

# 8 matrix
s=new(); header(s,"PART 3 · METHODOLOGY","A matrix of capabilities × test types")
table(s,[["Capability","MFT","INV","DIR"],["Vocabulary","15.0%","16.2%","34.6%"],["Named entities","0.0%","20.8%","—"],["Negation","76.4%","—","—"]],[4.73,2.33,2.33,2.34],y=2.2,rowh=0.68,size=20,hl={(3,1)})
callout(s,("Each cell = failure rate of a commercial model. Black box: no access to internals needed.",),y=5.35,h=1.05)
source(s,"Ribeiro et al. (2020), Figure 1")

# 9 test types
s=new(); header(s,"PART 3 · METHODOLOGY","Three test types")
cards(s,[("MFT","Simple labelled cases","“I didn’t love the flight.” → negative"),("INV","Change should not matter","Cuba → Canada: same prediction"),("DIR","Change has a known effect","+ “You are lame.”: not more positive")],h=2.9)
callout(s,("INV and DIR need ",dict(t="no labels",bold=True),"."),y=5.45,h=0.95)
source(s,"Ribeiro et al. (2020), §2.2")

# 10 results
s=new(); header(s,"PART 4 · PRIMARY RESULTS","“Solved” models fail the basics; users find more bugs",size=29)
def col(x,title,rows):
    box(s,x,2.2,5.71,4.4); box(s,x,2.2,5.71,0.6,fill=BLUE,line=None)
    text(s,x+0.3,2.2,5.2,0.6,title,size=18,color=WHITE,bold=True,anchor=MSO_ANCHOR.MIDDLE)
    for i,(big,small) in enumerate(rows):
        yy=3.0+i*0.88
        text(s,x+0.25,yy,1.35,0.8,big,size=28,font=HEAD,color=ORANGE,bold=True,anchor=MSO_ANCHOR.MIDDLE)
        text(s,x+1.65,yy,3.9,0.8,small,size=16,color=DARK,anchor=MSO_ANCHOR.MIDDLE)
col(0.8,"Models (failure rate)",[("100%","“…awful, but it wasn’t.” (Microsoft, Amazon)"),("100%","he / she coreference (reading comprehension)"),("98%","“before” vs. “after” (BERT, QQP)"),("89%","“John is not a doctor, Mary is.” → John")])
col(6.82,"Users (full tool vs. none)",[("2×","tests created (13.5 vs. 5.8)"),("27×","cases per test (198 vs. 7.3)"),("≈3×","serious bugs (6.2 vs. 2.2)"),("MS","Microsoft: new bugs in a mature model")])
source(s,"Ribeiro et al. (2020), Tables 1–4 and §4.1 · n = 6 users per group")

# 11 applications
s=new(); header(s,"PART 4 · APPLICATIONS","Main applications of CheckList")
items=[("Choosing a model","Compare models skill by skill, not by one score — e.g. research vs. commercial"),("Development cycle","Re-run the same suite on every new model version, as Microsoft’s team planned"),("Benchmarks and pipelines","Add the tests to existing benchmarks and evaluation pipelines"),("Shared test suites","Teams build and reuse tests together; many transfer across tasks")]
for i,(a,b) in enumerate(items):
    x=0.8+(i%2)*5.99; y=2.2+(i//2)*1.6; box(s,x,y,5.74,1.4); box(s,x,y,0.09,1.4,fill=BLUE,line=None)
    text(s,x+0.35,y+0.15,5.2,1.15,[(dict(t=a,size=21,font=HEAD,bold=True),),(dict(t=b,size=16,color=GRAY),)])
callout(s,("Works on any model, even a paid API: no access to data or weights needed.",),y=5.55,h=0.95)
source(s,"Ribeiro et al. (2020), §3, §4.1 and §6")

# 12 conclusion
s=new(); header(s,"PART 4 · CONCLUSION","Accuracy is useful, but not enough")
for i,(t,ls,c) in enumerate([("Takeaways",["Works for any task and model","Finds bugs even in products","Easy to learn"],BLUE),("Limitations",["Behavior only (not labels, security)","Passing ≠ correct","Small user study"],ORANGE)]):
    x=0.8+i*5.99; box(s,x,2.2,5.74,2.95); box(s,x,2.2,0.09,2.95,fill=c,line=None)
    text(s,x+0.35,2.4,5.2,2.6,[(dict(t=t,size=24,font=HEAD,bold=True,color=c),)]+[(dict(t="•  "+l,size=19),) for l in ls])
callout(s,(dict(t="From “how accurate is it?” to “what can it do?”",bold=True),),y=5.45,h=1.0)
source(s,"Ribeiro et al. (2020), §5–6 · “small user study” is the presenters’ observation")

# 13 references
s=new(); bg(s,LIGHT)
text(s,0.8,0.5,11.7,0.8,"References",size=34,font=HEAD)
refs=[("Ribeiro, M. T., Wu, T., Guestrin, C., & Singh, S. (2020). Beyond accuracy: Behavioral testing of NLP models with CheckList. ","Proc. ACL",", 4902–4912."),
("Beizer, B. (1995). ","Black-box testing",". Wiley."),
("Belinkov, Y., & Bisk, Y. (2018). Synthetic and natural noise both break neural machine translation. ","Proc. ICLR","."),
("Naik, A., Ravichander, A., Sadeh, N., Rose, C., & Neubig, G. (2018). Stress test evaluation for natural language inference. ","Proc. COLING","."),
("Prabhakaran, V., Hutchinson, B., & Mitchell, M. (2019). Perturbation sensitivity analysis to detect unintended model biases. ","Proc. EMNLP-IJCNLP",", 5740–5745."),
("Rajpurkar, P., Zhang, J., Lopyrev, K., & Liang, P. (2016). SQuAD: 100,000+ questions for machine comprehension of text. ","Proc. EMNLP",", 2383–2392."),
("Segura, S., Fraser, G., Sanchez, A. B., & Ruiz-Cortés, A. (2016). A survey on metamorphic testing. ","IEEE TSE",", 42(9), 805–824."),
("Tenney, I., Das, D., & Pavlick, E. (2019). BERT rediscovers the classical NLP pipeline. ","Proc. ACL",".")]
text(s,0.8,1.45,11.7,5.0,[(a,dict(t=b,italic=True),c) for a,b,c in refs],size=15)
text(s,0.8,6.45,11.7,0.4,"Tool: github.com/marcotcr/checklist",size=14,color=BLUE)
text(s,0.8,6.85,11.7,0.4,"AI-generated content (Claude). Review before use.",size=11,color=GRAY,italic=True)

for i,s in enumerate(slides,1):
    s.notes_slide.notes_text_frame.text = notes.get(i,"")
prs.save(sys.argv[2]); print("slides",len(slides),"notes",sorted(notes))
