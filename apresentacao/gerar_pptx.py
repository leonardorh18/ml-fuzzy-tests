#!/usr/bin/env python3
"""Gera slides_editavel.pptx (11 slides do projeto, texto editável) com as falas do roteiro nas notas.
Conteúdo gerado por IA (Claude). Requer python-pptx e a figura da Ablação 1 em PNG.

Uso (na raiz do repositório):
    pdftoppm -r 200 -png -singlefile paper/figures/grammar_coverage.pdf /tmp/cov
    python apresentacao/gerar_pptx.py apresentacao/roteiro_apresentacao_en.md apresentacao/slides_editavel.pptx /tmp/cov.png
As notas de cada slide vêm da seção "## Slide N" do roteiro (tabelas são omitidas nas notas).
"""
import re, sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

DARK=RGBColor(0x14,0x21,0x3D); LIGHT=RGBColor(0xF7,0xF6,0xF2); BLUE=RGBColor(0x25,0x60,0xB8)
ORANGE=RGBColor(0xC4,0x50,0x1E); GRAY=RGBColor(0x4A,0x51,0x60); WHITE=RGBColor(0xFF,0xFF,0xFF)
LINE=RGBColor(0xD8,0xD6,0xCD); HEAD="Arial"; BODY="Arial"

script = open(sys.argv[1], encoding="utf-8").read()
notes = {}
for m in re.finditer(r"^## Slide (\d+) — .*?\n(.*?)(?=^---|^## If someone)", script, re.S|re.M):
    t = m.group(2).strip()
    t = re.sub(r"\*\*(.*?)\*\*", r"\1", t); t = re.sub(r"\*\[(.*?)\]\*", r"[\1]", t); t = re.sub(r"\*(.*?)\*", r"\1", t)
    t = "\n".join(l for l in t.splitlines() if not l.lstrip().startswith("|")).strip()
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
    text(s,0.8,0.5,11.7,0.4,kicker,size=14,color=BLUE,bold=True,font="Courier New")
    text(s,0.8,0.85,11.7,1.0,title,size=size,font=HEAD,color=DARK,bold=True)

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
        paras.append(dict(t=it[0],size=22,font=HEAD,bold=True,color=DARK))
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
FIG=sys.argv[3]
WHITE2=RGBColor(0xC9,0xD3,0xE0)

# 1 cover
s=new(); bg(s,DARK)
text(s,0.9,1.3,11.5,0.4,"SOFTWARE TESTING · FINAL PROJECT",size=16,color=RGBColor(0x7F,0xA8,0xE8),bold=True,font="Courier New")
text(s,0.9,1.8,11.5,2.4,"Grammar-Based Fuzzing and Differential Testing of Small Hugging Face Chat Models",size=42,color=WHITE,bold=True)
text(s,0.9,4.35,11.5,0.5,"What it finds, and where its oracles fail",size=24,color=WHITE2)
text(s,0.9,5.1,11.5,0.5,"Leonardo · Eduarda · Luis · Valeria",size=20,color=WHITE,bold=True)
text(s,0.9,6.7,11.5,0.4,"AI-generated content (Claude). Review before use.",size=12,color=RGBColor(0x9A,0xA8,0xBB),italic=True)

# 2 target
s=new(); header(s,"1 · TARGET SOFTWARE AND PROBLEM","Chat models are components, but hard to test")
cards(s,[("They rarely crash","A crash oracle, the engine of most fuzzers, reveals almost nothing."),("Input is natural language","No parser whose structure a fuzzer could exploit."),("No single right answer","The test-oracle problem at its most acute.")],y=2.1,h=2.6)
text(s,0.8,5.0,11.7,1.2,[(dict(t="Systems under test: ",bold=True),"three small open chat models from the Hugging Face Hub — Qwen2.5-0.5B-Instruct, SmolLM2-360M-Instruct, TinyLlama-1.1B-Chat — run locally with ",dict(t="transformers",font="Courier New"),".")],size=19)
source(s,"The hosted HF API client is implemented but was not used (no access token).")

# 3 rqs
s=new(); header(s,"2 · RESEARCH QUESTIONS AND MOTIVATION","Is grammar fuzzing + differential testing effective — and what limits it?",size=28)
rq=[("RQ1 · Effectiveness","How many failures, of which kinds, and at what cost?",BLUE),("RQ2 · Oracles","What do differential and metamorphic oracles add beyond a known answer?",BLUE),("RQ3 · Guidance","Does coverage-guided expansion beat random expansion?",ORANGE),("RQ4 · Oracle reliability","How often do the automatic oracles misjudge a reply?",ORANGE)]
for i,(a,b,c) in enumerate(rq):
    x=0.8+(i%2)*5.99; y=2.0+(i//2)*1.55; box(s,x,y,5.74,1.35); box(s,x,y,0.09,1.35,fill=c,line=None)
    text(s,x+0.35,y+0.15,5.2,1.1,[(dict(t=a,size=21,bold=True),),(dict(t=b,size=16,color=GRAY),)])
callout(s,(dict(t="Motivation: ",bold=True),"existing LLM fuzzers target jailbreaks, and metamorphic frameworks compare a model only with itself. Nobody measured how often these oracles are right."),y=5.3,h=1.25)

# 4 techniques
s=new(); header(s,"3 · TECHNIQUES","Four ideas, one test case")
items=[("Grammar-based fuzzing","A grammar writes the question","“What is 2 plus 88?”"),
("Coverage guidance","Prefer wordings not used yet","“How much is…” → next: “What is…”"),
("Differential testing","Same question, 3 models","30 · 90 · 106"),
("Metamorphic testing","Same model, 3 wordings","100 · 30 · 200")]
w=2.7; gap=0.31
for i,(a_,b_,c_) in enumerate(items):
    x=0.8+i*(w+gap); box(s,x,2.05,w,3.0); box(s,x,2.05,w,0.09,fill=BLUE,line=None)
    text(s,x+0.25,2.3,w-0.45,0.8,a_,size=19,bold=True)
    text(s,x+0.25,3.05,w-0.45,0.7,b_,size=15,color=GRAY)
    if i==2:
        text(s,x+0.25,3.85,w-0.45,1.1,[("30 · ",dict(t="90",color=RGBColor(0x1B,0x8A,0x5A)),dict(t=" · 106"))],size=24,bold=True,color=ORANGE,anchor=MSO_ANCHOR.MIDDLE)
    else:
        big = c_.startswith("100")
        text(s,x+0.25,3.85,w-0.45,1.1,c_,size=24 if big else 19,bold=big,color=ORANGE if big else BLUE,anchor=MSO_ANCHOR.MIDDLE)
callout(s,(dict(t="Our addition — ground truth: ",bold=True),"we generate the question, so we know the answer is ",dict(t="90",bold=True,color=RGBColor(0xF2,0xA0,0x6E)),", and can tell who is wrong."),y=5.3,h=1.1)
source(s,"Example: one real case from the main campaign (group 0048). Precedents: LangFuzz, Fuzzing Book · 1-path coverage · Csmith, DeepXplore · CheckList.")

# 5 pipeline
s=new(); header(s,"4 · IMPLEMENTATION","chatfuzz: one test, step by step")
GREEN=RGBColor(0x1B,0x8A,0x5A)
steps=[("1 · Skeleton","The task and its random values, so we know the answer","add 2 and 88 → 90"),
("2 · Grammar","Templates with blanks that become a sentence","“What is _ plus _?”"),
("3 · Paraphrases","Other ways to ask the same question","“How much is 2 + 88?”"),
("4 · Models","Every wording goes to all 3 models","3 × 3 = 9 replies")]
for i,(a_,b_,c_) in enumerate(steps):
    x=0.8+i*3.0; box(s,x,1.9,2.6,1.75)
    text(s,x+0.18,1.98,2.3,1.6,[(dict(t=a_,size=17,bold=True),),(dict(t=b_,size=13,color=GRAY),),(dict(t=c_,size=14,color=BLUE,bold=True),)])
    if i<3:
        ar=s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,Inches(x+2.63),Inches(2.6),Inches(0.32),Inches(0.32)); ar.fill.solid(); ar.fill.fore_color.rgb=BLUE; ar.line.fill.background()
t=table(s,[["Expected: 90","“How much is 2 + 88?”","“What is 2 plus 88?”","“Please work out 2 + 88.”"],
["Qwen","100","30","200"],["SmolLM2","90","90","288"],["TinyLlama","116","106","116"]],[2.6,3.04,3.04,3.05],y=3.85,rowh=0.5,size=18)
for i in range(4):
    for j in range(4):
        c=t.cell(i,j); r=c.text_frame.paragraphs[0].runs[0]; c.text_frame.paragraphs[0].alignment=PP_ALIGN.CENTER
        if i==0: r.font.size=Pt(16)
        elif j>0:
            ok=r.text=="90"; r.font.bold=True; r.font.color.rgb=GREEN if ok else ORANGE
text(s,0.8,6.0,11.7,0.6,[("A reply is a sentence; we keep only the number: “The numeric result of 2 + 88 is 116.” → ",dict(t="116",bold=True))],size=15,color=GRAY)
source(s,"Real replies from the main campaign (group 0048) · same prompt → same reply (greedy, 256 tokens) · errors kept as data · 19 unit tests")

# 6 design
s=new(); header(s,"4 · EXPERIMENTAL DESIGN","Four experiments on a normal CPU, no GPU")
exps=[("Main campaign","Ask the 3 models our questions","60 tasks → 170 questions → 510 answers","RQ1 · RQ2"),
("Ablation 1","Guidance on vs. off — no models","Count how much of the grammar gets used","RQ3"),
("Ablation 2","Guidance on vs. off — with 2 models","Count how many kinds of failure appear","RQ3"),
("Oracle validation","Check our oracles by hand","60 answers judged manually","RQ4")]
w=2.7; gap=0.31
for i,(a_,b_,c_,d_) in enumerate(exps):
    x=0.8+i*(w+gap); box(s,x,1.95,w,2.85); box(s,x,1.95,w,0.09,fill=BLUE,line=None)
    text(s,x+0.22,2.15,w-0.4,2.1,[(dict(t=a_,size=19,bold=True),),(dict(t=b_,size=15,color=GRAY),),(dict(t=c_,size=15,color=BLUE,bold=True),)])
    text(s,x+0.22,4.25,w-0.4,0.45,d_,size=16,bold=True,color=ORANGE)
box(s,0.8,5.05,11.73,1.5,fill=DARK,line=None)
gl=[("Ablation","turn one part off to see if it matters"),("b","chance of preferring a word not used yet: 0 = random, 0.8 = guided"),("Seed","starting point of the random draw; 30 seeds = 30 repetitions")]
for i,(a_,b_) in enumerate(gl):
    x=1.05+i*3.85
    text(s,x,5.25,3.6,1.2,[(dict(t=a_,size=18,bold=True,color=RGBColor(0xF2,0xA0,0x6E)),),(dict(t=b_,size=15,color=WHITE),)])
source(s,"Same question → same answer (pinned models, greedy decoding) · statistics: Wilson intervals, McNemar tests")

# 7 rq1
s=new(); header(s,"5 · RESULTS · RQ1 EFFECTIVENESS","Almost two in three replies failed")
text(s,0.8,2.0,4.0,1.3,"64.5%",size=72,bold=True,color=ORANGE)
text(s,0.8,3.35,3.9,1.2,"of 420 graded replies failed their ground-truth oracle (271 failures)",size=18,color=GRAY)
table(s,[["Pass rate (%)","Qwen","SmolLM2","TinyLlama"],["arith","33","27","10"],["count","37","30","30"],["reverse","0","3","0"],["json","100","100","0"],["echo","25","90","75"],["overall","40","47","19"]],[2.6,1.65,1.65,1.65],y=1.95,rowh=0.45,size=15)
sh=slides[-1].shapes[-1]; sh.left=Inches(5.0)
text(s,0.8,5.35,11.7,1.3,[("Reversal solved ",dict(t="1 time in 90",bold=True),". Six-digit operands: 9% correct vs. 44% for small ones. TinyLlama, the largest model, wraps JSON in prose. 25 of 150 model–task pairs answer some paraphrases right and others wrong. Cost: 54 CPU-minutes, ~5 failures per minute.")],size=16)

# 8 rq2
s=new(); header(s,"5 · RESULTS · RQ2 ORACLES WITHOUT GROUND TRUTH","Differential finds almost everything and decides almost nothing",size=28)
cs=[("Differential","98.8%","recall · 73.9% precision","Flags every model in a disagreement, including the right one.",BLUE,False),("Metamorphic","88.0%","precision · 79.5% recall","Misses models that are consistently wrong.",ORANGE,False),("Who was right?","58/111","disagreements where no model was correct","Only 1 prompt got the same wrong answer from all three.",RGBColor(0xF2,0xA0,0x6E),True)]
for i,(a,big,m,d,c,dark) in enumerate(cs):
    x=0.8+i*3.99
    box(s,x,2.1,3.74,4.2,fill=DARK if dark else WHITE,line=None if dark else LINE)
    if not dark: box(s,x,2.1,3.74,0.09,fill=c,line=None)
    fg=WHITE if dark else DARK
    text(s,x+0.3,2.35,3.2,3.8,[(dict(t=a,size=20,bold=True,color=fg),),(dict(t=big,size=48,bold=True,color=c),),(dict(t=m,size=15,color=WHITE2 if dark else GRAY),),(dict(t=d,size=15,color=WHITE2 if dark else GRAY),)])

# 9 rq3rq4
s=new(); header(s,"5 · RESULTS · RQ3 GUIDANCE AND RQ4 ORACLE RELIABILITY","Guidance covers the grammar; oracles agree 95% with manual judgment",size=26)
s.shapes.add_picture(FIG,Inches(0.8),Inches(2.05),width=Inches(7.3))
text(s,0.8,5.0,7.3,1.6,[(dict(t="guided",bold=True,color=BLUE),": 100% coverage in 27/30 seeds · ",dict(t="random",bold=True,color=ORANGE),": 4/30"),(dict(t="Grammar coverage over 120 prompts, mean of 30 seeds. With models: 18.7 vs. 17.0 distinct failure signatures, 30.3 vs. 30.0 failures (3 seeds).",size=14,color=GRAY),)],size=17)
box(s,8.5,2.05,4.03,4.5)
text(s,8.8,2.25,3.5,4.2,[(dict(t="Oracles vs. manual judgment",size=19,bold=True),),(dict(t="95%",size=54,bold=True,color=BLUE),),(dict(t="agreement on 60 replies (κ = 0.89)",size=15,color=GRAY),),(dict(t="All 3 errors: valid JSON wrapped in prose, rejected by the strict JSON oracle. A lenient oracle moves TinyLlama’s JSON score from ",size=14,color=GRAY),dict(t="0% to 83%",size=14,bold=True),dict(t=".",size=14,color=GRAY))])

# 10 failure
s=new(); bg(s,DARK)
text(s,0.8,0.5,11.7,0.4,"6 · A CONCRETE FAILURE",size=14,color=RGBColor(0x7F,0xA8,0xE8),bold=True,font="Courier New")
text(s,0.8,0.85,11.7,1.0,"Same task, three wordings, three answers",size=34,color=WHITE,bold=True)
t=table(s,[["Prompt to Qwen2.5-0.5B (expected: 3)","Answer"],["How many times does the letter ‘r’ appear in the word ‘strawberry’? Give only the numeric result.","3 · correct"],["In the word “strawberry”, how many ‘r’ characters are there? Give only the numeric result.","1 · wrong"],["Count the occurrences of the letter ‘r’ in ‘strawberry’. Give only the numeric result.","10 · wrong"]],[9.73,2.0],y=1.95,rowh=0.62,size=16,hl={(2,1),(3,1)})
for i in range(1,4): t.cell(i,0).text_frame.paragraphs[0].runs[0].font.bold=False
t.cell(1,1).text_frame.paragraphs[0].runs[0].font.color.rgb=RGBColor(0x1B,0x8A,0x5A); t.cell(1,1).text_frame.paragraphs[0].runs[0].font.bold=True
for i,(a,b) in enumerate([("Only the closing instruction changed","Counting ‘t’: “Give only the numeric result” → 1, “Answer with only the number” → 2."),("Asked to copy 👩‍💻🚀🇧🇷","Qwen returned a man technologist and appended an unrelated Chinese sentence.")]):
    x=0.8+i*5.99; box(s,x,4.85,5.74,1.6,fill=RGBColor(0x22,0x33,0x55),line=None)
    text(s,x+0.3,4.97,5.2,1.4,[(dict(t=a,size=19,bold=True,color=WHITE),),(dict(t=b,size=15,color=WHITE2),)])

# 11 conclusions
s=new(); header(s,"7 · CONCLUSIONS AND LIMITATIONS","Input generation was not the bottleneck — oracles were",size=30)
for i,(t_,ls,c) in enumerate([("Conclusions",["Failures in 64.5% of replies, in every model and category","Known answers turn differential and metamorphic signals into verdicts","Paraphrases expose answers that depend on wording","Coverage guidance covers the grammar, not more behaviors","Report results under a content and a format criterion"],BLUE),("Limitations",["Three small local models; hosted API not tested","Only tasks with a computable answer are checked","One seed in the main campaign; 3 in Ablation 2","Manual judgments AI-assisted, pending review","English, single-turn, templated prompts"],ORANGE)]):
    x=0.8+i*5.99; box(s,x,2.0,5.74,4.5); box(s,x,2.0,0.09,4.5,fill=c,line=None)
    text(s,x+0.35,2.2,5.2,4.2,[(dict(t=t_,size=22,bold=True,color=c),)]+[(dict(t="•  "+l,size=16),) for l in ls])
source(s,"AI-generated content (Claude). Code, data and paper: project repository.")

for i,s in enumerate(slides,1):
    s.notes_slide.notes_text_frame.text = notes.get(i,"")
prs.save(sys.argv[2]); print("slides",len(slides),"notes",sorted(notes))
