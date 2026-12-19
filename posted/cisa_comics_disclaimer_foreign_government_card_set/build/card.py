#!/usr/bin/env python3
"""card.py: draws the two cards of this folder from its own tables.

  python3 -I -B build/build_cards.py --out <folder>      (the one command; it calls draw_all below)

Reads data/input/crops.tsv (the two pages and the box of each disclaimer on its page image), data/input/lines.tsv (every printed
line of each disclaimer, word for word as read on the image), data/input/places.tsv (the places that name a foreign government or
a nation-state: the count), data/input/marks.tsv (the words marked on the cuts), data/input/swaps.tsv (the three places set side
by side) and data/input/card.tsv (the cards' own sentences, with {count} slots), and pages/.
Writes card_1_the_count.png, card_2_the_pages.png, counts.tsv, elements.tsv, layout.tsv, cards.tsv.

THE CUTS. Each printed line of a disclaimer is found on its page image (rows with ink); its words are found by the gaps between
them (for the italic page, on rows shifted by whole pixels to stand upright, and shifted back after). A line whose number of
words found differs from the number of words read on the image (lines.tsv) stops the build. The words are then set in new,
longer lines in their order, each word the page's own pixels, and the block is resized; nothing is retyped. Marks: a translucent
highlight multiplied over the words that differ (the letters stay as dark as printed) and an accent underline with its number
under each counted place. Needs Python 3 with Pillow and numpy; fonts in build/fonts/."""
import csv, os, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np

Image.MAX_IMAGE_PIXELS = None

# ======================= THE ONE TABLE: colours, type, fixed labels (LOOK.md, sections 2 and 3) =======================
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT, ACCENT_BG = (
    '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20', '#f8ece6')
HIGHLIGHT = (244, 208, 188)
FONT_FILES = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650), 'N': ('newsreader', 700)}
W, MAXH, MARGIN = 3000, int(os.environ.get("CARD_TRY_MAXH", 3750)), 135
SIZE = {'kicker': 70, 'headline': 108, 'sub': 72, 'label': 72, 'small': 70, 'quote': 72, 'big': 200, 'badge': 58}
LABELS = {'none': 'no place says "foreign" or "nation-state"', 'of': ' / '}
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def here(*p):
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *p)


def tsv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


_fonts = {}


def font(kind, size):
    k = (kind, size)
    if k not in _fonts:
        fam, wt = WEIGHTS[kind]
        f = ImageFont.truetype(here('build', 'fonts', FONT_FILES[fam]), size)
        vals = []
        for a in f.get_variation_axes():
            n = a['name'].decode() if isinstance(a['name'], bytes) else a['name']
            vals.append(wt if n == 'Weight' else max(a['minimum'], min(a['maximum'], size / 4 if fam == 'newsreader' else 32)))
        f.set_variation_by_axes(vals)
        _fonts[k] = f
    return _fonts[k]


def curly(s):
    """straight quotation marks in the tables, typographic on the card"""
    s = re.sub(r'(^|[\s(])"', '\\1\u201c', s)
    s = s.replace('"', '\u201d')
    return s.replace("'", '\u2019')


# ======================= the cuts: lines and words found on the page images =======================
def _ink(a, kind):
    return a > 128 if kind == 'light' else a < 110


def _shift_rows(m, k, back=False, fill=0):
    """shift each row of m left (or right, back=True) by round(k*(rows-1-r)) whole pixels; nothing resampled"""
    h, w = m.shape[:2]
    pad = int(round(k * (h - 1)))
    out = np.full((h, w + pad) + m.shape[2:], fill, dtype=m.dtype)
    for r in range(h):
        off = int(round(k * (h - 1 - r)))
        if back:
            out[r, off:off + w] = m[r]
        else:
            out[r, pad - off:pad - off + w] = m[r]
    return out


def find_words(crop, lines_read):
    """returns (strip height, baseline offset, list of lines: (top of strip on the page, [ (x0, x1) of each word in the upright
    strip ]), the page's RGB array, the measured median gap between words)"""
    img = Image.open(here(crop['page_image'])).convert('RGB')
    x0, y0, x1, y1 = (int(crop[k]) for k in ('x0', 'y0', 'x1', 'y1'))
    rgb = np.asarray(img)[y0:y1, x0:x1]
    a = rgb.astype(int).mean(2)
    ink = _ink(a, crop['ink'])
    p = ink.sum(1)
    bands, s = [], None
    for y in range(len(p) + 1):
        on = y < len(p) and p[y] > 2
        if on and s is None:
            s = y
        if not on and s is not None:
            if y - s > 8:
                seg = p[s:y]
                strong = np.flatnonzero(seg >= 0.45 * seg.max())
                bands.append((s, y, s + strong[-1] + 1))      # top, bottom, baseline
            s = None
    if len(bands) != len(lines_read):
        raise SystemExit(f'cut {crop["crop"]}: {len(bands)} printed lines found, {len(lines_read)} read')
    asc = max(b[2] - b[0] for b in bands) + 2
    desc = max(b[1] - b[2] for b in bands) + 2
    H = asc + desc
    k = float(crop['slant'])
    gap = int(crop['word_gap'])
    out, gaps = [], []
    for (t, b, base), words_read in zip(bands, lines_read):
        top = base - asc
        strip = ink[max(0, top):top + H]
        if top < 0:
            strip = np.vstack([np.zeros((-top, strip.shape[1]), bool), strip])
        up = _shift_rows(strip, k)
        xs = np.flatnonzero(up.sum(0) > 0)
        words, ws, last = [], xs[0], xs[0]
        for x in xs[1:]:
            if x - last > gap:
                words.append((ws, last + 1))
                gaps.append(x - last - 1)
                ws = x
            last = x
        words.append((ws, last + 1))
        n = len(words_read.split())
        if len(words) != n:
            raise SystemExit(f'cut {crop["crop"]}, line at page row {y0 + top}: {len(words)} words found, {n} read')
        out.append((top, words))
    return H, asc, out, rgb, int(np.percentile(gaps, 25))


def compose(crop, lines_read, out_width):
    """sets the words in new lines of out_width pixels (after resizing); returns the picture and the box of every word
    (line no. as in lines.tsv, word no. from 1) in the picture's coordinates"""
    H, asc, lines, rgb, gap = find_words(crop, [r['words_as_read_on_the_image'] for r in lines_read])
    k, scale = float(crop['slant']), float(crop['scale'])
    fill = 0 if crop['ink'] == 'light' else 255
    pad = int(round(k * (H - 1)))
    src_w = int(out_width / scale) - pad
    pitch = max(H + 2, int(crop['out_pitch_src']))
    heading = int(crop['heading_lines'])
    # the words in reading order, each an upright cut of the page's own pixels
    words = []
    for li, ((top, ws), row) in enumerate(zip(lines, lines_read)):
        strip = rgb[max(0, top):top + H]
        if top < 0:
            strip = np.vstack([np.full((-top,) + strip.shape[1:], fill, strip.dtype), strip])
        up = _shift_rows(strip, k, fill=fill)
        for wi, (a, b) in enumerate(ws):
            words.append((int(row['line']), wi + 1, up[:, a:b], li < heading))
    out_lines, cur, x = [], [], 0
    prev_head = None
    for ln, wn, im, head in words:
        w = im.shape[1]
        brk = cur and (x + gap + w > src_w or head != prev_head)
        if brk:
            out_lines.append(cur)
            cur, x = [], 0
        cur.append((ln, wn, im, x))
        x += w + gap
        prev_head = head
    if cur:
        out_lines.append(cur)
    canvas = np.full((pitch * len(out_lines), src_w + pad, 3), fill, np.uint8)
    boxes = {}
    for i, ol in enumerate(out_lines):
        row = np.full((H, src_w, 3), fill, np.uint8)
        for ln, wn, im, x in ol:
            row[:, x:x + im.shape[1]] = im
            boxes[(ln, wn)] = (x * scale, (i * pitch) * scale, (x + im.shape[1] + pad) * scale, (i * pitch + H) * scale, i)
        back = _shift_rows(row, k, back=True, fill=fill)
        canvas[i * pitch:i * pitch + H] = back[:, :src_w + pad]
    pic = Image.fromarray(canvas).resize((round(canvas.shape[1] * scale), round(canvas.shape[0] * scale)), Image.LANCZOS)
    return pic, boxes, len(out_lines)


# ======================= counts: every number on a card comes from here =======================
RULE = re.compile(r'\bforeign\b|\bnation-state\b', re.I)     # the count's rule: a place that says "foreign" or "nation-state"


def rule_count(lines, v):
    """the count made by the rule from the words read on the image (lines.tsv), not from places.tsv"""
    text = ' '.join(r['words_as_read_on_the_image'] for r in lines if r['crop'] == v)
    return len(RULE.findall(text))


def make_counts(places, crops, lines):
    C = []
    for v in ('A', 'B'):
        n_rows = sum(p['version'] == v for p in places)
        if rule_count(lines, v) != n_rows:
            raise SystemExit(f'text {v}: the rule finds {rule_count(lines, v)} places, places.tsv lists {n_rows}')
    for v in ('A', 'B'):
        rows = [p for p in places if p['version'] == v]
        cr = [c for c in crops if c['crop'] == v][0]
        C.append((f'places_{v}', str(len(rows)), cr['file'], cr['page'],
                  f'rows of places.tsv with version {v}' + (': ' + '; '.join(r['words_of_the_place'] for r in rows) if rows else
                                                             ' (none: no word "foreign" or "nation-state" in the text)')))
    C.append(('date_A', 'July 4, 2022', 'DHS_Part_43_pp_19070-19523.pdf', '453', 'the page prints "Sent: Mon 7/4/2022 3:58:45 PM (UTC)"'))
    return C


# ======================= drawing helpers =======================
class Card:
    def __init__(self, no, total):
        self.no, self.total = no, total
        self.im = Image.new('RGB', (W, 6000), PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.y = MARGIN
        self.elements, self.layout = [], []

    def note(self, name, text, box, source=''):
        self.elements.append((self.no, name, text, source))
        self.layout.append((self.no, name) + tuple(int(round(v)) for v in box))

    def wrap(self, text, f, width):
        out, line = [], ''
        for w in text.split(' '):
            t = (line + ' ' + w).strip()
            if self.d.textlength(t, font=f) <= width or not line:
                line = t
            else:
                out.append(line)
                line = w
        out.append(line)
        return out

    def text(self, name, text, kind, size, color, x=MARGIN, width=W - 2 * MARGIN, lead=1.28, gap_after=0):
        f = font(kind, size)
        lines = self.wrap(text, f, width)
        y0 = self.y
        for ln in lines:
            self.d.text((x, self.y), ln, font=f, fill=color)
            self.y += int(size * lead)
        self.note(name, text, (x, y0, x + width, self.y))
        self.y += gap_after
        return lines

    def rich(self, name, words, kind, size, x, width, y, lead=1.3):
        """words: list of (word, accent?) set ragged right; returns the bottom"""
        f, fa = font(kind, size), font('x', size)
        cx, cy = x, y
        for w, acc in words:
            ff = fa if acc else f
            wl = self.d.textlength(w, font=ff)
            if cx > x and cx + wl > x + width:
                cx, cy = x, cy + int(size * lead)
            self.d.text((cx, cy), w, font=ff, fill=ACCENT_TEXT if acc else INK)
            cx += wl + self.d.textlength(' ', font=f)
        bottom = cy + int(size * lead)
        self.note(name, ' '.join(w for w, _ in words), (x, y, x + width, bottom))
        return bottom

    def kicker(self, text):
        f = font('b', SIZE['kicker'])
        self.d.text((MARGIN, self.y), text, font=f, fill=MUTED)
        n = f'{self.no}{LABELS["of"]}{self.total}'
        self.d.text((W - MARGIN - self.d.textlength(n, font=f), self.y), n, font=f, fill=MUTED)
        self.note('kicker', text + '  ' + n, (MARGIN, self.y, W - MARGIN, self.y + SIZE['kicker']))
        self.y += int(SIZE['kicker'] * 1.5)
        self.d.rectangle((MARGIN, self.y, W - MARGIN, self.y + 3), fill=HAIR)
        self.y += 60

    def hair(self, gap=50):
        self.y += gap
        self.d.rectangle((MARGIN, self.y, W - MARGIN, self.y + 3), fill=HAIR)
        self.y += gap

    def badge(self, x, y, n, d=86):
        self.d.ellipse((x, y, x + d, y + d), fill=ACCENT)
        f = font('x', SIZE['badge'])
        t = str(n)
        tw = self.d.textlength(t, font=f)
        self.d.text((x + (d - tw) / 2, y + d / 2), t, font=f, fill='#ffffff', anchor='lm')

    def foot(self, principle, source):
        self.y += 30
        self.d.rectangle((MARGIN, self.y, W - MARGIN, self.y + 3), fill=HAIR)
        self.y += 45
        self.text('foot_principle', principle, 'b', SIZE['small'], SECOND, lead=1.25, gap_after=10)
        self.text('foot_source', source, 'r', SIZE['small'], MUTED, lead=1.25)

    def finish(self):
        h = self.y + MARGIN
        if h > MAXH:
            raise SystemExit(f'card {self.no} is {h} px high, more than {MAXH}')
        return self.im.crop((0, 0, W, h))


def fill_slots(s, counts):
    vals = {k: v for k, v, *_ in counts}
    return re.sub(r'\{(\w+)\}', lambda m: vals[m.group(1)], s)


def diff_words(a, b):
    bw = set(b.split())
    return [(w, w not in bw) for w in a.split()]


# ======================= the cards =======================
def card_1(t, counts, places, swaps):
    c = Card(1, 2)
    c.kicker(t['kicker'])
    c.text('headline', curly(fill_slots(t['headline'], counts)), 'h', SIZE['headline'], INK, lead=1.12, gap_after=25)
    c.text('sub', curly(fill_slots(t['sub'], counts)), 'r', SIZE['sub'], SECOND, lead=1.3, gap_after=10)
    c.hair(45)
    c.text('panel_1', curly(t['panel_1']), 'b', SIZE['kicker'], MUTED, gap_after=40)
    vals = {k: v for k, v, *_ in counts}
    LW = 860                                   # the left column: which text, and its number
    for v in ('A', 'B'):
        y0 = c.y
        c.text('label_' + v, curly(fill_slots(t['label_' + v], counts)), 'b', SIZE['label'], INK, width=LW - 60, lead=1.25)
        f = font('N', SIZE['big'])
        c.d.text((MARGIN, c.y + 10), vals['places_' + v], font=f, fill=ACCENT if v == 'A' else INK)
        c.note('big_' + v, vals['places_' + v], (MARGIN, c.y, MARGIN + 200, c.y + SIZE['big']), 'count:places_' + v)
        left_bottom = c.y + SIZE['big'] + 20
        x = MARGIN + LW
        y = y0
        rows = [p for p in places if p['version'] == v]
        for p in rows:
            c.d.rectangle((x, y + 4, x + 86, y + 90), fill=ACCENT)
            fx = font('x', SIZE['badge'])
            n = p['place']
            c.d.text((x + 43 - c.d.textlength(n, font=fx) / 2, y + 47), n, font=fx, fill='#ffffff', anchor='lm')
            c.note('mark_' + v + n, n, (x, y + 4, x + 86, y + 90))
            yb = c.rich('mark_words_' + v + n, diff_words(curly('"' + p['words_of_the_place'] + '"'), ''), 'r', SIZE['quote'],
                        x + 120, W - MARGIN - x - 120, y + 8)
            y = max(yb, y + 96) + 16
        if not rows:
            c.d.rectangle((x, y + 4, x + 86, y + 90), outline=MUTED, width=5)
            c.note('mark_none_' + v, '', (x, y + 4, x + 86, y + 90))
            c.y = y + 8
            c.text('none_' + v, curly(LABELS['none']), 'r', SIZE['quote'], MUTED, x=x + 120, width=W - MARGIN - x - 120)
            y = c.y + 16
        c.y = max(left_bottom, y)
        if v == 'A':
            c.hair(30)
    c.hair(40)
    c.text('panel_2', t['panel_2'], 'b', SIZE['kicker'], MUTED, gap_after=35)
    colw = (W - 2 * MARGIN - 80) // 2
    xa, xb = MARGIN, MARGIN + colw + 80
    f = font('b', SIZE['small'])
    ha, hb = curly(fill_slots(t['label_A'], counts)), curly(fill_slots(t['label_B'], counts))
    c.d.text((xa, c.y), ha, font=f, fill=SECOND)
    c.d.text((xb, c.y), hb, font=f, fill=SECOND)
    c.note('column_A', ha, (xa, c.y, xa + colw, c.y + 70))
    c.note('column_B', hb, (xb, c.y, xb + colw, c.y + 70))
    c.y += 100
    for s in swaps:
        ya = c.rich('swap_A' + s['row'], diff_words(curly('"' + s['in_A'] + '"'), curly('"' + s['in_B'] + '"')), 'r', SIZE['quote'], xa, colw, c.y)
        yb = c.rich('swap_B' + s['row'], diff_words(curly('"' + s['in_B'] + '"'), curly('"' + s['in_A'] + '"')), 'r', SIZE['quote'], xb, colw, c.y)
        c.y = max(ya, yb)
        if s is not swaps[-1]:
            c.y += 18
            c.d.rectangle((MARGIN, c.y, W - MARGIN, c.y + 3), fill=HAIR)
            c.y += 30
    c.foot(curly(fill_slots(t['foot_principle'], counts)), t['foot_source'])
    return c


def card_2(t, counts, crops, lines, marks):
    c = Card(2, 2)
    c.kicker(t['kicker'])
    c.text('headline', curly(fill_slots(t['headline'], counts)), 'h', SIZE['headline'], INK, lead=1.12, gap_after=20)
    GUT = 120                                   # the gutter for the numbers
    for v in ('A', 'B'):
        c.hair(24)
        c.text('label_' + v, curly(fill_slots(t['label_' + v], counts)), 'r', SIZE['small'], SECOND, lead=1.25, gap_after=22)
        cr = [x for x in crops if x['crop'] == v][0]
        pic, boxes, nlines = compose(cr, [r for r in lines if r['crop'] == v], W - 2 * MARGIN - GUT)
        arr = np.asarray(pic).astype(int)
        under = []
        for m in (m for m in marks if m['crop'] == v):
            for wn in range(int(m['word_from']), int(m['word_to']) + 1):
                x0, y0, x1, y1, ol = boxes[(int(m['line']), wn)]
                x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
                if m['kind'] == 'differs':
                    arr[y0:y1, x0:x1] = arr[y0:y1, x0:x1] * np.array(HIGHLIGHT) // 255
                under.append((m, wn, x0, y1, x1, ol))
        pic = Image.fromarray(arr.astype(np.uint8))
        X, Y = MARGIN + GUT, c.y
        c.im.paste(pic, (X, Y))
        c.layout.append((2, 'cut_' + v, X, Y, X + pic.width, Y + pic.height))
        c.elements.append((2, 'cut_' + v, f'{cr["file"]}, file page {cr["page"]}: the disclaimer, cut from the page image; {nlines} printed lines set', 'cut'))
        first = {}                               # place -> (output line, top of the line) of its first word
        for m, wn, x0, y1, x1, ol in under:
            if m['kind'] == 'place':
                c.d.rectangle((X + x0, Y + y1 - 2, X + x1, Y + y1 + 7), fill=ACCENT)
                first.setdefault(m['place'], (ol, boxes[(int(m['line']), wn)][1]))
        per_line = {}
        for p, (ol, top) in first.items():
            per_line.setdefault(ol, []).append((p, top))
        for ol, ps in per_line.items():
            d = 80 if len(ps) == 1 else 54
            for j, (p, top) in enumerate(sorted(ps)):
                bx, by = MARGIN + j * (d + 6), Y + int(top) + 4
                c.badge(bx, by, p, d=d)
                c.note('number_' + p, p, (bx, by, bx + d, by + d))
        c.y = Y + pic.height
    c.foot(t['foot_principle'], t['foot_source'])
    return c


def draw_all(out):
    crops, lines = tsv(here('data', 'input', 'crops.tsv')), tsv(here('data', 'input', 'lines.tsv'))
    places, marks = tsv(here('data', 'input', 'places.tsv')), tsv(here('data', 'input', 'marks.tsv'))
    swaps, cards = tsv(here('data', 'input', 'swaps.tsv')), tsv(here('data', 'input', 'card.tsv'))
    counts = make_counts(places, crops, lines)
    made = [('card_1_the_count.png', card_1(cards[0], counts, places, swaps)),
            ('card_2_the_pages.png', card_2(cards[1], counts, crops, lines, marks))]
    with open(os.path.join(out, 'counts.tsv'), 'w', encoding='utf-8') as f:
        f.write('count\tvalue\tfile\tpage\trests_on\n')
        for r in counts:
            f.write('\t'.join(r) + '\n')
    el, la, cd = [], [], []
    for name, c in made:
        im = c.finish()
        im.save(os.path.join(out, name), optimize=False)
        el += c.elements
        la += c.layout
        cd.append((str(c.no), name, str(im.width), str(im.height), f'{im.height / im.width:.4f}'))
    with open(os.path.join(out, 'elements.tsv'), 'w', encoding='utf-8') as f:
        f.write('card\telement\ttext\tsource\n')
        for r in el:
            f.write(f'{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\n')
    with open(os.path.join(out, 'layout.tsv'), 'w', encoding='utf-8') as f:
        f.write('card\telement\tx0\ty0\tx1\ty1\n')
        for r in la:
            f.write('\t'.join(str(v) for v in r) + '\n')
    with open(os.path.join(out, 'cards.tsv'), 'w', encoding='utf-8') as f:
        f.write('card\tpicture\twidth\theight\theight_over_width\n')
        for r in cd:
            f.write('\t'.join(r) + '\n')
