"""Render with Python 3 and Pillow (pip install Pillow). Pass --preview for a contact sheet."""
from pathlib import Path
from functools import lru_cache
import math
import sys
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).with_suffix(".gif")
W, H, S = 1080, 464, 2
BG, PANEL, EDGE = "#0c1624", "#142337", "#324560"
WHITE, DIM = "#f1f6ff", "#b0c2d9"
MINT, BLUE, GOLD = "#65ebcd", "#b6a5ff", "#ffcb82"
STAGES = ["Receive", "Decide", "Execute", "Review", "Learn", "Repeat"]
TIMES = [0, 3, 6.5, 11.5, 15, 20, 24]
HEADINGS = ["One email, two jobs", "Who should handle it?", "One agent calls two tools",
            "The rep reviews one draft", "Two ways to learn", "The next quote request"]
SUBTITLES = ["The pipeline adds thread and customer context to the email from Front.",
             "The decision model checks for work that needs a person.",
             "The Reply Agent keeps both jobs in the same thread.",
             "If both jobs qualify, the rep can edit and send the draft.",
             "An unchanged draft can still lead to a stalled deal.",
             "Did similar deals reach an order more often with or without an upsell?"]


@lru_cache(None)
def font(size, bold):
    family = "Arial Bold" if bold else "Arial"
    fallback = "DejaVuSans-Bold" if bold else "DejaVuSans"
    for name in [f"/System/Library/Fonts/Supplemental/{family}.ttf", fallback + ".ttf"]:
        try:
            return ImageFont.truetype(name, size*S)
        except OSError:
            pass
    raise OSError("Install Arial or DejaVu Sans")


def xy(*coords):
    return tuple(round(n*S) for n in coords)


def label(x, y, string, size=22, color=WHITE, bold=False, anchor="mm"):
    draw.text(xy(x, y), string, font=font(size, bold), fill=color, anchor=anchor)


def box(x, y, w, h, fill=PANEL, edge=EDGE, r=16):
    draw.rounded_rectangle(xy(x, y, x+w, y+h), r*S, fill, edge, 2*S)


def dot(x, y, r, color):
    draw.ellipse(xy(x-r, y-r, x+r, y+r), color)


def line(points, color, width=2):
    draw.line([xy(*p) for p in points], color, width*S, joint="curve")


def icon(x, y, kind, c):
    def stroke(*points):
        line([(x+a, y+b) for a, b in points], c, 3)
    if kind == "mail":
        box(x-19, y-14, 38, 28, None, c, 5)
        stroke((-18,-10), (0,3), (18,-10))
    elif kind == "agent":
        for a, b in [(-15,10), (0,-14), (15,10)]:
            stroke((0,2), (a,b))
            dot(x+a, y+b, 5, c)
        dot(x,y+2,5,c)
    elif kind == "rep":
        dot(x,y-8,9,c)
        dot(x,y-8,6,PANEL)
        stroke((-16,16), (-15,11), (-10,6), (10,6), (15,11), (16,16))
    elif kind == "art":
        stroke((-16,16), (-13,4), (7,-16), (16,-7), (-4,13), (-16,16))
        stroke((2,-11), (11,-2))
    elif kind == "send":
        stroke((-18,-2), (18,-16), (6,17), (-2,4), (-18,-2))
        stroke((-2,4), (17,-15))
    elif kind == "chart":
        stroke((-17,15), (-17,-15))
        stroke((-17,15), (17,15))
        stroke((-11,6), (-3,-3), (4,1), (17,-13))
    elif kind == "check":
        stroke((-16,0), (-5,11), (16,-12))
    else:
        box(x-14,y-18,28,36,None,c,4)
        for i in [-8,0,8]:
            stroke((-7,i), (4 if i == 8 else 7,i))


def card(x, y, w, title, detail, kind, color=MINT, active=True):
    box(x,y-45,w,90,PANEL,color if active else EDGE)
    icon(x+38,y,kind,color if active else DIM)
    label(x+74,y-14,title,23,WHITE,True,"lm")
    label(x+74,y+15,detail,20,DIM,False,"lm")


def wire(points, t, c=MINT):
    """Move a pulse along the complete path, including bends."""
    lengths = [math.dist(a,b) for a,b in zip(points,points[1:])]
    line(points, c if t >= 1 else EDGE, 2)
    x,y = points[-1]
    dx,dy = ((a-b)/lengths[-1] for a,b in zip(points[-1],points[-2]))
    line([(x-9*dx+6*dy,y-9*dy-6*dx),(x,y),(x-9*dx-6*dy,y-9*dy+6*dx)], c if t >= 1 else DIM)
    if not 0 <= t < 1:
        return
    remaining = sum(lengths) * (1-math.cos(t*math.pi))/2
    for ((a,b),(u,v)),length in zip(zip(points,points[1:]), lengths):
        if remaining <= length:
            px,py = a+(u-a)*remaining/length,b+(v-b)*remaining/length
            dot(px,py,10,PANEL)
            dot(px,py,6,c)
            return
        remaining -= length


def scene(i,t):
    if i == 0:
        box(75,154,930,176,PANEL,EDGE,22)
        icon(127,195,"mail",MINT)
        label(170,195,"Customer  /  Front inbox",21,MINT,True,"lm")
        label(115,249,"“Could you update the artwork and send me pricing?”",31,WHITE,True,"lm")
        for j,(x,word,c) in enumerate([(115,"01   Update artwork",BLUE),(390,"02   Prepare quote",GOLD)]):
            progress = min(1,max(0,(t-.45-j*.5)*3))
            if progress:
                box(x,285,242*progress,34,c,None,9)
                if progress == 1:
                    label(x+121,302,word,19,BG,True)
    elif i == 1:
        wire([(306,240),(395,240)],t/.7)
        wire([(683,240),(731,240),(731,180),(781,180)],(t-1.3)/.8)
        wire([(683,240),(731,240),(731,300),(781,300)],-1)
        card(44,240,262,"Email","Thread + account","mail")
        card(398,240,282,"Router","Needs a person?","agent",MINT,t>=.7)
        card(784,180,252,"Reply Agent","No, proceed","agent",MINT,t>=2.1)
        card(784,300,252,"Sales rep","Yes, hand off","rep",MINT,False)
    elif i == 2:
        card(58,240,304,"Reply Agent","Reads the thread","agent")
        for j,(y,c,title,detail,kind) in enumerate([
            (181,BLUE,"Design request","Submit revision brief","art"),
            (299,GOLD,"Quote Agent","Build a priced quote","doc")]):
            p = t-j*1.55
            wire([(365,y+35*(1-2*j)),(424,y+35*(1-2*j)),(424,y-17),(669,y-17)],p/.65,c)
            wire([(669,y+17),(454,y+17),(454,y+51*(1-2*j)),(365,y+51*(1-2*j))],(p-1)/.75,c)
            label(555,y,["Request filed","Quote ready"][j] if p>=1 else ["Artwork","Pricing"][j],19,c,True)
            card(672,y,350,title,detail,kind,c,p>=.65)
        if t>=3.4:
            label(210,316,"Both results in one draft",20,MINT,True)
    elif i == 3:
        box(44,157,562,169,PANEL,BLUE)
        label(75,192,"Reply Agent  /  Draft in Front",21,BLUE,True,"lm")
        label(75,239,"“I’ve requested the artwork update.",26,WHITE,False,"lm")
        label(75,278,"Here’s your quote for review.”",26,WHITE,False,"lm")
        wire([(609,240),(713,240)],t/.85,BLUE)
        sent = t>=2.35
        card(716,240,320,"Sales rep","Reply sent" if sent else "Review and edit","send" if sent else "rep",MINT,t>=.85)
    elif i == 4:
        for j,(y,c,left,right) in enumerate([
            (180,BLUE,("Draft feedback","What did the rep edit?","art"),("Improve drafts","Update prompts and tests","doc")),
            (298,GOLD,("Quote outcome","Did the customer order?","check"),("Score the approach","Track progress and timing","chart"))]):
            card(45,y,373,*left,c)
            wire([(421,y),(622,y)],(t-.4-j*1.65)/1.1,c)
            card(625,y,410,*right,c,t>=1.5+j*1.65)
    else:
        wire([(335,221),(394,221)],t/.65,GOLD)
        wire([(689,221),(748,221)],(t-1)/.65,MINT)
        card(34,221,298,"Work ledger","Compare outcomes","chart",GOLD)
        card(397,221,289,"Suggest a play","Show next price break","doc",GOLD,t>=.65)
        card(751,221,295,"Sales rep","Choose what to do","rep",MINT,t>=1.65)
        wire([(900,267),(900,319),(183,319),(183,269)],(t-1.9)/1.55,GOLD)
        label(540,294,"Record the play and what happened next",21,GOLD,True)


def frame(sec):
    global draw
    i = max(k for k,start in enumerate(TIMES) if start <= sec)
    t = sec-TIMES[i]
    img = Image.new("RGB",(W*S,H*S),BG)
    draw = ImageDraw.Draw(img)
    for x in range(18,W,24):
        for y in range(128,361,24):
            dot(x,y,1,"#203145")
    label(44,48,HEADINGS[i],36,WHITE,True,"lm")
    label(44,93,SUBTITLES[i],24,DIM,False,"lm")
    box(787,26,249,42,"#113334",None,21)
    dot(810,47,5,MINT)
    label(925,47,"Target architecture",21,MINT,True)
    scene(i,t)
    for j,name in enumerate(STAGES):
        x = 44+167*j
        line([(x,385),(x+156,385)],MINT if j<i else EDGE,4)
        if j==i:
            line([(x,385),(x+156*t/(TIMES[i+1]-TIMES[i]),385)],MINT,4)
        label(x,421,f"{j+1:02}",17,MINT if i==j else DIM,True,"lm")
        label(x+32,421,name,22,WHITE if i==j else DIM,True,"lm")
    return img.resize((W,H),Image.Resampling.LANCZOS)


if __name__ == "__main__":
    sheet = Image.new("RGB",(W*2,H*3))
    for j,end in enumerate(TIMES[1:]):
        sheet.paste(frame(end-.35),((j%2)*W,(j//2)*H))
    if "--preview" in sys.argv:
        sheet.resize((1440,928)).save("preview.png")
    else:
        palette = sheet.quantize(192)
        frames = (frame(n/12.5).quantize(palette=palette,dither=Image.Dither.NONE)
                  for n in range(300))
        next(frames).save(OUT,save_all=True,append_images=frames,duration=80,loop=0,
                          disposal=1,optimize=False)
