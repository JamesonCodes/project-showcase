"""Render with Python 3 and Pillow. Use --preview for a contact sheet."""
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
import sys

from PIL import Image, ImageColor, ImageDraw, ImageFont

OUT = Path(__file__).with_name("sales-email-stages.gif")
W, H, S = 1080, 464, 2
BG, PANEL, TRACK = "#171717", "#262626", "#555555"
WHITE, SOFT, CORAL = "#faf9f8", "#c1bfbd", "#ff637d"
# Duration in seconds, including time to read the completed scene.
SCENES = [
    (5, "One email, two jobs", "A customer writes to the sales team in Front."),
    (6, "Who should handle it?", "The decision model checks whether the email needs a person."),
    (8, "One agent, two tools", "The Reply Agent brings both results into one draft."),
    (5, "The rep has the final say", "Both jobs qualify for drafting. The rep reviews the reply."),
    (7, "Two ways to learn", "Even a reply sent unchanged can leave a deal stalled."),
    (7, "The next quote", "Did similar deals turn into orders more often with an upsell?"),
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


def card(x, y, width, name, detail, accent=False):
    panel(x, y, width, 102)
    text(x, y-17, name, 26, WHITE, True)
    text(x, y+18, detail, 22, CORAL if accent else SOFT)


def inbox(t):
    panel(540, 259, 950, 158)
    # Underline each job in the customer's own words.
    words = ["“Could you ", "update the artwork", " and ", "send me pricing", "?”"]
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
        ("Design request", "Submit the brief", "Brief submitted"),
        ("Quote Agent", "Price the quote", "Quote ready"),
    ]):
        y = 202+124*j
        p = t-.45-3*j
        # A single curved connection carries the call out and the result back.
        curve = [(378+321*k/60, 264+(2*j-1)*(19+43*ease(k/60))) for k in range(61)]
        returning = p >= 1.45
        path(curve[::-1] if returning else curve, (p-1.45 if returning else p)/1.1)
        card(874, y, 312, tool, result if returning else action, returning)


def scene(i, t):
    if i == 0:
        inbox(t)
    elif i == 1:
        card(181, 260, 254, "Front", "New email")
        handoff(321, 260, 381, (t-.5)/1.1)
        card(540, 260, 290, "Router", "Checks the thread")
        handoff(699, 260, 759, (t-2.25)/1.15)
        card(899, 260, 254, "Reply Agent", "Can take this one", t>=3.4)
    elif i == 2:
        tools(t)
    elif i == 3:
        panel(355, 260, 598, 170)
        text(92, 212, "Draft in Front", 21, SOFT, True, "lm")
        text(92, 256, "“I’ve requested the artwork update.", 27, anchor="lm")
        text(92, 296, "Here’s your quote for review.”", 27, anchor="lm")
        handoff(670, 260, 753, (t-1)/1.2)
        card(897, 260, 254, "Sales rep", "Reply sent" if t>=3.25 else "Review and edit", t>=3.25)
    elif i == 4:
        for j, (question, action) in enumerate([
            ("What did the rep edit?", "Improve future drafts"),
            ("Did the customer order?", "Score the sales play"),
        ]):
            y = 205+110*j
            text(77, y, question, 27, anchor="lm")
            handoff(454, y, 597, (t-.75-2.5*j)/1.3)
            panel(813, y, 394, 86)
            text(813, y, action, 26, WHITE, True)
    else:
        card(183, 219, 280, "Work ledger", "Compare outcomes")
        handoff(335, 219, 377, (t-.25)/.95)
        card(540, 219, 300, "Suggested play", "Show next price break", t>=1.2)
        handoff(703, 219, 745, (t-1.65)/.95)
        card(897, 219, 280, "Sales rep", "Choose a play")
        loop = [(897, 284)]
        for x, start in [(841, 0), (239, pi/2)]:
            if start:
                loop.extend((841-602*k/100, 340) for k in range(1, 100))
            loop.extend((x+56*cos(start+k*pi/32), 284+56*sin(start+k*pi/32))
                        for k in range(1 if not start else 0, 17))
        path(loop, (t-3)/2.2)
        text(540, 305, "Record the play and what happened next", 22, SOFT)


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
    text(W-54, 58, "Target architecture", 21, SOFT, anchor="rm")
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
