#!/usr/bin/env python3
"""card.py: draws the four cards of this folder from its own tables.

  python3 -I -B build/build_cards.py --out <folder>      (the one command; it calls draw_all below)

Reads data/input/days.tsv and data/input/blocks.tsv (record E's tables; every number is counted from them by build/days.py),
data/input/card.tsv (the cards' own sentences, with {count} slots), data/input/cut_rows.tsv and data/input/marks.tsv (the parts of
three page images shown as printed, and the Sent line marked on each) and pages/. Writes card_1_the_months.png,
card_2_the_election_weeks.png, card_3_the_headers_2020.png, card_4_the_header_2022.png, counts.tsv, elements.tsv, layout.tsv, cards.tsv.
Every word on a card is a cell of data/input/card.tsv with its slots filled from counts.tsv, or a fixed label of LABELS. The cuts are
the page images' own pixels, resized; the mark is a translucent highlight and an underline, every letter left as dark as printed.
Needs Python 3 with Pillow and numpy; fonts in build/fonts/."""
import csv, datetime as dt, os, re, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import days  # noqa: E402

# ======================= THE ONE TABLE: colours, type, fixed labels (LOOK.md, sections 2 and 3) =======================
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT, ACCENT_BG = (
    '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20', '#f8ece6')
HIGHLIGHT = (244, 208, 188)          # multiplied over the marked line: the letters stay as dark as printed
FONT_FILES = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650), 'N': ('newsreader', 700)}
W, MAXH, MARGIN = 3000, 3750, 135
# ROUND 2: the cut of card 4 is drawn at this share of the width it would fill, so that the card keeps at most 1.25 times its width
# after the round's added foot sentence and caption (its smallest x-height at 390 px stays over the 5 px floor; views/LINE_HEIGHTS.tsv)
CUT_SHRINK = {'C': 0.88}
BOTTOM = 80                         # ROUND 2: the space under the foot (round 1: 100)
SIZE = {'kicker': 70, 'headline': 116, 'sub': 72, 'label': 76, 'small': 70, 'panel': 70}
# the shades of a month's cell: ink laid over paper at these strengths, by the number of days with mail in the month
BINS = [(0, 0, 0.0, '0'), (1, 2, 0.22, '1 to 2'), (3, 5, 0.45, '3 to 5'), (6, 10, 0.70, '6 to 10'), (11, 31, 0.95, '11 or more')]
NAMES = {'Twitter': 'Twitter', 'Facebook or Meta': 'Facebook or Meta', 'Microsoft or LinkedIn': 'Microsoft or LinkedIn',
         'Google or YouTube': 'Google or YouTube'}
LABELS = {'n_of': ' / ', 'years': ['2020', '2021', '2022'], 'axis': ['Oct. 1', 'Oct. 15', 'Nov. 1', 'Nov. 15', 'Nov. 30']}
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


def md(iso):
    d = dt.date.fromisoformat(iso)
    return f'{MONTHS[d.month - 1]} {d.day}'


def mix(alpha):
    p, i = np.array([0xfa, 0xf9, 0xf5]), np.array([0x14, 0x14, 0x13])
    return tuple(int(round(v)) for v in p * (1 - alpha) + i * alpha)


# ======================= counts: every number on a card comes from here =======================
def make_counts():
    rows, blocks = tsv(here('data', 'input', 'days.tsv')), tsv(here('data', 'input', 'blocks.tsv'))
    C, S = days.counts(rows, blocks)
    out = [(k, str(v), 'days.tsv', '', why) for k, v, why in C]
    for k, v, why in C:
        if k.endswith(('_run_from', '_run_to', '_first', '_last')):
            out.append((k + '_text', md(v), 'days.tsv', '', f'{k} written as month and day'))
    return out, S


class Card:
    def __init__(self, n, name, height):
        self.n, self.name = n, name
        self.im = Image.new('RGB', (W, height), PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.elements, self.layout = [], []

    def text(self, xy, s, kind, size, fill, source, claims=''):
        f = font(kind, size)
        self.d.text(xy, s, font=f, fill=fill)
        x0, y0, x1, y1 = self.d.textbbox(xy, s, font=f)
        if x1 > W - MARGIN + 4:
            raise SystemExit(f'card {self.n}: text runs past the margin ({x1} px): {s}')
        self.elements.append([f'c{self.n}.e{len(self.elements) + 1}', self.n, self.name, s, claims, source, kind, size, x0, y0, x1, y1])
        return x1, y1

    def lines(self, s, kind, size, width):
        f = font(kind, size)
        line, out = '', []
        for w_ in s.split(' '):
            t = (line + ' ' + w_).strip()
            if self.d.textlength(t, font=f) <= width:
                line = t
            else:
                out.append(line); line = w_
        out.append(line)
        return out

    def wrap(self, x, y, s, kind, size, fill, width, lead, source, claims=''):
        for ln in self.lines(s, kind, size, width):
            self.text((x, y), ln, kind, size, fill, source, claims)
            y += int(size * lead)
        return y

    def rect(self, box, color, kind, detail=''):
        self.d.rectangle(box, fill=color)
        self.layout.append([self.n, kind] + [int(v) for v in box] + [color, detail])

    def dot(self, box, color, kind, detail='', outline=None):
        self.d.ellipse(box, fill=color, outline=outline, width=6 if outline else 0)
        self.layout.append([self.n, kind] + [int(v) for v in box] + [color if color else outline, detail])


def fill(template, counts, extra=None):
    d = {k: v for k, v, *_ in counts}
    d.update(extra or {})
    return re.sub(r'\{([^}]+)\}', lambda m: d[m.group(1)], template)


def slots(template):
    return ' '.join('C.' + k for k in re.findall(r'\{([^}]+)\}', template) if k != 'N')


def head(c, row, total):
    y = 110
    c.text((MARGIN, y), row['kicker'], 'b', SIZE['kicker'], MUTED, 'card.tsv:kicker')
    t = f"{c.n}{LABELS['n_of']}{total}"
    tw = c.d.textlength(t, font=font('b', SIZE['kicker']))
    c.text((W - MARGIN - tw, y), t, 'b', SIZE['kicker'], MUTED, 'label:n_of')
    y += 110
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    return y + 70


def headline(c, y, row, counts):
    y = c.wrap(MARGIN, y, fill(row['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08, 'card.tsv:headline',
               slots(row['headline']))
    if row['sub']:
        y = c.wrap(MARGIN, y + 34, row['sub'], 'r', SIZE['sub'], SECOND, W - 2 * MARGIN, 1.36, 'card.tsv:sub')
    y += 60
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 50
    c.text((MARGIN, y), row['panel'], 'b', SIZE['panel'], MUTED, 'card.tsv:panel')
    return y + 120


def foot(c, y, row):
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 36
    y = c.wrap(MARGIN, y, row['foot_principle'], 'b', SIZE['small'], SECOND, W - 2 * MARGIN, 1.32, 'card.tsv:foot_principle')
    y = c.wrap(MARGIN, y + 6, row['foot_source'], 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.32, 'card.tsv:foot_source')
    return y


def row_label(c, y, p, total_text, claims, accent=False):
    c.text((MARGIN, y), NAMES[p], 'x', SIZE['label'], ACCENT_TEXT if accent else INK, 'label:platform')
    tw = c.d.textlength(total_text, font=font('b', SIZE['label']))
    c.text((W - MARGIN - tw, y), total_text, 'b', SIZE['label'], ACCENT_TEXT if accent else INK, 'card.tsv:extra_3', claims)
    return y + 108


# ======================= card 1: the months =======================
def card1(row, S, counts, total, height):
    c = Card(1, 'card_1_the_months.png', height)
    y = head(c, row, total)
    y = headline(c, y, row, counts)
    months = list(days.months())
    gap = 6
    cw = (W - 2 * MARGIN - gap * (len(months) - 1)) / len(months)
    ex = lambda i: MARGIN + i * (cw + gap)
    ie = months.index((2020, 11))
    # election day: a line through the November 2020 column, its label above the rows
    lab = row['extra_1']
    lx = ex(ie) + cw / 2
    lw = c.d.textlength(lab, font=font('b', SIZE['small']))
    c.text((min(lx - lw / 2, W - MARGIN - lw), y), lab, 'b', SIZE['small'], ACCENT_TEXT, 'card.tsv:extra_1')
    y += 100
    top = y
    cell_h = 150
    for p in days.PLATFORMS:
        k = p.split(' ')[0].lower()
        n = len(S[p])
        y = row_label(c, y, p, fill(row['extra_3'], counts, {'N': str(n)}), f'C.{k}_days', accent=False)
        for i, (yy, mm) in enumerate(months):
            v = sum(d.year == yy and d.month == mm for d in S[p])
            b = next(b for b in BINS if b[0] <= v <= b[1])
            col = PANEL if v == 0 else '#%02x%02x%02x' % mix(b[2])
            c.rect((ex(i), y, ex(i) + cw, y + cell_h), col, 'cell', f'{p} {yy}-{mm:02d} {v} days')
        y += cell_h + 64
    c.rect((lx - 4, top - 12, lx + 4, y - 50), ACCENT, 'election_line', 'Nov. 3, 2020')
    # years under the strip
    y += 0
    for yr in LABELS['years']:
        i = months.index((int(yr), 1))
        c.rect((ex(i), y - 40, ex(i) + 4, y - 4), MUTED, 'tick', yr)
        c.text((ex(i) + 14, y - 30), yr, 'b', SIZE['small'], MUTED, 'label:years')
    y += 90
    # the key
    x = MARGIN
    x, _ = c.text((x, y), row['extra_2'], 'r', SIZE['small'], SECOND, 'card.tsv:extra_2')
    x += 40
    for lo, hi, a, t in BINS:
        col = PANEL if a == 0 else '#%02x%02x%02x' % mix(a)
        c.rect((x, y + 8, x + 70, y + 78), col, 'key', t)
        x, _ = c.text((x + 90, y), t, 'r', SIZE['small'], SECOND, 'label:bins')
        x += 50
    y += 150
    y = foot(c, y, row)
    return c, y + BOTTOM


# ======================= card 2: the election weeks =======================
def card2(row, S, counts, total, height):
    c = Card(2, 'card_2_the_election_weeks.png', height)
    y = head(c, row, total)
    y = headline(c, y, row, counts)
    d0, d1 = days.WEEKS
    n = (d1 - d0).days + 1
    pitch = (W - 2 * MARGIN) / n
    r = pitch * 0.36
    cx = lambda i: MARGIN + pitch * (i + 0.5)
    ie = (days.ELECTION - d0).days
    lab = row['extra_1']
    lw = c.d.textlength(lab, font=font('b', SIZE['small']))
    c.text((cx(ie) - lw / 2, y), lab, 'b', SIZE['small'], ACCENT_TEXT, 'card.tsv:extra_1')
    y += 100
    top = y
    C = {k: v for k, v, *_ in counts}
    gap = (0, 0)
    for p in days.PLATFORMS:
        k = p.split(' ')[0].lower()
        ds = set(S[p])
        nn = sum(d0 <= d <= d1 for d in ds)
        y = row_label(c, y, p, fill(row['extra_3'], counts, {'N': str(nn)}), f'C.{k}_weeks C.weeks_len', accent=(k == 'twitter'))
        run = set()
        if k == 'twitter':
            a, b = dt.date.fromisoformat(C['twitter_run_from']), dt.date.fromisoformat(C['twitter_run_to'])
            run = {a + dt.timedelta(i) for i in range((b - a).days + 1)}
        yc = y + 2 * r
        for i in range(n):
            d = d0 + dt.timedelta(i)
            box = (cx(i) - r, yc - r, cx(i) + r, yc + r)
            if d in ds:
                c.dot(box, ACCENT if d in run else INK, 'day', f'{p} {d} mail')
            else:
                c.dot(box, None, 'day_none', f'{p} {d} none', outline=HAIR)
        y = int(round(yc + r))
        if k == 'twitter':
            a, b = dt.date.fromisoformat(C['twitter_run_from']), dt.date.fromisoformat(C['twitter_run_to'])
            ia, ib = (a - d0).days, (b - d0).days
            y += 24
            c.rect((cx(ia) - r, y, cx(ib) + r, y + 6), ACCENT, 'run_bracket', f'{a}..{b}')
            c.rect((cx(ia) - r, y - 20, cx(ia) - r + 6, y + 6), ACCENT, 'run_bracket', '')
            c.rect((cx(ib) + r - 6, y - 20, cx(ib) + r, y + 6), ACCENT, 'run_bracket', '')
            t = fill(row['extra_2'], counts)
            tw = c.d.textlength(t, font=font('b', SIZE['small']))
            _, gap_bottom = c.text((min(cx(ia) - r, W - MARGIN - tw), y + 20), t, 'b', SIZE['small'], ACCENT_TEXT, 'card.tsv:extra_2',
                                   slots(row['extra_2']))
            gap = (y - 8, gap_bottom + 16)       # the election line leaves the run's label clear
            y += 110
        y += 70
    c.rect((cx(ie) - 3, top - 12, cx(ie) + 3, gap[0]), ACCENT, 'election_line', 'Nov. 3, 2020')
    c.rect((cx(ie) - 3, gap[1], cx(ie) + 3, y - 50), ACCENT, 'election_line', 'Nov. 3, 2020')
    for t in LABELS['axis']:
        mon, dd = t.split(' ')
        d = dt.date(2020, 10 if mon == 'Oct.' else 11, int(dd))
        i = (d - d0).days
        c.rect((cx(i) - 2, y - 40, cx(i) + 2, y - 4), MUTED, 'tick', t)
        tw = c.d.textlength(t, font=font('b', SIZE['small']))
        c.text((max(MARGIN, min(cx(i) - tw / 2, W - MARGIN - tw)), y - 10), t, 'b', SIZE['small'], MUTED, 'label:axis')
    y += 140
    y = foot(c, y, row)
    return c, y + BOTTOM


# ======================= card 3: three headers =======================
_pages = {}


def page_image(rel):
    if rel not in _pages:
        _pages[rel] = Image.open(here(rel)).convert('RGB')
    return _pages[rel]


def put_cut(c, y, cut, strips, marks, label, i):
    """One cut: its strips (rows of cut_rows.tsv, each a box of the page image) stacked in order, each at its indent (page pixels),
    the marks multiplied over the strips they fall in and underlined. A cut of more than one strip re-breaks the page's lines to fit
    the card at a legible size; the strips are the page's own pixels, cut between words."""
    STRIP_GAP = 14
    strips = sorted(strips, key=lambda r: int(r['strip']))
    parts, boxes, yy = [], [], 0
    for r in strips:
        x0, y0, x1, y1, ind = (int(r[k]) for k in ('x0', 'y0', 'x1', 'y1', 'indent'))
        im = page_image(r['page_image']).crop((x0, y0, x1, y1)).copy()
        a = np.asarray(im).astype(np.float32)
        for m in marks:
            mx0, my0, mx1, my1 = (int(m[k]) for k in ('x0', 'y0', 'x1', 'y1'))
            if my0 < y0 or my1 > y1 or mx1 <= x0 or mx0 >= x1:
                continue
            bx0, by0, bx1, by1 = max(0, mx0 - x0 - 6), max(0, my0 - y0 - 6), min(x1 - x0, mx1 - x0 + 6), min(y1 - y0, my1 - y0 + 6)
            a[by0:by1, bx0:bx1] *= np.array(HIGHLIGHT, np.float32) / 255.0
            boxes.append((ind + bx0, yy + by0, ind + bx1, yy + by1))
        parts.append((Image.fromarray(a.clip(0, 255).astype(np.uint8)), ind, yy))
        yy += (y1 - y0) + (STRIP_GAP if len(strips) > 1 else 0)
    if len(strips) > 1:
        yy -= STRIP_GAP
    wpx = max(p.width + ind for p, ind, _ in parts)
    px = np.concatenate([np.asarray(p).reshape(-1, 3) for p, _, _ in parts]).astype(int)
    light = px[px.sum(1) >= np.percentile(px.sum(1), 60)]          # the paper between the letters, not the blanking bars
    ground = tuple(int(v) for v in np.median(light, axis=0))
    im = Image.new('RGB', (wpx, yy), ground)
    for p, ind, top in parts:
        im.paste(p, (ind, top))
    width = W - 2 * MARGIN - 56
    s = min(3.3, width / im.width) * CUT_SHRINK.get(cut, 1.0)
    im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    pad = 28
    c.rect((MARGIN, y, MARGIN + im2.width + 2 * pad, y + im2.height + 2 * pad), PANEL, 'mat', f'cut {cut}')
    c.im.paste(im2, (MARGIN + pad, y + pad))
    c.layout.append([c.n, 'cut', MARGIN + pad, y + pad, MARGIN + pad + im2.width, y + pad + im2.height, '',
                     f"cut {cut}: " + '; '.join(f"{r['page_image']} {r['x0']},{r['y0']},{r['x1']},{r['y1']} at {r['indent']}" for r in strips)
                     + f'; scale {s:.3f}'])
    for bx0, by0, bx1, by1 in boxes:
        ux0, ux1, uy = MARGIN + pad + bx0 * s, MARGIN + pad + bx1 * s, y + pad + by1 * s
        c.rect((ux0, uy, ux1, uy + 5), ACCENT, 'underline', f'cut {cut}')
        c.layout.append([c.n, 'highlight', int(ux0), int(y + pad + by0 * s), int(ux1), int(uy), '#f4d0bc', f'cut {cut}, multiplied'])
    y += im2.height + 2 * pad
    y = c.wrap(MARGIN, y + 20, label, 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.3, f'card.tsv:cut_label_{i}')
    return y + 54


def card3(row, S, counts, total, height, n=3, name='card_3_the_headers_2020.png', cuts='AB'):
    c = Card(n, name, height)
    y = head(c, row, total)
    y = headline(c, y, row, counts) - 20
    rows = tsv(here('data', 'input', 'cut_rows.tsv'))
    marks = tsv(here('data', 'input', 'marks.tsv'))
    for i, cut in enumerate(cuts, 1):
        y = put_cut(c, y, cut, [r for r in rows if r['cut'] == cut], [m for m in marks if m['cut'] == cut], row[f'cut_label_{i}'], i)
    y = foot(c, y, row)
    return c, y + BOTTOM


def card4(row, S, counts, total, height):
    return card3(row, S, counts, total, height, 4, 'card_4_the_header_2022.png', 'C')


def write_tsv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(header) + '\n')
        for r in rows:
            f.write('\t'.join(str(v) for v in r) + '\n')


def draw_all(out):
    rows = {r['card']: r for r in tsv(here('data', 'input', 'card.tsv'))}
    counts, S = make_counts()
    cards = []
    for n, fn in (('1', card1), ('2', card2), ('3', card3), ('4', card4)):
        _, h = fn(rows[n], S, counts, 4, MAXH + 2000)      # a dry pass measures the height
        c, h2 = fn(rows[n], S, counts, 4, h)
        assert h2 == h
        if h > MAXH:
            raise SystemExit(f'card {n} is {h} px high: over {MAXH}')
        c.im.save(os.path.join(out, c.name), optimize=False, compress_level=6)
        cards.append(c)
    write_tsv(os.path.join(out, 'counts.tsv'), ['count', 'value', 'file', 'page', 'rests_on'], counts)
    write_tsv(os.path.join(out, 'elements.tsv'), ['element', 'card', 'picture', 'text', 'claims', 'source', 'font', 'size', 'x0', 'y0', 'x1', 'y1'],
              [e for c in cards for e in c.elements])
    write_tsv(os.path.join(out, 'layout.tsv'), ['card', 'kind', 'x0', 'y0', 'x1', 'y1', 'color', 'detail'], [l for c in cards for l in c.layout])
    write_tsv(os.path.join(out, 'cards.tsv'), ['card', 'picture', 'width', 'height'], [[c.n, c.name, c.im.width, c.im.height] for c in cards])
    return 0
