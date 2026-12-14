"""Render docs/demo.gif (~20 s) and docs/demo.png from a REAL captured run (docs/demo-output.txt, docs/demo-progress.txt).
Nothing is invented: the text is exactly what `actionwaste vuejs/core --days 30 --max-runs 100` printed."""
import textwrap
from PIL import Image, ImageDraw, ImageFont

COLS, FS, PAD = 104, 16, 18
font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", FS)
bold = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", FS)
CW = int(font.getlength("M")); LH = FS + 7
BG, FG, DIM, GREEN, CYAN, YEL, WHITE = "#0d1117", "#c9d1d9", "#8b949e", "#7ee787", "#79c0ff", "#e3b341", "#f0f6fc"

out = open("docs/demo-output.txt", encoding="utf-8").read().rstrip("\n").splitlines()
prog = [l for l in open("docs/demo-progress.txt", encoding="utf-8").read().splitlines() if l.strip()]
CMD = "actionwaste vuejs/core --days 30 --max-runs 100"
CAPTION = "Real output, vuejs/core, last 30 days. Not a criticism: the report notes this may be deliberate."

def wrap(line):
    return textwrap.wrap(line, COLS, subsequent_indent="      ", drop_whitespace=False) or [""]

def colour(line):
    s = line.lstrip()
    if line.startswith("note:"): return DIM
    if line.startswith(("Observed", "Est.")): return YEL
    if line[:2].strip().rstrip(".").isdigit(): return CYAN
    if s.startswith("fix:"): return GREEN
    if line.startswith("actionwaste:"): return WHITE
    if line.startswith("Costs are"): return DIM
    return FG

rows_out = [(l, colour(l)) for raw in out for l in wrap(raw)]
H = PAD * 2 + LH * (2 + len(prog) + len(rows_out) + 3)
W = PAD * 2 + CW * COLS

def frame(lines, cursor=True, caption=False):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.ellipse((PAD, 8, PAD + 9, 17), fill="#ff5f56"); d.ellipse((PAD + 16, 8, PAD + 25, 17), fill="#ffbd2e"); d.ellipse((PAD + 32, 8, PAD + 41, 17), fill="#27c93f")
    y = PAD + 12
    for text, col in lines:
        if text.startswith("$ "):
            d.text((PAD, y), "$ ", font=bold, fill=GREEN); d.text((PAD + 2 * CW, y), text[2:], font=font, fill=WHITE)
        else:
            d.text((PAD, y), text, font=font, fill=col)
        y += LH
    if cursor:
        last = lines[-1][0] if lines else ""
        d.rectangle((PAD + CW * len(last), y - LH + 2, PAD + CW * (len(last) + 1) - 2, y - 4), fill=FG)
    if caption:
        d.text((PAD, H - PAD - LH + 4), CAPTION, font=font, fill=DIM)
    return im

frames, durs = [], []
def add(im, ms): frames.append(im); durs.append(ms)

typed = []
add(frame([("$ ", FG)]), 700)
for i in range(3, len(CMD) + 3, 3):                                  # typing, ~2.4 s
    add(frame([("$ " + CMD[:i], FG)]), 90)
cmd_line = [("$ " + CMD, FG)]
add(frame(cmd_line), 400)
shown = list(cmd_line)
for p in prog:                                                      # progress on stderr, ~2.4 s
    shown = shown + [(p, DIM)]
    add(frame(shown), 550)
shown = shown + [("", FG)]
add(frame(shown), 500)
for t, c in rows_out:                                               # the report appears, ~9 s
    shown = shown + [(t, c)]
    add(frame(shown), 480 if t.strip() else 250)
shown = shown + [("", FG), ("$ ", FG)]
add(frame(shown, caption=True), 6500)                               # hold, ~6.5 s

frames[0].save("docs/demo.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True)
frames[-1].convert("RGB").save("docs/demo.png", optimize=True)
print(len(frames), "frames", sum(durs) / 1000, "s", W, "x", H)
