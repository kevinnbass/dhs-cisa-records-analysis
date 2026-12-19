#!/usr/bin/env python3
"""card.py: draws the four cards of this folder from its own tables.

  python3 -I -B build/build_cards.py --out <folder>      (the one command; it calls draw_all below)

Reads data/input/calls.tsv (one row a call, read on its page image at 300 dpi), data/input/card.tsv (the cards' own sentences,
with {count} slots), data/input/pieces.tsv (the parts of the page images shown, each the page's own pixels, resized; a long
printed line is shown as two pieces split at a white gap of the page) and data/input/marks.tsv (a translucent highlight or an
underline over the printed words; every letter stays as dark as printed), and pages/. Writes card_1_the_calls.png,
card_2_the_standing_call.png, card_3_february_2020.png, card_4_september_2022.png, counts.tsv, elements.tsv, layout.tsv,
cards.tsv. Every word on a card is a cell of card.tsv with its slots filled from counts.tsv, or a fixed label of LABELS; every
number comes from counts.tsv, which is made from calls.tsv. Needs Python 3 with Pillow and numpy; fonts in build/fonts/."""
import csv, os, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# ======================= THE ONE TABLE: colours, type, fixed labels (LOOK.md, sections 2 and 3) =======================
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT = (
    '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20')
HIGHLIGHT = (244, 208, 188)          # multiplied over the marked words: the letters stay as dark as printed
FONT_FILES = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650), 'N': ('newsreader', 700)}
W, MAXH, MARGIN = 3000, 3750, 135
SIZE = {'kicker': 70, 'headline': 112, 'sub': 76, 'label': 70, 'row': 76, 'small': 70, 'number': 330}
ROWS = ['Facebook or Meta', 'Twitter', 'Microsoft', 'Google', 'others']
OTHERS = 'LinkedIn, Pinterest, Reddit, Yahoo, Wikimedia'
SENDERS = ['Facebook or Meta', 'Twitter', 'Microsoft', 'CISA or DHS', 'Center for Internet Security', 'not printed']
LABELS = {
    'n_of': ' / ',
    'number_label': 'calls set on the calendar (invitations and calendar entries), at least; copies counted once',
    'series_row': 'the standing call ("USG | Industry")',
    'others_row': 'five more (one call)',
    'sender_platform': 'a platform\'s address',
    'series_key': 'ringed: a call of the standing series',
}
SENDER_LABEL = {'Facebook or Meta': 'Facebook or Meta', 'Twitter': 'Twitter', 'Microsoft': 'Microsoft',
                'CISA or DHS': 'CISA or DHS', 'Center for Internet Security': 'Center for Internet Security',
                'not printed': 'not printed'}
FIRST, LAST = (2020, 2), (2022, 11)
SEG = {'Facebook or Meta': ACCENT, 'Twitter': INK, 'Microsoft': INK, 'CISA or DHS': '#8f897d', 'Center for Internet Security': '#c4beb1', 'not printed': HAIR}          # the time line, by month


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


# ======================= counts: every number on a card comes from here =======================
def plats(r):
    p = [x.strip() for x in r['platforms'].split(';') if x.strip()]
    if r['other_platforms'].strip():
        p.append('others')
    return p


def make_counts(calls):
    """(key, value, rests_on). Each count is made from calls.tsv."""
    C = [('calls', str(len(calls)), 'calls.tsv: rows (one row a call; copies joined)')]
    ds = sorted(r['date'] for r in calls)
    C.append(('first_date', ds[0], 'calls.tsv: earliest date'))
    C.append(('last_date', ds[-1], 'calls.tsv: latest date'))
    for p in ROWS:
        C.append(('platform:' + p, str(sum(p in plats(r) for r in calls)), f'calls.tsv: rows whose platforms include {p}'))
    for y in ('2020', '2021', '2022'):
        C.append(('year:' + y, str(sum(r['date'].startswith(y) for r in calls)), f'calls.tsv: rows dated {y}'))
    for s in SENDERS:
        C.append(('sender:' + s, str(sum(r['invitation_from'] == s for r in calls)), f'calls.tsv: invitation_from = {s}'))
    fp = sum(r['invitation_from'] in ('Facebook or Meta', 'Twitter', 'Microsoft', 'Google') for r in calls)
    C.append(('from_platforms', str(fp), 'calls.tsv: invitation_from is a platform'))
    C.append(('from_facebook', str(sum(r['invitation_from'] == 'Facebook or Meta' for r in calls)), 'calls.tsv: invitation_from = Facebook or Meta'))
    C.append(('series', str(sum(r['series'].startswith('USG | Industry') for r in calls)), 'calls.tsv: series USG | Industry call or prep call'))
    C.append(('series_main', str(sum(r['series'] == 'USG | Industry call' for r in calls)), 'calls.tsv: series = USG | Industry call'))
    C.append(('series_prep', str(sum(r['series'] == 'USG | Industry prep call' for r in calls)), 'calls.tsv: series = USG | Industry prep call'))
    return C


class Card:
    def __init__(self, n, name, height=MAXH + 1500):
        self.n, self.name = n, name
        self.im = Image.new('RGB', (W, height), PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.elements, self.layout = [], []

    def text(self, xy, s, kind, size, fill, source, claims=''):
        f = font(kind, size)
        self.d.text(xy, s, font=f, fill=fill)
        x0, y0, x1, y1 = self.d.textbbox(xy, s, font=f)
        self.elements.append([f'c{self.n}.e{len(self.elements) + 1}', self.n, self.name, s, claims, source, kind, size, x0, y0, x1, y1])
        return x1, y1

    def wrap(self, x, y, s, kind, size, fill, width, lead, source, claims=''):
        f = font(kind, size)
        words, line, lines = s.split(' '), '', []
        for w_ in words:
            t = (line + ' ' + w_).strip()
            if self.d.textlength(t, font=f) <= width:
                line = t
            else:
                lines.append(line); line = w_
        lines.append(line)
        for ln in lines:
            self.text((x, y), ln, kind, size, fill, source, claims)
            y += int(size * lead)
        return y

    def rect(self, box, color, kind, detail=''):
        self.d.rectangle(box, fill=color)
        self.layout.append([self.n, kind] + [int(v) for v in box] + [color, detail])

    def dot(self, cx, cy, r, color, kind, detail='', ring=None):
        if ring:
            self.d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), outline=ring, width=7)
        self.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
        self.layout.append([self.n, kind, int(cx - r), int(cy - r), int(cx + r), int(cy + r), color, detail])


def fill(template, counts):
    return re.sub(r'\{([^}]+)\}', lambda m: counts[m.group(1)], template)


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
    return c.wrap(MARGIN, y + 36, row['foot_source'], 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.32, 'card.tsv:foot_source')


def month_index(d):
    y, m = int(d[:4]), int(d[5:7])
    return (y - FIRST[0]) * 12 + m - FIRST[1]


# ======================= card 1: the count =======================
def card_calls(row, calls, counts, total):
    c = Card(1, 'card_1_the_calls.png')
    y = head(c, row, total)
    y = c.wrap(MARGIN, y, fill(row['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08, 'card.tsv:headline', 'C.calls')
    y = c.wrap(MARGIN, y + 24, fill(row['sub'], counts), 'b', SIZE['sub'], ACCENT_TEXT, W - 2 * MARGIN, 1.3, 'card.tsv:sub', 'C.from_platforms C.from_facebook')
    y += 30
    c.rect((MARGIN, y + 90, MARGIN + 16, y + 330), ACCENT, 'number_bar')
    x1, _ = c.text((MARGIN + 60, y + 10), counts['calls'], 'N', SIZE['number'], INK, 'count:calls', 'C.calls')
    c.wrap(x1 + 70, y + 140, LABELS['number_label'], 'b', SIZE['label'], SECOND, W - MARGIN - x1 - 70, 1.25, 'label:number_label')
    y += 400
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 40
    y = c.wrap(MARGIN, y, row['label_1'], 'b', SIZE['label'], MUTED, W - 2 * MARGIN, 1.25, 'card.tsv:label_1')
    y += 20
    # the time line: a column per month from FIRST to LAST; a row per platform; a mark per call, stacked within its month
    lab_w, num_w = 640, 150
    x0, x1t = MARGIN + lab_w, W - MARGIN - num_w
    nm = month_index(f'{LAST[0]}-{LAST[1]:02d}') + 1
    cw = (x1t - x0) / nm
    r_, step, rowh = 21, 46, 150
    srow = 190
    # the series row first
    rows = [('series', LABELS['series_row'])] + [(p, LABELS['others_row'] if p == 'others' else p) for p in ROWS]
    for key, label in rows:
        top = y + (20 if key == 'series' else 0)
        c.rect((x0, top + rowh // 2 - 1, x1t, top + rowh // 2 + 1), HAIR, 'track', key)
        if key == 'series':
            c.wrap(MARGIN, top + 14, label, 'b', 62, ACCENT_TEXT, lab_w - 40, 1.12, 'label:series_row')
            mine = [r for r in calls if r['series'].startswith('USG | Industry')]
        else:
            c.text((MARGIN, top + rowh // 2 - 48), label, 'x', SIZE['row'], ACCENT_TEXT if key == ROWS[0] else INK,
                   'label:others_row' if key == 'others' else f'calls.tsv:platforms={key}')
            mine = [r for r in calls if key in plats(r)]
        per = {}
        for r in sorted(mine, key=lambda r: r['date']):
            per.setdefault(month_index(r['date']), []).append(r)
        for mi, rs in per.items():
            n = len(rs)
            for j, r in enumerate(rs):
                cx = x0 + (mi + 0.5) * cw
                cy = top + rowh // 2 + (j - (n - 1) / 2) * step
                col = ACCENT if key in ('series', ROWS[0]) else INK
                ring = ACCENT if (key != 'series' and r['series'].startswith('USG | Industry')) else None
                c.dot(cx, cy, r_, col, 'mark', f"{key} {r['unit']} {r['date']}", ring=None if key == 'series' else ring)
        if key != 'series':
            v = counts['platform:' + key]
            tw = c.d.textlength(v, font=font('x', SIZE['row']))
            c.text((W - MARGIN - tw, top + rowh // 2 - 48), v, 'x', SIZE['row'], ACCENT_TEXT if key == ROWS[0] else INK,
                   f'count:platform:{key}', f'C.platform:{key}')
        else:
            v = counts['series']
            tw = c.d.textlength(v, font=font('x', SIZE['row']))
            c.text((W - MARGIN - tw, top + rowh // 2 - 48), v, 'x', SIZE['row'], ACCENT_TEXT, 'count:series', 'C.series')
        y += srow if key == 'series' else rowh
    # the years under the line
    for yr in (2020, 2021, 2022):
        mi = max(0, month_index(f'{yr}-01'))
        xx = x0 + mi * cw
        c.rect((xx, y - 5 * rowh - srow, xx + 3, y + 10), HAIR, 'year_rule', str(yr))
        c.text((xx + 14, y + 6), str(yr) + ('  (from Feb.)' if yr == 2020 else ''), 'b', 62, MUTED, 'label:year')
    c.text((x1t - c.d.textlength('Nov. 2022', font=font('b', 62)), y + 6), 'Nov. 2022', 'b', 62, MUTED, 'label:year')
    y += 100
    c.text((MARGIN, y), LABELS['series_key'] + '  ·  others: ' + OTHERS, 'r', 62, MUTED, 'label:series_key')
    y += 110
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 40
    y = c.wrap(MARGIN, y, row['label_2'], 'b', SIZE['label'], MUTED, W - 2 * MARGIN, 1.25, 'card.tsv:label_2')
    y += 24
    # who sent the invitation: one bar of the whole count, one segment a sender, its number and label under it
    tot = int(counts['calls'])
    bx0, bx1 = MARGIN, W - MARGIN
    x = bx0
    segs = []
    for s in SENDERS:
        v = int(counts['sender:' + s])
        w = (bx1 - bx0) * v / tot
        col = SEG[s]
        if v:                                   # a sender of none (Microsoft, from round 2) has no segment, only its key line
            c.rect((x, y, x + w - 6, y + 70), col, 'segment', f'{s} value={v}')
        segs.append((x, w, s, v))
        x += w
    # bracket over the platform segments
    pw = sum(w for _, w, s, _ in segs if s in ('Facebook or Meta', 'Twitter', 'Microsoft'))
    yb = y + 100
    c.rect((bx0, yb, bx0 + pw - 6, yb + 4), ACCENT, 'bracket', 'platforms')
    c.text((bx0, yb + 18), f"{counts['from_platforms']}  from {LABELS['sender_platform']}", 'x', SIZE['row'], ACCENT_TEXT, 'count:from_platforms', 'C.from_platforms')
    yb += 120
    # one line a sender, in the order of the bar
    colx = [bx0, bx0 + 1380]
    for i, (xs, w, s, v) in enumerate(segs):
        cx = colx[i // 3]
        cy = yb + (i % 3) * 96
        col = SEG[s]
        c.rect((cx, cy + 18, cx + 50, cy + 68), col, 'key', s)
        c.text((cx + 76, cy), f'{v}  {SENDER_LABEL[s]}', 'b' if s != 'Facebook or Meta' else 'x', SIZE['row'] - 4,
               ACCENT_TEXT if s == 'Facebook or Meta' else INK, f'count:sender:{s}', f'C.sender:{s}')
    y = yb + 3 * 96 + 40
    y = foot(c, y, row)
    return c, y + 90


# ======================= cards 2 to 4: the page's own pixels =======================
_img = {}


def page(name):
    if name not in _img:
        _img[name] = Image.open(here('pages', name)).convert('RGB')
    return _img[name]


def split_white(im, x0, y0, x1, y1, near):
    """the x of the middle of the white run (no ink over the band, at least 10 px) nearest `near`."""
    a = np.asarray(im.crop((x0, y0, x1, y1)).convert('L')) < 150
    ink = a.sum(0)
    best, run = None, 0
    for i, v in enumerate(ink):
        run = run + 1 if v == 0 else 0
        if run >= 10:
            mid = x0 + i - run // 2
            if best is None or abs(mid - near) < abs(best - near):
                best = mid
    return best


def expand(pieces):
    out = []
    for p in pieces:
        x0, y0, x1, y1, dx, sp = (int(p[k]) for k in ('x0', 'y0', 'x1', 'y1', 'dx', 'split_near'))
        if sp:
            s = split_white(page(p['image']), x0, y0, x1, y1, sp)
            out.append(dict(p, x0=x0, x1=s, dx=dx, split=f'split at {s}'))
            out.append(dict(p, x0=s, x1=x1, dx=dx + 60, split=f'split at {s}'))
        else:
            out.append(dict(p, x0=x0, x1=x1, dx=dx, split=''))
    return out


def marked(name, box, marks):
    """the piece's pixels with every highlight multiplied in and every underline drawn in the accent."""
    im = page(name).crop(box).copy()
    a = np.asarray(im).astype(np.float32)
    for m in marks:
        if m['image'] != name:
            continue
        mx0, my0, mx1, my1 = (int(m[k]) for k in ('x0', 'y0', 'x1', 'y1'))
        ix0, iy0 = max(mx0, box[0]) - box[0], max(my0, box[1]) - box[1]
        ix1, iy1 = min(mx1, box[2]) - box[0], min(my1, box[3]) - box[1]
        if ix1 <= ix0 or iy1 <= iy0:
            continue
        if m['kind'] == 'highlight':
            a[iy0:iy1, ix0:ix1] *= np.array(HIGHLIGHT, dtype=np.float32) / 255.0
        else:
            a[iy0:iy1, ix0:ix1] = np.array([0xc9, 0x64, 0x42], dtype=np.float32)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def draw_group(c, y, pieces, marks, scale):
    """pieces in order; dx -1 puts a piece beside the one before it; gap_before prints a bracketed note above a piece."""
    left = MARGIN + 50
    gx0 = min(int(p['x0']) for p in pieces if int(p['dx']) == 0)
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'mat_rule')
    y += 40
    row_y, row_h, row_x = y, 0, left
    for p in pieces:
        box = (int(p['x0']), int(p['y0']), int(p['x1']), int(p['y1']))
        im = marked(p['image'], box, marks)
        w, h = round(im.width * scale), round(im.height * scale)
        im = im.resize((w, h), Image.LANCZOS)
        dx = int(p['dx'])
        if dx == -1:
            x, yy = row_x + 50, row_y
        else:
            y = row_y + row_h + (4 if row_h else 0)
            if p.get('gap_before'):
                y += 20
                y = c.wrap(left, y, '[' + p['gap_before'] + ']', 'r', 62, MUTED, W - MARGIN - left, 1.25, 'label:gap') + 30
            x, yy = left + round((dx + (0 if dx else box[0] - gx0)) * scale), y
            row_y, row_h = y, 0
        if x + w > W - MARGIN:
            raise SystemExit(f'card {c.n}: a piece runs past the margin ({x + w} px); lower its scale')
        c.im.paste(im, (x, yy))
        c.layout.append([c.n, 'cut', x, yy, x + w, yy + h, '', f"{p['image']} {box[0]},{box[1]},{box[2]},{box[3]} scale {scale:.2f}"])
        row_x, row_h = x + w, max(row_h, h)
    y = row_y + row_h + 30
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'mat_rule')
    return y + 50


def card_cut(n, name, row, pieces, marks, total, scale):
    c = Card(n, name)
    y = head(c, row, total)
    y = c.wrap(MARGIN, y, row['headline'], 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08, 'card.tsv:headline')
    y = c.wrap(MARGIN, y + 24, row['sub'], 'b', SIZE['sub'], ACCENT_TEXT, W - 2 * MARGIN, 1.3, 'card.tsv:sub')
    y += 40
    groups = []
    for p in pieces:
        if not groups or groups[-1][0] != p['group']:
            groups.append((p['group'], []))
        groups[-1][1].append(p)
    for gi, (g, ps) in enumerate(groups):
        lab = row['label_1'] if gi == 0 else row['label_2']
        y = c.wrap(MARGIN, y, lab, 'b', SIZE['label'], MUTED, W - 2 * MARGIN, 1.25, f'card.tsv:label_{1 if gi == 0 else 2}')
        y += 10
        y = draw_group(c, y, ps, marks, scale)
    y = foot(c, y, row)
    return c, y + 90


CUTS = [(2, 'card_2_the_standing_call.png', 260), (3, 'card_3_february_2020.png', 300), (4, 'card_4_september_2022.png', 300)]


def draw_all(out):
    calls = tsv(here('data', 'input', 'calls.tsv'))
    cards = {r['card']: r for r in tsv(here('data', 'input', 'card.tsv'))}
    pieces = expand(tsv(here('data', 'input', 'pieces.tsv')))
    marks = tsv(here('data', 'input', 'marks.tsv'))
    N = 4
    C = make_counts(calls)
    counts = {k: v for k, v, _ in C}
    made = [card_calls(cards['1'], calls, counts, N)]
    scales = {}
    for n, name, smax in CUTS:
        mine = [p for p in pieces if p['card'] == str(n)]
        for s in [x / 100 for x in range(smax, 100, -2)]:
            try:
                c, h = card_cut(n, name, cards[str(n)], mine, marks, N, s)
            except SystemExit:
                continue
            if h <= MAXH:
                break
        scales[n] = s
        made.append((c, h))
    for c, h in made:
        if h > MAXH:
            raise SystemExit(f'{c.name} is {h} px high, over {MAXH}')
        c.im.crop((0, 0, W, h)).save(os.path.join(out, c.name), format='PNG', optimize=False)
    w = lambda name, header, rowsout: _write(os.path.join(out, name), header, rowsout)
    w('counts.tsv', ['count', 'value', 'rests_on'], C)
    w('elements.tsv', ['element', 'card', 'picture', 'text', 'claims', 'source', 'font', 'size', 'x0', 'y0', 'x1', 'y1'],
      [e for c, _ in made for e in c.elements])
    w('layout.tsv', ['card', 'kind', 'x0', 'y0', 'x1', 'y1', 'color', 'detail'], [l for c, _ in made for l in c.layout])
    w('cards.tsv', ['card', 'picture', 'kind', 'width', 'height', 'scale_of_the_cut'],
      [[c.n, c.name, 'count' if c.n == 1 else 'cut', W, h, '' if c.n == 1 else f'{scales[c.n]:.2f}'] for c, h in made])
    return 0


def _write(path, header, rows):
    """plain tab-separated lines: no field holds a tab or a line break (checked), and quotation marks stay as printed."""
    with open(path, 'w', encoding='utf-8', newline='') as f:
        for r in [header] + list(rows):
            r = [str(v) for v in r]
            if any('\t' in v or '\n' in v for v in r):
                raise SystemExit(f'{path}: a field holds a tab or a line break')
            f.write('\t'.join(r) + '\n')
