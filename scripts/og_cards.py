"""Draw a link-preview card (1200x630) for every post: the post's title on the site's dark,
gold-lined card. Run before `hugo` (the deploy workflow does this); cards go to static/og/,
which is not committed. layouts/partials/templates/_funcs/get-page-images.html picks them up.

Bengali needs real text shaping (conjuncts, vowel signs), so this uses Pillow with libraqm.
If raqm is missing, it prints a warning and draws nothing: posts then fall back to the
site-wide card instead of showing broken Bengali.

    python3 scripts/og_cards.py            # all posts
"""
import glob, json, os, re, sys, unicodedata

from PIL import Image, ImageDraw, ImageFont, features

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "scripts", "og-fonts")
OUT = os.path.join(ROOT, "static", "og")
W, H = 1200, 630
BG, GOLD, TXT, DIM = (38, 38, 40), (201, 168, 96), (232, 228, 218), (170, 166, 158)

if not features.check("raqm"):
    print("og_cards: Pillow has no raqm (text shaping); skipping cards, posts use the site card.")
    sys.exit(0)

from fontTools.ttLib import TTFont

BN_FONT = os.path.join(FONTS, "NotoSerifBengali.ttf")
LA_FONT = os.path.join(FONTS, "NotoSerif.ttf")
BN_CMAP = set(TTFont(BN_FONT).getBestCmap())
LA_CMAP = set(TTFont(LA_FONT).getBestCmap())
_fonts = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
        try:
            f.set_variation_by_axes([600, 100])  # weight, width
        except Exception:
            pass
        _fonts[key] = f
    return _fonts[key]


def is_bn(c):
    return "ঀ" <= c <= "৿" or c in "।॥‌‍"


def runs(text):
    """Split text into (string, fontpath) runs; neutral characters join the run they sit in."""
    out = []
    for c in text:
        o = ord(c)
        if is_bn(c):
            want = BN_FONT
        elif c.isalpha() and o in LA_CMAP:
            want = LA_FONT
        elif o in BN_CMAP or o in LA_CMAP:
            want = None  # neutral: space, digits, punctuation
        else:
            continue  # emoji and anything neither font has
        if out and (want is None or out[-1][1] in (None, want)):
            if out[-1][1] is None and want is not None:
                out[-1][1] = want
            out[-1][0] += c
        else:
            out.append([c, want])
    return [(s, f or BN_FONT) for s, f in out]


def width(text, size):
    return sum(font(f, size).getlength(s) for s, f in runs(text))


def wrap(text, size, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if width(trial, size) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_line(d, text, size, cx, y):
    x = cx - width(text, size) / 2
    for s, f in runs(text):
        fn = font(f, size)
        d.text((x, y), s, font=fn, fill=TXT, anchor="ls")
        x += fn.getlength(s)


def card(title, label, out):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for y in (60, H - 60):
        d.line([(0, y), (W, y)], fill=GOLD, width=3)
    d.rectangle([110, 120, W - 110, H - 120], outline=GOLD, width=2)

    # Title: largest size that fits in at most 3 lines inside the frame
    maxw = W - 2 * 170
    for size in (66, 60, 54, 48, 44, 40, 36):
        lines = wrap(title, size, maxw)
        if len(lines) <= 3 and all(width(l, size) <= maxw for l in lines):
            break
    else:
        lines = lines[:3]
        lines[-1] = lines[-1][: max(1, len(lines[-1]) - 2)] + "…"
    lh = size * 1.45
    block = lh * len(lines)
    top = (H / 2) - 28 - block / 2 + size
    for i, l in enumerate(lines):
        draw_line(d, l, size, W / 2, top + i * lh)

    # Bottom: section · year, then the site name
    small = ImageFont.truetype(os.path.join(FONTS, "Cinzel.ttf"), 22)
    d.text((W / 2, H - 150), label, font=small, fill=GOLD, anchor="ms")
    brand = ImageFont.truetype(os.path.join(FONTS, "GreatVibes-Regular.ttf"), 38)
    d.text((W / 2, H - 76), "Gopher's log", font=brand, fill=DIM, anchor="ms")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, optimize=True)


def front_matter(path):
    s = unicodedata.normalize("NFC", open(path, encoding="utf-8").read())
    if not s.startswith("---"):
        return None
    fm = s[3:].split("\n---", 1)[0]
    get = lambda k: (re.search(rf"^{k}:\s*(.*)$", fm, re.M) or [None, None])[1]
    return {"title": get("title"), "date": get("date"), "draft": get("draft")}


def main():
    n = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "content", "**", "*.md"), recursive=True)):
        rel = os.path.relpath(path, os.path.join(ROOT, "content"))
        if os.path.basename(path) == "_index.md" or os.sep not in rel:
            continue  # section pages and single pages (about, grep…) use the site card
        fm = front_matter(path)
        if not fm or not fm["title"] or (fm["draft"] or "").strip() == "true":
            continue
        try:
            title = json.loads(fm["title"])
        except Exception:
            title = fm["title"].strip("\"'")
        section = rel.split(os.sep)[0]
        year = (fm["date"] or "")[:4]
        label = f"{section} · {year}" if year else section
        base = os.path.splitext(os.path.basename(path))[0]
        card(title.strip(), label.upper(), os.path.join(OUT, section, base + ".png"))
        n += 1
    print(f"og_cards: {n} cards in static/og/")


if __name__ == "__main__":
    main()
