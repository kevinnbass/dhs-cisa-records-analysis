#!/usr/bin/env python3
"""card.py: draws the two cards of this folder from its own tables.

  python3 -I -B build/build_cards.py --out <folder>      (the one command; it calls draw_all below)

Reads data/input/scores.tsv (the two tables of the e-mail of May 23, 2022 as the page prints them: title, Virality,
Believability, PFI), data/input/card.tsv (the cards' own sentences, with {count} slots), data/input/cut_rows.tsv and
data/input/marks.tsv (a part of a page image shown as printed, with the cells marked on it), data/input/flow.tsv (parts of a
page whose printed lines are set again, piece after piece, to fit the card: every piece runs between two word gaps of the page)
and pages/. Writes card_1_the_score.png, card_2_the_page.png, counts.tsv, elements.tsv, layout.tsv, cards.tsv.
Every word on a card is a cell of data/input/card.tsv with its slots filled from counts.tsv, a cell of scores.tsv, or a fixed
label of LABELS. The cuts are the page images' own pixels, resized; the marks are a translucent highlight multiplied over them
and an underline, every letter left as dark as printed. Needs Python 3 with Pillow and numpy; fonts in build/fonts/."""
import csv, os, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# ======================= THE ONE TABLE: colours, type, fixed labels (LOOK.md, sections 2 and 3) =======================
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT, ACCENT_BG = (
    '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20', '#f8ece6')
HIGHLIGHT = (244, 208, 188)          # multiplied over the marked part: the letters stay as dark as printed
FONT_FILES = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650), 'N': ('newsreader', 700)}
W, MAXH, MARGIN = 3000, 3750, 135
SIZE = {'kicker': 70, 'headline': 104, 'sub': 70, 'label': 70, 'bar': 78, 'small': 64, 'panel': 66, 'title': 74}
LABELS = {'n_of': ' / '}
# Gaps, tightened in round 2 to make room for the foot and card 2's source line (type and the cuts' scales unchanged).
TOP, KICK_STEP, AFTER_HEAD, CUT_TITLE_STEP, LABEL_GAP, AFTER_SECTION, MAT_PAD, FOOT_GAP, BOTTOM = 80, 100, 56, 80, 10, 24, 20, 28, 50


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


def slug(s):
    return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')


# ======================= counts: every number on a card comes from here =======================
def make_counts(scores):
    """(key, value, file, page, rests_on). Each score is a cell of scores.tsv, as printed."""
    C = []
    for s in scores:
        for col in ('virality', 'believability', 'pfi'):
            C.append((f"{slug(s['table'])}_{slug(s['title'])}_{col}", s[col], s['file'], s['page'],
                      f"scores.tsv: table {s['table']}, row {s['row']} ({s['title']}), column {col}, as printed"))
    titles = []
    for s in scores:
        if s['title'] not in titles:
            titles.append(s['title'])
    tables = sorted({s['table'] for s in scores}, key=lambda t: min(int(s['row_on_page']) for s in scores if s['table'] == t))
    C.append(('titles', str(len(titles)), scores[0]['file'], scores[0]['page'], 'distinct titles of scores.tsv: ' + ', '.join(titles)))
    C.append(('tables', str(len(tables)), scores[0]['file'], scores[0]['page'], 'tables of scores.tsv: ' + ', '.join(tables)))
    for t in tables:
        rows = [s for s in scores if s['table'] == t]
        top = max(rows, key=lambda s: float(s['believability']))
        assert sum(float(s['believability']) == float(top['believability']) for s in rows) == 1
        C.append((f'{slug(t)}_highest_believability_title', top['title'], top['file'], top['page'],
                  f'the row of table {t} with the largest Believability (our reading of the printed numbers; the page shades that cell)'))
    return C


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
        self.elements.append([f'c{self.n}.e{len(self.elements) + 1}', self.n, self.name, s, claims, source, kind, size,
                              x0, y0, x1, y1])
        return x1, y1

    def lines(self, s, kind, size, width):
        f = font(kind, size)
        words, line, out = s.split(' '), '', []
        for w_ in words:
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


def fill(template, counts):
    d = {k: v for k, v, *_ in counts}
    return re.sub(r'\{([^}]+)\}', lambda m: d[m.group(1)], template)


def slots(template):
    return ' '.join('C.' + k for k in re.findall(r'\{([^}]+)\}', template))


def head(c, row, total):
    y = TOP
    kx1, _ = c.text((MARGIN, y), row['kicker'], 'b', SIZE['kicker'], MUTED, 'card.tsv:kicker')
    t = f"{c.n}{LABELS['n_of']}{total}"
    tw = c.d.textlength(t, font=font('b', SIZE['kicker']))
    if kx1 > W - MARGIN - tw - 60:
        raise SystemExit(f'card {c.n}: the kicker runs into the card number')
    c.text((W - MARGIN - tw, y), t, 'b', SIZE['kicker'], MUTED, 'label:n_of')
    y += KICK_STEP
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    return y + AFTER_HEAD


def foot(c, y, row):
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += FOOT_GAP
    if row['foot_principle']:
        y = c.wrap(MARGIN, y, row['foot_principle'], 'r', SIZE['small'], SECOND, W - 2 * MARGIN, 1.32, 'card.tsv:foot_principle') + 6
    y = c.wrap(MARGIN, y, row['foot_source'], 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.32, 'card.tsv:foot_source')
    return y


_pages = {}


def page_image(rel):
    if rel not in _pages:
        _pages[rel] = Image.open(here(rel)).convert('RGB')
    return _pages[rel]


def multiply(im):
    a = np.asarray(im).astype(np.float32) * (np.array(HIGHLIGHT, np.float32) / 255.0)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def cut_image(rows, marks):
    """Stacks the rows of one cut (page pixels), multiplies the highlight over each marked box.
    Returns the image and the boxes of the marks in its own coordinates."""
    parts, boxes, y = [], [], 0
    gap = 24
    for r in rows:
        x0, y0, x1, y1 = (int(r[k]) for k in ('x0', 'y0', 'x1', 'y1'))
        im = page_image(r['page_image']).crop((x0, y0, x1, y1)).copy()
        a = np.asarray(im).astype(np.float32)
        for m in marks:
            if m['page_image'] != r['page_image']:
                continue
            mx0, my0, mx1, my1 = (int(m[k]) for k in ('x0', 'y0', 'x1', 'y1'))
            if my0 < y0 or my1 > y1:
                continue
            bx0, by0, bx1, by1 = mx0 - x0, my0 - y0, mx1 - x0, my1 - y0
            a[by0:by1, bx0:bx1] *= np.array(HIGHLIGHT, np.float32) / 255.0
            boxes.append((bx0, y + by0, bx1, y + by1))
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        parts.append(im)
        y += im.height + gap
    w = max(p.width for p in parts)
    out = Image.new('RGB', (w, y - gap), (255, 255, 255))
    yy = 0
    for p in parts:
        out.paste(p, (0, yy)); yy += p.height + gap
    return out, boxes


def put_cut(c, x, y, width, cut, rows, marks, scale_cap):
    im, boxes = cut_image(rows, marks)
    s = min(scale_cap, width / im.width)
    im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    pad = MAT_PAD
    x = x + (width + 2 * pad - (im2.width + 2 * pad)) // 2 if im2.width < width else x
    c.rect((x, y, x + im2.width + 2 * pad, y + im2.height + 2 * pad), PANEL, 'mat', f'cut {cut}')
    c.im.paste(im2, (x + pad, y + pad))
    c.layout.append([c.n, 'cut', x + pad, y + pad, x + pad + im2.width, y + pad + im2.height, '',
                     f'cut {cut}: ' + '; '.join(f"{r['page_image']} {r['x0']},{r['y0']},{r['x1']},{r['y1']}" for r in rows)
                     + f'; scale {s:.3f}'])
    for (bx0, by0, bx1, by1) in boxes:
        ux0, ux1, uy = x + pad + bx0 * s, x + pad + bx1 * s, y + pad + by1 * s
        c.rect((ux0, uy - 6, ux1, uy - 1), ACCENT, 'underline', f'cut {cut}')
        c.layout.append([c.n, 'highlight', int(x + pad + bx0 * s), int(y + pad + by0 * s), int(ux1), int(uy), '#f4d0bc',
                         f'cut {cut}, multiplied'])
    return y + im2.height + 2 * pad


SHEET_X, SHEET_Y, PIECE_GAP, LINE_GAP = 46, 28, 30, 18


def put_flow(c, x, y, width, cut, rows):
    """One cut whose printed lines are set again to fit: the pieces of flow.tsv (page pixels between two word gaps), each
    enlarged by its scale and set one after the other, a new line where the next piece would pass the sheet's edge, on a sheet
    of the page's own ground colour. A piece marked yes is highlighted (multiplied) and underlined."""
    s = float(rows[0]['scale'])
    px = np.concatenate([np.asarray(page_image(r['page_image']).crop((int(r['x0']), int(r['y0']), int(r['x1']), int(r['y1']))))
                         .reshape(-1, 3) for r in rows])
    light = px[px.sum(1) >= np.percentile(px.sum(1), 45)]      # the paper between the letters
    ground = tuple(int(v) for v in np.median(light, axis=0))
    top = y
    inner = width - 2 * SHEET_X
    lines, cur, cw = [], [], 0
    for r in rows:
        w = round((int(r['x1']) - int(r['x0'])) * s)
        if w > inner:
            raise SystemExit(f'cut {cut} piece {r["piece"]}: wider than its sheet')
        add = w if not cur else PIECE_GAP + w
        if cur and cw + add > inner:
            lines.append(cur); cur, cw = [], 0; add = w
        cur.append((r, w)); cw += add
    lines.append(cur)
    yy, put = y + SHEET_Y, []
    for ln in lines:
        h = max(round((int(r['y1']) - int(r['y0'])) * s) for r, _ in ln)
        xx = x + SHEET_X
        for r, w in ln:
            ph = round((int(r['y1']) - int(r['y0'])) * s)
            im = page_image(r['page_image']).crop((int(r['x0']), int(r['y0']), int(r['x1']), int(r['y1']))).resize((w, ph), Image.LANCZOS)
            if r['mark'] == 'yes':
                im = multiply(im)
            put.append((im, xx, yy, w, ph, r))
            xx += w + PIECE_GAP
        yy += h + LINE_GAP
    bottom = yy - LINE_GAP + SHEET_Y
    c.rect((x, top, x + width, bottom), PANEL, 'mat', f'cut {cut}')
    c.rect((x + 10, top + 10, x + width - 10, bottom - 10), '#%02x%02x%02x' % ground, 'sheet', f'cut {cut}')
    c.layout.append([c.n, 'cut', x + 10, top + 10, x + width - 10, bottom - 10, '', f'cut {cut}: flow.tsv, lines set again; scale {s:.3f}'])
    for im, xx, yy, w, h, r in put:
        c.im.paste(im, (xx, yy))
        c.layout.append([c.n, 'piece', xx, yy, xx + w, yy + h, '', f"cut {cut} piece {r['piece']}: {r['page_image']} {r['x0']},{r['y0']},{r['x1']},{r['y1']}"])
        if r['mark'] == 'yes':
            c.layout.append([c.n, 'highlight', xx, yy, xx + w, yy + h, '#f4d0bc', f'cut {cut}, multiplied'])
            c.rect((xx, yy + h - 2, xx + w, yy + h + 3), ACCENT, 'underline', f'cut {cut}')
    return bottom


def section(c, y, row, cut, label_key, cap=2.0):
    flow = [r for r in tsv(here('data', 'input', 'flow.tsv')) if r['cut'] == cut]
    if flow:
        y = put_flow(c, MARGIN, y, W - 2 * MARGIN, cut, flow)
    else:
        rows = [r for r in tsv(here('data', 'input', 'cut_rows.tsv')) if r['cut'] == cut]
        marks = [m for m in tsv(here('data', 'input', 'marks.tsv')) if m['cut'] == cut]
        y = put_cut(c, MARGIN, y, W - 2 * MARGIN - 56, cut, rows, marks, cap)
    y = c.wrap(MARGIN, y + LABEL_GAP, row[label_key], 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.32, 'card.tsv:' + label_key)
    return y + AFTER_SECTION


# ======================= card 1: what "Believability" measures, and the four titles' scores =======================
def card1(row, scores, counts, total, height):
    c = Card(1, 'card_1_the_score.png', height)
    y = head(c, row, total)
    y = c.wrap(MARGIN, y, fill(row['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.12,
               'card.tsv:headline', slots(row['headline']) or 'Q01')
    y = c.wrap(MARGIN, y + 26, fill(row['sub'], counts), 'r', SIZE['sub'], SECOND, W - 2 * MARGIN, 1.34, 'card.tsv:sub',
               slots(row['sub']))
    y += 46
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 46
    y = c.wrap(MARGIN, y, row['panel'], 'b', SIZE['panel'], MUTED, W - 2 * MARGIN, 1.3, 'card.tsv:panel')
    y += 40
    tables = []
    for s in scores:
        if s['table'] not in tables:
            tables.append(s['table'])
    colgap = 120
    colw = (W - 2 * MARGIN - colgap * (len(tables) - 1)) / len(tables)
    maxv = max(float(s['believability']) for s in scores)
    numw = 190
    top = y
    bottoms = []
    for i, t in enumerate(tables):
        x = MARGIN + i * (colw + colgap)
        yy = top
        c.text((x, yy), t.upper(), 'x', SIZE['title'], INK, f'scores.tsv:table:{t}')
        yy += 116
        rows = [s for s in scores if s['table'] == t]
        best = fill('{' + slug(t) + '_highest_believability_title}', counts)
        for s in rows:
            hi = s['title'] == best
            c.text((x, yy), s['title'], 'b', SIZE['label'], ACCENT_TEXT if hi else INK, f"scores.tsv:title:{s['table']}:{s['row']}")
            yy += 92
            k = f"{slug(t)}_{slug(s['title'])}_believability"
            bl = (colw - numw) * float(s['believability']) / maxv
            c.rect((x, yy, x + bl, yy + 56), ACCENT if hi else INK, 'bar', f"{k} {s['believability']}")
            c.text((x + bl + 26, yy - 12), s['believability'], 'x', SIZE['bar'], ACCENT_TEXT if hi else INK, f'count:{k}', f'C.{k}')
            yy += 56 + 64
        bottoms.append(yy)
    y = max(bottoms) + 4
    c.rect((MARGIN, y + 10, MARGIN + 56, y + 66), ACCENT, 'key', 'legend')
    y = c.wrap(MARGIN + 90, y, fill(row['legend'], counts), 'r', SIZE['label'], INK, W - 2 * MARGIN - 90, 1.3, 'card.tsv:legend',
               slots(row['legend']))
    y += 40
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 46
    c.text((MARGIN, y), row['cut_title'], 'b', SIZE['panel'], MUTED, 'card.tsv:cut_title')
    y += CUT_TITLE_STEP
    y = section(c, y, row, 'A', 'cut_label_1')
    y = foot(c, y, row)
    return c, y + BOTTOM


# ======================= card 2: the table on its page, and the contractor's report of the outcome =======================
def card2(row, scores, counts, total, height):
    c = Card(2, 'card_2_the_page.png', height)
    y = head(c, row, total)
    y = c.wrap(MARGIN, y, fill(row['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.12,
               'card.tsv:headline', 'Q05')
    if row['sub']:          # whose sentence the headline is (round 2, the owner's recommendation)
        y = c.wrap(MARGIN, y + 14, fill(row['sub'], counts), 'r', SIZE['sub'], SECOND, W - 2 * MARGIN, 1.34, 'card.tsv:sub',
                   slots(row['sub']))
    y += 18
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 36
    c.text((MARGIN, y), row['cut_title'], 'b', SIZE['panel'], MUTED, 'card.tsv:cut_title')
    y += CUT_TITLE_STEP
    y = section(c, y, row, 'T', 'cut_label_1', cap=2.0)
    c.text((MARGIN, y), row['cut_title_2'], 'b', SIZE['panel'], MUTED, 'card.tsv:cut_title_2')
    y += CUT_TITLE_STEP
    y = section(c, y, row, 'R', 'cut_label_2')
    y = foot(c, y, row)
    return c, y + BOTTOM


def write_tsv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(header) + '\n')
        for r in rows:
            f.write('\t'.join(str(v) for v in r) + '\n')


def draw_all(out):
    scores = tsv(here('data', 'input', 'scores.tsv'))
    rows = {r['card']: r for r in tsv(here('data', 'input', 'card.tsv'))}
    counts = make_counts(scores)
    cards = []
    for n, fn in (('1', card1), ('2', card2)):
        _, h = fn(rows[n], scores, counts, 2, MAXH + 2500)      # a dry pass measures the height
        c, h2 = fn(rows[n], scores, counts, 2, h)
        assert h2 == h
        if h > MAXH:
            raise SystemExit(f'card {n} is {h} px high: over {MAXH}')
        c.im.save(os.path.join(out, c.name), optimize=False, compress_level=6)
        cards.append(c)
    write_tsv(os.path.join(out, 'counts.tsv'), ['count', 'value', 'file', 'page', 'rests_on'], counts)
    write_tsv(os.path.join(out, 'elements.tsv'),
              ['element', 'card', 'picture', 'text', 'claims', 'source', 'font', 'size', 'x0', 'y0', 'x1', 'y1'],
              [e for c in cards for e in c.elements])
    write_tsv(os.path.join(out, 'layout.tsv'), ['card', 'kind', 'x0', 'y0', 'x1', 'y1', 'color', 'detail'],
              [l for c in cards for l in c.layout])
    write_tsv(os.path.join(out, 'cards.tsv'), ['card', 'picture', 'width', 'height'],
              [[c.n, c.name, c.im.width, c.im.height] for c in cards])
    return 0
