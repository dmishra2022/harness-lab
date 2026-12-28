"""Regenerate every article image:  python3 media/make_images.py  (needs Pillow)"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent
INK, PAPER, WHITE = "#14213d", "#f7f3ea", "#ffffff"
ORANGE, GREEN, RED, BLUE, GREY = "#f77f00", "#2a9d62", "#d1495b", "#3a6ea5", "#6b7280"

def font(size, bold=False):
    names = ["Poppins-Bold.ttf" if bold else "Poppins-Regular.ttf",
             "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default(size)

def canvas(bg=PAPER, title=None):
    im = Image.new("RGB", (1600, 900), bg)
    d = ImageDraw.Draw(im)
    if title:
        d.text((80, 50), title, font=font(46, True), fill=INK)
    return im, d

def box(d, xy, title, sub="", color=BLUE, fill=WHITE):
    x1, y1, x2, y2 = xy
    d.rounded_rectangle(xy, 22, fill=fill, outline=color, width=5)
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    d.text((cx, cy - (22 if sub else 0)), title, font=font(32, True), fill=INK, anchor="mm")
    if sub:
        d.multiline_text((cx, cy + 32), sub, font=font(23), fill=GREY, anchor="mm", align="center")

def arrow(d, a, b, color=INK, label=""):
    import math
    d.line([a, b], fill=color, width=5)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    d.polygon([b] + [(b[0] - 22 * math.cos(ang + s), b[1] - 22 * math.sin(ang + s)) for s in (0.45, -0.45)], fill=color)
    if label:
        d.text(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 24), label, font=font(22), fill=color, anchor="mm")

def thumb(name, lines, accent_line, chips):
    im, d = canvas(INK)
    y = 150
    for i, line in enumerate(lines):
        d.text((100, y), line, font=font(104, True), fill=ORANGE if i == accent_line else WHITE)
        y += 150
    x = 100
    for text, color in chips:
        w = d.textlength(text, font=font(34, True))
        d.rounded_rectangle((x, 710, x + w + 60, 790), 40, fill=color)
        d.text((x + 30, 750), text, font=font(34, True), fill=WHITE, anchor="lm")
        x += w + 90
    im.save(OUT / name)

thumb("thumb-1-harness.png", ["The model writes.", "The harness", "decides."], 2,
      [("9/15 passed", RED), ("fix", GREY), ("20/20 passed", GREEN)])
thumb("thumb-2-sql.png", ["200x faster.", "1,853 rows", "wrong."], 2,
      [("speed check: pass", GREEN), ("row check: FAIL", RED)])

im, d = canvas(title="Who does what")
box(d, (80, 330, 420, 570), "Model", "proposes one\naction at a time", ORANGE)
d.rounded_rectangle((560, 160, 1180, 800), 30, outline=INK, width=4)
d.text((870, 200), "HARNESS", font=font(34, True), fill=INK, anchor="mm")
for i, (t, s) in enumerate([("Loop", "step limit, stop rule"), ("Context", "map file, compaction"),
                            ("Permissions", "allowed tools and paths"), ("State", "checkpoints"), ("Verifier", "decides 'done'")]):
    box(d, (610, 240 + i * 108, 1130, 335 + i * 108), t, s, GREEN if t == "Verifier" else BLUE)
box(d, (1280, 240, 1530, 430), "Workspace", "a copy of\nthe code")
box(d, (1280, 540, 1530, 730), "Sandbox", "no network,\nlimited memory")
arrow(d, (420, 410), (560, 410), label="action"); arrow(d, (560, 500), (420, 500), label="result")
arrow(d, (1180, 335), (1280, 335)); arrow(d, (1180, 635), (1280, 635))
im.save(OUT / "diagram-architecture.png")

im, d = canvas(title="The agent loop")
box(d, (620, 160, 980, 310), "Decide", "model picks a tool", ORANGE)
box(d, (1100, 410, 1460, 560), "Check", "is it allowed?")
box(d, (620, 660, 980, 810), "Act", "harness runs it")
box(d, (140, 410, 500, 560), "Observe", "result or error")
arrow(d, (980, 260), (1220, 410)); arrow(d, (1220, 560), (980, 710))
arrow(d, (620, 710), (380, 560)); arrow(d, (380, 410), (620, 260))
d.text((800, 485), "stop only when\nthe verifier agrees", font=font(30, True), fill=GREEN, anchor="mm", align="center")
im.save(OUT / "diagram-loop.png")

im, d = canvas(title="Expected answers never enter the sandbox")
d.rounded_rectangle((80, 170, 720, 800), 30, outline=GREEN, width=5)
d.text((400, 215), "Host (trusted)", font=font(32, True), fill=GREEN, anchor="mm")
d.rounded_rectangle((980, 170, 1520, 800), 30, outline=RED, width=5)
d.text((1250, 215), "Sandbox (untrusted)", font=font(32, True), fill=RED, anchor="mm")
box(d, (140, 280, 660, 430), "Inputs + expected", "visible and hidden cases", GREEN)
box(d, (140, 580, 660, 730), "Judge", "compares, returns pass or fail", GREEN)
box(d, (1040, 420, 1460, 590), "Candidate code", "written by the model", RED)
arrow(d, (660, 355), (1040, 470), label="inputs only"); arrow(d, (1040, 545), (660, 655), label="outputs")
im.save(OUT / "diagram-verification.png")

im, d = canvas(title="One report, four queries (SQLite, median of 3, log scale)")
import math
rows = [("Original", 9655, GREY, "9.7 s"), ("Double join (wrong)", 50, RED, "50 ms, 1,853 rows wrong"),
        ("Rewrite", 20, GREEN, "20 ms, all rows match"), ("Original + 2 indexes", 8, GREEN, "8 ms, all rows match")]
for i, (label, ms, color, note) in enumerate(rows):
    y = 210 + i * 160
    d.text((80, y + 40), label, font=font(30, True), fill=INK, anchor="lm")
    w = 700 * math.log10(ms) / 4
    d.rounded_rectangle((470, y, 470 + w, y + 80), 14, fill=color)
    d.text((490 + w, y + 40), note, font=font(28), fill=INK, anchor="lm")
im.save(OUT / "chart-sql.png")
