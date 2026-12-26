"""Render with Python 3 and Pillow. Use --preview for a contact sheet."""
from functools import lru_cache
from math import cos, pi
from pathlib import Path
import sys

from PIL import Image, ImageColor, ImageDraw, ImageFont

OUT = Path(__file__).with_name("sales-email-quote-loop-v2.gif")
W, H, S = 1080, 464, 2
BG, PANEL, TRACK = "#171717", "#262626", "#555555"
WHITE, SOFT, CORAL = "#faf9f8", "#c1bfbd", "#ff637d"
# Duration in seconds, including time to read the completed scene.
SCENES = [
    (5, "One email, two jobs", "A customer writes to the sales team in Front."),
    (6, "Who should handle it?", "The router uses a decision model to check who should act."),
    (11, "One agent, the right tools", "The Reply Agent identifies each job and calls the tools it needs."),
    (8, "The rep reviews the quote", "The draft shows how ordering more could lower the price per pair."),
    (9, "What happened next?", "The customer replies, “Let’s go with 250 pairs.”"),
    (10, "The next similar quote", "The ledger compares this quote with similar quotes at the same stage."),
]


@lru_cache(None)
def font(size, bold):
    try:
        return ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", size*S,
                                  index=2 if bold else 5)
    except OSError:
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        return ImageFont.truetype(name, size*S)


def xy(*coords):
    return tuple(round(n*S) for n in coords)


def text(x, y, words, size=24, color=WHITE, bold=False, anchor="mm"):
    draw.text(xy(x, y), words, font=font(size, bold), fill=color, anchor=anchor)


def panel(x, y, width, height, color=PANEL, radius=26):
    draw.rounded_rectangle(xy(x-width/2, y-height/2, x+width/2, y+height/2),
                           radius*S, color)


def dot(x, y, r, color):
    draw.ellipse(xy(x-r, y-r, x+r, y+r), color)


def line(points, color, width=2):
    draw.line([xy(*p) for p in points], color, width*S, joint="curve")


def ease(t):
    return (1-cos(pi*min(1, max(0, t))))/2


def path(points, t):
    """Trace the current handoff, then leave a quiet arrow."""
    line(points, TRACK)
    x, y = points[-1]
    a, b = points[-2]
    length = ((x-a)**2 + (y-b)**2)**.5
    dx, dy = (x-a)/length, (y-b)/length
    line([(x-9*dx+6*dy, y-9*dy-6*dx), (x, y),
          (x-9*dx-6*dy, y-9*dy+6*dx)], SOFT)
    if 0 <= t < 1:
        pos = ease(t)*(len(points)-1)
        k = min(int(pos), len(points)-2)
        x, y = points[k]
        u, v = points[k+1]
        dot(x+(u-x)*(pos-k), y+(v-y)*(pos-k), 7, CORAL)


def handoff(x, y, end, t):
    path([(x, y), (end, y)], t)


def card(x, y, width, name, detail, accent=False, height=102):
    panel(x, y, width, height)
    text(x, y-17, name, 26, WHITE, True)
    text(x, y+18, detail, 22, CORAL if accent else SOFT)


def inbox(t):
    panel(540, 259, 950, 158)
    # Underline each job in the customer's own words.
    words = ["“Could you ", "update the artwork", " and ", "quote 200 pairs", "?”"]
    face = font(32, False)
    x = 540-face.getlength("".join(words))/(2*S)
    for index, word in enumerate(words):
        width = face.getlength(word)/S
        text(x, 255, word, 32, anchor="lm")
        if index in (1, 3):
            fraction = ease((t-index*.8)/.75)
            if fraction:
                line([(x, 285), (x+width*fraction, 285)], CORAL, 3)
        x += width


def tools(t):
    card(210, 264, 300, "Reply Agent", "Reads the thread")
    for j, (tool, action, result) in enumerate([
        ("Portal+ via MCP", "Look up project details", "Project details found"),
        ("Design request", "Submit revision brief", "Brief submitted"),
        ("Quote Agent", "Prepare pricing", "Quote ready"),
    ]):
        y = 264+86*(j-1)
        p = t-.45-3*j
        # A single curved connection carries the call out and the result back.
        curve = [(378+321*k/60, 264+(j-1)*(28+58*ease(k/60))) for k in range(61)]
        returning = p >= 1.45
        path(curve[::-1] if returning else curve, (p-1.45 if returning else p)/1.1)
        card(874, y, 312, tool, result if returning else action, returning, height=76)


def scene(i, t):
    if i == 0:
        inbox(t)
    elif i == 1:
        card(196, 260, 286, "Action needed?", "Yes", t >= .65)
        handoff(350, 260, 390, (t-.75)/1.05)
        card(540, 260, 276, "Needs a person?", "No", t >= 1.8)
        handoff(690, 260, 730, (t-2.45)/1.05)
        card(884, 260, 286, "Reply Agent", "Reads the thread", t >= 3.5)
    elif i == 2:
        tools(t)
    elif i == 3:
        panel(358, 262, 612, 202)
        text(84, 195, "Draft in Front", 21, SOFT, True, "lm")
        text(84, 239, "“I’ve requested the artwork update.", 26, anchor="lm")
        text(84, 278, "I’ve attached your quote for 200 pairs.", 26, anchor="lm")
        text(84, 317, "At 250 pairs, the price per pair drops.”", 26, anchor="lm")
        handoff(681, 262, 749, (t-3.1)/1.3)
        sent = t >= 5.2
        card(897, 262, 254, "Sales rep", "Sent as written" if sent else "Review and edit", sent)
    elif i == 4:
        for j, (event, signal, detail) in enumerate([
            ("Rep sent the draft as written", "Improve future drafts", "Save as an example for review"),
            ("Customer ordered 250 pairs", "Sales work ledger", "Record the price break and order"),
        ]):
            y = 201+123*j
            text(54, y, event, 26, anchor="lm")
            handoff(450, y, 565, (t-.85-3.1*j)/1.4)
            card(803, y, 448, signal, detail, t >= 2.25+3.1*j)
    else:
        card(250, 219, 392, "Similar quotes", "Price break shown or omitted")
        handoff(463, 219, 532, (t-1.2)/1.3)
        card(788, 219, 478, "Compare outcomes", "Which group had a higher order rate?")
        if t >= 3.4:
            text(540, 314, "If quotes showing the price break had a higher order rate…", 25, SOFT)
            text(540, 354, "Suggest the rep show the next price break.", 28, CORAL, True)


STAGES = ("Receive", "Decide", "Act", "Review", "Learn", "Recommend")


def stage_labels(current, t):
    face = font(24, True)
    widths = [face.getlength(name)/S for name in STAGES]
    gap = 52
    x = (W-sum(widths)-gap*(len(widths)-1))/2
    muted = ImageColor.getrgb("#a6a4a2")
    active = ImageColor.getrgb(CORAL)
    fade = 1 if current == 0 else ease(t/.35)
    for j, (name, width) in enumerate(zip(STAGES, widths)):
        weight = fade if j == current else 0
        if j == (current-1) % len(STAGES):
            weight = 1-fade
        color = tuple(round(a+(b-a)*weight) for a, b in zip(muted, active))
        text(x, 421, name, 24, color, True, "lm")
        x += width
        if j < len(STAGES)-1:
            dot(x+gap/2, 422, 2, TRACK)
            x += gap


def frame(i, t):
    global draw
    _, title, subtitle = SCENES[i]
    img = Image.new("RGB", (W*S, H*S), BG)
    draw = ImageDraw.Draw(img)
    text(54, 58, title, 42, WHITE, True, "lm")
    text(54, 111, subtitle, 25, SOFT, anchor="lm")
    text(W-54, 58, "Target architecture  ·  Synthetic example", 20, SOFT, anchor="rm")
    scene(i, t)
    stage_labels(i, t)
    return img.resize((W, H), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    sheet = Image.new("RGB", (W*2, H*3))
    for i, (seconds, _, _) in enumerate(SCENES):
        sheet.paste(frame(i, seconds-.1), ((i%2)*W, (i//2)*H))
    if "--preview" in sys.argv:
        sheet.resize((1440, 928)).save("preview.png")
    else:
        palette = sheet.quantize(192)
        fps = 20
        frames = (frame(i, n/fps).quantize(palette=palette, dither=Image.Dither.NONE)
                  for i, (seconds, _, _) in enumerate(SCENES)
                  for n in range(seconds*fps))
        next(frames).save(OUT, save_all=True, append_images=frames, duration=1000//fps,
                          loop=0, disposal=1, optimize=False)
