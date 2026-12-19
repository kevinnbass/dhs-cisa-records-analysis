#!/usr/bin/env python3
"""card.py: draws the three cards of this folder from its own tables.

  python3 -I -B build/build_cards.py --out <folder>      (the one command; it calls draw_all below)

Reads data/input/steps.tsv (the award's sums as its pages print them), data/input/reports.tsv (the contractor's monthly
reports that carry the high school course), data/input/card.tsv (the cards' own sentences, with {count} slots),
data/input/cut_rows.tsv and data/input/marks.tsv (the parts of the page images shown as printed, and the sentences marked on them),
data/input/pieces.tsv (the parts whose lines are re-broken to fit: every piece runs between two gaps of the page)
and pages/. Writes card_1_the_award.png, card_2_the_schools.png, card_3_cdc.png, counts.tsv, elements.tsv, layout.tsv, cards.tsv.
Every word on a card is a cell of data/input/card.tsv with its slots filled from counts.tsv, a cell of steps.tsv or
reports.tsv, or a fixed label of LABELS. The cuts are the page images' own pixels, resized; the marks are a translucent
highlight and an underline drawn over them, every letter left clear. Needs Python 3 with Pillow and numpy; fonts in build/fonts/."""
import csv, os, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# ======================= THE ONE TABLE: colours, type, fixed labels (LOOK.md, sections 2 and 3) =======================
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT, ACCENT_BG = (
    '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20', '#f8ece6')
HIGHLIGHT = (244, 208, 188)          # multiplied over the marked sentence: the letters stay as dark as printed
FONT_FILES = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650), 'N': ('newsreader', 700)}
W, MAXH, MARGIN = 3000, 3750, 135
SIZE = {'kicker': 70, 'headline': 112, 'sub': 72, 'label': 72, 'bar': 80, 'small': 70, 'panel': 70, 'quote': 76}
LABELS = {
    'n_of': ' / ',
    'report_no': 'No. ',
    'total_title': 'THE TOTAL THE ORDER PRINTS, WITH ALL OPTION PERIODS',
    'total_words': 'The total amount of award',
}
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
MONTHS_LONG = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
               'November', 'December']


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


def money(v):
    return '${:,.2f}'.format(float(v))


def day(s):
    y, m, d = s.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'


# ======================= counts: every number on a card comes from here =======================
def make_counts(steps, reports):
    """(key, value, file, page, rests_on). Each sum is a cell of steps.tsv; each count is made from reports.tsv."""
    C = []
    names = {'1': 'award_signing', '2': 'award_feb', '3': 'award_aug', '4': 'award_total'}
    for s in steps:
        k = names[s['step']]
        C.append((k, money(s['sum']), s['file'], s['page'], 'steps.tsv step ' + s['step'] + ': ' + s['words_on_the_page']))
        C.append((k + '_date', day(s['date']), s['file'], s['page'], 'steps.tsv step ' + s['step'] + ' date'))
    C.append(('reports', str(len(reports)), 'reports.tsv', '', 'rows of reports.tsv: reports No. ' +
              ', '.join(r['report_no'] for r in reports)))
    C.append(('reports_naming', str(sum(r['names_the_comics'] == 'yes' for r in reports)), 'reports.tsv', '',
              'rows of reports.tsv with names_the_comics = yes'))
    first, last = min(r['month'] for r in reports), max(r['month'] for r in reports)
    C.append(('first_report_month', MONTHS_LONG[int(first[5:]) - 1], 'reports.tsv', '', 'month of the first row'))
    C.append(('last_report_month', f"{MONTHS_LONG[int(last[5:]) - 1]} {last[:4]}", 'reports.tsv', '', 'month of the last row'))
    nums = [int(r['report_no']) for r in reports]
    assert nums == list(range(nums[0], nums[0] + len(nums))), 'the reports are not in a row'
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
    y = 110
    c.text((MARGIN, y), row['kicker'], 'b', SIZE['kicker'], MUTED, 'card.tsv:kicker')
    t = f"{c.n}{LABELS['n_of']}{total}"
    tw = c.d.textlength(t, font=font('b', SIZE['kicker']))
    c.text((W - MARGIN - tw, y), t, 'b', SIZE['kicker'], MUTED, 'label:n_of')
    y += 110
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    return y + 70


def foot(c, y, row):
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 36
    y = c.wrap(MARGIN, y, row['foot_principle'], 'b', SIZE['small'], SECOND, W - 2 * MARGIN, 1.32, 'card.tsv:foot_principle')
    y = c.wrap(MARGIN, y + 6, row['foot_source'], 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.32, 'card.tsv:foot_source')
    return y


_pages = {}


def page_image(rel):
    if rel not in _pages:
        _pages[rel] = Image.open(here(rel)).convert('RGB')
    return _pages[rel]


def cut_image(cut, rows, marks):
    """Stacks the rows of one cut (page pixels), multiplies the highlight over each marked box and underlines it.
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
            bx0, by0 = max(0, mx0 - x0 - 6), max(0, my0 - y0 - 6)
            bx1, by1 = min(x1 - x0, mx1 - x0 + 6), min(y1 - y0, my1 - y0 + 6)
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


def put_cut(c, x, y, width, cut, rows, marks, scale_cap=1.5):
    im, boxes = cut_image(cut, rows, marks)
    s = min(scale_cap, width / im.width)
    im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    pad = 28
    c.rect((x, y, x + im2.width + 2 * pad, y + im2.height + 2 * pad), PANEL, 'mat', f'cut {cut}')
    c.im.paste(im2, (x + pad, y + pad))
    c.layout.append([c.n, 'cut', x + pad, y + pad, x + pad + im2.width, y + pad + im2.height, '',
                     f'cut {cut}: ' + '; '.join(f"{r['page_image']} {r['x0']},{r['y0']},{r['x1']},{r['y1']}" for r in rows)
                     + f'; scale {s:.3f}'])
    for (bx0, by0, bx1, by1) in boxes:
        ux0, ux1, uy = x + pad + bx0 * s, x + pad + bx1 * s, y + pad + by1 * s
        c.rect((ux0, uy, ux1, uy + 5), ACCENT, 'underline', f'cut {cut}')
        c.layout.append([c.n, 'highlight', int(x + pad + bx0 * s), int(y + pad + by0 * s), int(ux1), int(uy), '#f4d0bc',
                         f'cut {cut}, multiplied'])
    return y + im2.height + 2 * pad, s


SHEET_X, SHEET_Y, PIECE_SCALE, LINE_GAP = 46, 40, 2.0, 10


def put_pieces(c, x, y, width, cut, rows):
    """One cut whose lines are re-broken to fit: the pieces of pieces.tsv (page pixels between two gaps of the page), each
    enlarged PIECE_SCALE times and set one after the other on a sheet of the page's own ground colour."""
    s = PIECE_SCALE
    lines = {}
    for r in rows:
        lines.setdefault(int(r['line']), []).append(r)
    px = np.concatenate([np.asarray(page_image(r['page_image']).crop((int(r['x0']), int(r['baseline']) - int(r['above']), int(r['x1']),
                                    int(r['baseline']) + int(r['below'])))).reshape(-1, 3) for r in rows])
    light = px[px.sum(1) >= np.percentile(px.sum(1), 45)]      # the paper between the letters
    ground = tuple(int(v) for v in np.median(light, axis=0))
    top, yy, put = y, y + SHEET_Y, []
    for n in sorted(lines):
        ps = lines[n]
        above, below = max(int(p['above']) for p in ps), max(int(p['below']) for p in ps)
        yy += round(int(ps[0]['gap_above']) * s)
        xx = x + SHEET_X + round(int(ps[0]['indent']) * s)
        h = round((above + below) * s)
        for p in ps:
            x0, x1, base = int(p['x0']), int(p['x1']), int(p['baseline'])
            w = round((x1 - x0) * s)
            if xx + w > x + width - 20:
                raise SystemExit(f'cut {cut} line {n}: wider than its sheet')
            im = page_image(p['page_image']).crop((x0, base - above, x1, base + below)).resize((w, h), Image.LANCZOS)
            if p['mark'] == 'yes':
                a = np.asarray(im).astype(np.float32) * (np.array(HIGHLIGHT, np.float32) / 255.0)
                im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
            put.append((im, xx, yy, w, h, p))
            xx += w
        yy += h + LINE_GAP
    bottom = yy - LINE_GAP + SHEET_Y
    c.rect((x, top, x + width, bottom), PANEL, 'mat', f'cut {cut}')
    c.rect((x + 10, top + 10, x + width - 10, bottom - 10), '#%02x%02x%02x' % ground, 'sheet', f'cut {cut}')
    c.layout.append([c.n, 'cut', x + 10, top + 10, x + width - 10, bottom - 10, '', f'cut {cut}: pieces.tsv, lines re-broken; scale {s:.3f}'])
    for im, xx, yy, w, h, p in put:
        c.im.paste(im, (xx, yy))
        c.layout.append([c.n, 'piece', xx, yy, xx + w, yy + h, '', f"cut {cut} line {p['line']} piece {p['piece']}: {p['page_image']}"])
        if p['mark'] == 'yes':
            c.layout.append([c.n, 'highlight', xx, yy, xx + w, yy + h, '#f4d0bc', f'cut {cut}, multiplied'])
            c.rect((xx, yy + h, xx + w, yy + h + 5), ACCENT, 'underline', f'cut {cut}')
    return bottom


# ======================= card 1: the award's sums as steps =======================
def section_cut(c, y, row, cuts, width, cap, keys):
    allrows, allmarks = tsv(here('data', 'input', 'cut_rows.tsv')), tsv(here('data', 'input', 'marks.tsv'))
    for cut, key in zip(cuts, keys):
        pieces = [r for r in tsv(here('data', 'input', 'pieces.tsv')) if r['cut'] == cut]
        rows = [r for r in allrows if r['cut'] == cut]
        marks = [m for m in allmarks if m['cut'] == cut]
        if pieces:
            y = put_pieces(c, MARGIN, y, W - 2 * MARGIN, cut, pieces)
        else:
            y, _ = put_cut(c, MARGIN, y, width, cut, rows, marks, scale_cap=cap)
        y = c.wrap(MARGIN, y + 22, row[key], 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.32, 'card.tsv:' + key)
        y += 50
    return y


def card1(row, steps, counts, total, height):
    c = Card(1, 'card_1_the_award.png', height)
    y = head(c, row, total)
    y = c.wrap(MARGIN, y, fill(row['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08,
               'card.tsv:headline', slots(row['headline']))
    y = c.wrap(MARGIN, y + 34, row['sub'], 'r', SIZE['sub'], SECOND, W - 2 * MARGIN, 1.36, 'card.tsv:sub')
    y += 60
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 50
    c.text((MARGIN, y), row['panel'], 'b', SIZE['panel'], MUTED, 'card.tsv:panel')
    y += 120
    maxv = max(float(s['sum']) for s in steps)
    bw = W - 2 * MARGIN
    names = {'1': 'award_signing', '2': 'award_feb', '3': 'award_aug', '4': 'award_total'}
    for s in steps:
        k = names[s['step']]
        if s['step'] == '4':
            # Round 3, the owner's point (b): the printed total is not a fourth step of the obligations. Drawn apart: its own
            # rule and title, an outline in the neutral colour (no fill), the page's words and "with all option periods".
            y += 6
            c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
            y += 50
            c.text((MARGIN, y), LABELS['total_title'], 'b', SIZE['panel'], MUTED, 'label:total_title')
            y += 104
            x1, _ = c.text((MARGIN, y), money(s['sum']), 'x', SIZE['bar'], SECOND, f'count:{k}', f'C.{k}')
            c.text((x1 + 40, y + 6), '"' + LABELS['total_words'] + '"', 'r', SIZE['small'], SECOND, 'label:total_words', 'Q18')
            y += 92
            c.text((MARGIN, y), s['bar_label'], 'r', SIZE['small'], SECOND, f'steps.tsv:bar_label:{s["step"]}', 'F02')
            y += 96
            t = 6
            for box in ((MARGIN, y, W - MARGIN, y + t), (MARGIN, y + 44 - t, W - MARGIN, y + 44),
                        (MARGIN, y, MARGIN + t, y + 44), (W - MARGIN - t, y, W - MARGIN, y + 44)):
                c.rect(box, MUTED, 'outline', f'{k} {s["sum"]}: printed total, not obligated')
            y += 44 + 66
            continue
        x1, _ = c.text((MARGIN, y), money(s['sum']), 'x', SIZE['bar'], INK, f'count:{k}', f'C.{k}')
        x2, _ = c.text((x1 + 40, y + 6), s['date_on_card'], 'b', SIZE['small'], SECOND, f'count:{k}_date', f'C.{k}_date')
        c.text((x2 + 40, y + 6), s['bar_label'], 'r', SIZE['small'], SECOND, f'steps.tsv:bar_label:{s["step"]}')
        y += 112
        c.rect((MARGIN, y, MARGIN + bw, y + 44), HAIR, 'track', k)
        c.rect((MARGIN, y, MARGIN + bw * float(s['sum']) / maxv, y + 44), INK, 'bar', f'{k} {s["sum"]}')
        y += 44 + 66
    y += 10
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 50
    c.text((MARGIN, y), row['cut_title'], 'b', SIZE['panel'], MUTED, 'card.tsv:cut_title')
    y += 100
    y = section_cut(c, y, row, ['A'], W - 2 * MARGIN - 56, 2.6, ['cut_label_1'])
    y += 10
    y = foot(c, y, row)
    return c, y + 100


# ======================= card 2: the eight reports =======================
def card2(row, reports, counts, total, height):
    c = Card(2, 'card_2_the_schools.png', height)
    y = head(c, row, total)
    y = c.wrap(MARGIN, y, fill(row['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08,
               'card.tsv:headline', slots(row['headline']))
    y += 60
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 50
    c.text((MARGIN, y), row['panel'], 'b', SIZE['panel'], MUTED, 'card.tsv:panel')
    y += 120
    n = len(reports)
    gapx = 40
    sq = (W - 2 * MARGIN - gapx * (n - 1)) / n
    sq_h = 200
    for i, r in enumerate(reports):
        x = MARGIN + i * (sq + gapx)
        c.text((x, y), r['month_on_card'], 'x', SIZE['bar'], INK, f'reports.tsv:month_on_card:{r["report_no"]}')
        col = ACCENT if r['names_the_comics'] == 'yes' else INK
        c.rect((x, y + 110, x + sq, y + 110 + sq_h), col, 'mark', f'report {r["report_no"]} {r["month"]}')
        c.text((x, y + 110 + sq_h + 20), LABELS['report_no'] + r['report_no'], 'r', SIZE['small'], SECOND,
               f'reports.tsv:report_no:{r["report_no"]}')
    y += 110 + sq_h + 140
    for col, key in ((ACCENT, 'legend_yes'), (INK, 'legend_no')):
        c.rect((MARGIN, y + 14, MARGIN + 50, y + 64), col, 'key', key)
        y = c.wrap(MARGIN + 80, y, row[key], 'r', SIZE['label'], INK, W - 2 * MARGIN - 80, 1.32, f'card.tsv:{key}')
        y += 16
    y += 40
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 50
    c.text((MARGIN, y), row['cut_title'], 'b', SIZE['panel'], MUTED, 'card.tsv:cut_title')
    y += 100
    y = section_cut(c, y, row, ['D'], W - 2 * MARGIN - 56, 1.8, ['cut_label_1'])
    y += 10
    y = foot(c, y, row)
    return c, y + 100


# ======================= card 3: CDC =======================
def card3(row, _data, counts, total, height):
    c = Card(3, 'card_3_cdc.png', height)
    y = head(c, row, total)
    y = c.wrap(MARGIN, y, fill(row['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08,
               'card.tsv:headline', slots(row['headline']))
    y += 40
    y = section_cut(c, y, row, ['B', 'C'], W - 2 * MARGIN - 56, 1.8, ['cut_label_1', 'cut_label_2'])
    y += 10
    y = foot(c, y, row)
    return c, y + 100


def write_tsv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(header) + '\n')
        for r in rows:
            f.write('\t'.join(str(v) for v in r) + '\n')


def draw_all(out):
    steps = tsv(here('data', 'input', 'steps.tsv'))
    reports = tsv(here('data', 'input', 'reports.tsv'))
    rows = {r['card']: r for r in tsv(here('data', 'input', 'card.tsv'))}
    counts = make_counts(steps, reports)
    cards = []
    for n, fn, data in (('1', card1, steps), ('2', card2, reports), ('3', card3, None)):
        _, h = fn(rows[n], data, counts, 3, MAXH + 2000)      # a dry pass measures the height
        c, h2 = fn(rows[n], data, counts, 3, h)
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
