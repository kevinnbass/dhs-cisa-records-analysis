#!/usr/bin/env python3
"""card.py: draws the two cards of this folder from its own tables.

  python3 -I -B build/build_cards.py --out <folder>      (the one command; it calls draw_all below)

Reads data/input/emails.tsv (one row a distinct e-mail in which CISA passed a report on to a company), data/input/card.tsv (the
cards' own sentences, with {count} slots), data/input/cut_rows.tsv (the rows of the page image shown on card 2) and pages/.
Writes card_1_the_count.png, card_2_what_the_companies_answered.png, card_3_one_e-mail_on_its_page.png, counts.tsv, elements.tsv, layout.tsv and cards.tsv.
Every word on a card is a cell of data/input/card.tsv with its slots filled from counts.tsv, a class or company named in
data/input/emails.tsv, or a fixed label of LABELS. The cut is the page image's own pixels, resized; nothing is retouched.
Needs Python 3 with Pillow and numpy; fonts in build/fonts/."""
import csv, os, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# ======================= THE ONE TABLE: colours, type, fixed labels (LOOK.md, sections 2 and 3) =======================
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT, ACCENT_BG = (
    '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20', '#f8ece6')
FONT_FILES = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650), 'N': ('newsreader', 700)}
W, MAXH, MARGIN = 3000, 3750, 135
SIZE = {'kicker': 70, 'headline': 112, 'sub': 72, 'number': 300, 'label': 74, 'bar': 74, 'small': 70, 'panel': 70}
LABELS = {
    'sep': '  ·  ',
    'n_of': ' / ',
    'provisional': 'PROVISIONAL: MACHINE LEAD, NOT THE RULED TABLE. NOT FOR POSTING.',
    'to': ' to ',
    'rebroken': '; lines re-broken to fit',
    'all_other': 'all other',
    'blank': '',
}
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
LAST_CLASSES = ['more than one company', 'other', 'not shown']   # drawn after the named classes of their panel
# The owner's answer classes (EMAILS_ruled.tsv company_answer). Those whose words report an action are drawn together, in the
# accent, with their sum, so the eye can add them; the rest are drawn as what they are.
ANSWER_ACTED = ['labeled or reduced', 'action taken, kind not stated', 'removed or suspended', 'actioned, then reinstated']
ANSWER_REST = ['received, reviewing or escalated', 'no reply on these pages', 'no violation or no action', 'other']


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
        axes = f.get_variation_axes()
        vals = []
        for a in axes:
            n = a['name'].decode() if isinstance(a['name'], bytes) else a['name']
            vals.append(wt if n == 'Weight' else max(a['minimum'], min(a['maximum'], size / 4 if fam == 'newsreader' else 32)))
        f.set_variation_by_axes(vals)
        _fonts[k] = f
    return _fonts[k]


def day(s):
    y, m, d = s.split('-')
    return f'{MONTHS[int(m) - 1]} {int(d)}, {y}'


def span(dates):
    a, b = min(dates), max(dates)
    return day(a) if a == b else day(a) + LABELS['to'] + day(b)


# ======================= counts: every number on a card comes from here =======================
def mspan(dates):
    """A month-level span for a bar: "Oct. 2020", "Sept.-Dec. 2020", "Sept. 2020-Feb. 2021"."""
    a, b = min(dates)[:7], max(dates)[:7]
    m = lambda s: MONTHS[int(s[5:7]) - 1]
    if a == b:
        return f'{m(a)} {a[:4]}'
    if a[:4] == b[:4]:
        return f'{m(a)}\u2013{m(b)} {a[:4]}'
    return f'{m(a)} {a[:4]}\u2013{m(b)} {b[:4]}'


CAPS = [(6, 6, 8), (6, 5, 8), (5, 5, 8), (5, 4, 8)]   # bars a panel draws before "all other"


def make_counts(emails, caps=CAPS[0]):
    C = []
    add = lambda k, v, status: C.append((k, str(v), status))
    st = lambda rows: 'RULED' if rows and all(r['status'] == 'RULED' for r in rows) else 'PROVISIONAL'
    add('emails', len(emails), st(emails))
    add('span', span([r['sent'] for r in emails]), st(emails))
    add('first_day', day(min(r['sent'] for r in emails)), st(emails))
    add('last_day', day(max(r['sent'] for r in emails)), st(emails))
    for col, cap in zip(('company', 'reported_by', 'answer'), caps):
        n = lambda v: sum(r[col] == v for r in emails)
        cl = sorted({r[col] for r in emails}, key=lambda v: (v in LAST_CLASSES, -n(v), v))
        if col == 'answer':
            cl = [v for v in ANSWER_ACTED + ANSWER_REST if v in cl] + [v for v in cl if v not in ANSWER_ACTED + ANSWER_REST]
        groups = [(v, [r for r in emails if r[col] == v]) for v in cl]
        if len(groups) > cap:
            rest = [r for _, rr in groups[cap - 1:] for r in rr]
            groups = groups[:cap - 1] + [(LABELS['all_other'], rest)]
        for v, rr in groups:
            add(f'{col}:{v}', len(rr), st(rr)); add(f'{col}_span:{v}', mspan([r['sent'] for r in rr]), st(rr))
    acted = [r for r in emails if r['answer'] in ANSWER_ACTED]
    add('acted:together', len(acted), st(acted)); add('acted_span:together', mspan([r['sent'] for r in acted]) if acted else '', st(acted))
    for m in sorted({r['sent'][:7] for r in emails}):
        rr = [r for r in emails if r['sent'][:7] == m]
        add(f'month:{m}', len(rr), st(rr))
    add('first_month', mspan([min(r['sent'] for r in emails)]), st(emails))
    add('last_month', mspan([max(r['sent'] for r in emails)]), st(emails))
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


def fill(template, counts, extra=None):
    d = dict(counts); d.update(extra or {})
    return re.sub(r'\{([^}]+)\}', lambda m: d[m.group(1)], template)


def head(c, cardrow, counts, total_cards, provisional):
    y = 110
    c.text((MARGIN, y), cardrow['kicker'], 'b', SIZE['kicker'], MUTED, 'card.tsv:kicker')
    t = f"{c.n}{LABELS['n_of']}{total_cards}"
    tw = c.d.textlength(t, font=font('b', SIZE['kicker']))
    c.text((W - MARGIN - tw, y), t, 'b', SIZE['kicker'], MUTED, 'label:n_of')
    y += 110
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 40
    if provisional:
        c.text((MARGIN, y), LABELS['provisional'], 'x', SIZE['kicker'], ACCENT_TEXT, 'label:provisional')
        y += 100
    else:
        y += 30
    return y


def foot(c, y, cardrow, counts, extra=None):
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 36
    y = c.wrap(MARGIN, y, fill(cardrow['foot_principle'], counts, extra), 'b', SIZE['small'], SECOND, W - 2 * MARGIN, 1.32, 'card.tsv:foot_principle')
    y = c.wrap(MARGIN, y + 6, fill(cardrow['foot_source'], counts), 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.32, 'card.tsv:foot_source')
    return y


def bars(c, x, y, width, title, items, accent_keys, maxv, title_src):
    """items: [(key, label, value, span)]. A row: the label, its time span after it (or under it when the line is full),
    then the bar on the scale of the whole count with its value at the end."""
    if title:
        c.text((x, y), title, 'b', SIZE['panel'], MUTED, title_src)
        y += 100
    fb, fs = font('x', SIZE['bar']), font('r', SIZE['small'])
    for item in items:
        key, label, value, sp = item[:4]
        col = key.split(':')[0]
        lab_src = item[4] if len(item) > 4 else ('label:all_other' if label == LABELS['all_other'] else f'emails.tsv:{key}')
        x1, _ = c.text((x, y), label, 'x', SIZE['bar'], INK, lab_src)
        sw = c.d.textlength(sp, font=fs)
        if x1 + 30 + sw <= x + width:
            c.text((x + width - sw, y + 4), sp, 'r', SIZE['small'], MUTED, f"count:{col}_span:{key.split(':', 1)[1]}")
        else:
            y += 84
            c.text((x, y), sp, 'r', SIZE['small'], MUTED, f"count:{col}_span:{key.split(':', 1)[1]}")
        y += 96
        tw = width - 200
        bw = max(8, int(tw * value / maxv))
        c.rect((x, y, x + tw, y + 40), HAIR, 'track', key)
        c.rect((x, y, x + bw, y + 40), ACCENT if key in accent_keys else INK, 'bar', f'{key} value={value}')
        c.text((x + tw + 24, y - 18), str(value), 'x', SIZE['bar'], ACCENT_TEXT if key in accent_keys else INK, f'count:{key}', f'C.{key}')
        y += 84
    return y


def card_count(cardrow, counts, total_cards, provisional):
    c = Card(1, 'card_1_the_count.png', MAXH + 1200)
    y = head(c, cardrow, counts, total_cards, provisional)
    y = c.wrap(MARGIN, y, fill(cardrow['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08, 'card.tsv:headline', 'C.emails')
    y = c.wrap(MARGIN, y + 20, fill(cardrow['sub'], counts), 'r', SIZE['sub'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:sub')
    y += 40
    # the number
    c.rect((MARGIN, y + 40, MARGIN + 16, y + 300), ACCENT, 'number_bar')
    x1, _ = c.text((MARGIN + 60, y - 20), counts['emails'], 'N', SIZE['number'], INK, 'count:emails', 'C.emails')
    c.wrap(x1 + 60, y + 90, fill(cardrow['number_label'], counts), 'b', SIZE['label'], SECOND, W - MARGIN - x1 - 60, 1.25, 'card.tsv:number_label')
    y += 350
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 50
    maxv = int(counts['emails'])   # every bar on the scale of the whole count
    its = lambda col: [(k, k.split(':', 1)[1], int(counts[k]), counts[f'{col}_span:' + k.split(':', 1)[1]]) for k in counts if k.startswith(col + ':')]
    comp = its('company')
    acc = {max(comp, key=lambda t: t[2])[0]}
    colw = (W - 2 * MARGIN - 120) // 2
    yl = bars(c, MARGIN, y, colw, fill(cardrow['panel_company'], counts), comp, acc, maxv, 'card.tsv:panel_company')
    yr = bars(c, MARGIN + colw + 120, y, colw, fill(cardrow['panel_reported'], counts), its('reported_by'), set(), maxv, 'card.tsv:panel_reported')
    y = max(yl, yr) + 30
    y = foot(c, y, cardrow, counts)
    return c, y + 90


def card_answers(cardrow, counts, total_cards, provisional):
    c = Card(2, 'card_2_what_the_companies_answered.png', MAXH + 1200)
    y = head(c, cardrow, counts, total_cards, provisional)
    y = c.wrap(MARGIN, y, fill(cardrow['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08, 'card.tsv:headline', 'C.acted:together')
    y = c.wrap(MARGIN, y + 20, fill(cardrow['sub'], counts), 'r', SIZE['sub'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:sub')
    y += 50
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 50
    maxv = int(counts['emails'])
    its = lambda col: [(k, k.split(':', 1)[1], int(counts[k]), counts[f'{col}_span:' + k.split(':', 1)[1]]) for k in counts if k.startswith(col + ':')]
    colw = (W - 2 * MARGIN - 120) // 2
    c.text((MARGIN, y), fill(cardrow['panel_answer'], counts), 'b', SIZE['panel'], MUTED, 'card.tsv:panel_answer')
    y += 100
    ans = its('answer')
    acted = [a for a in ans if a[1] in ANSWER_ACTED]
    rest = [a for a in ans if a[1] not in ANSWER_ACTED]
    # one bar "the company acted": its parts drawn as segments of one bar, left to right, each named below with its own number
    x, ya = MARGIN, y
    fb, fs = font('x', SIZE['bar']), font('r', SIZE['small'])
    lab = fill(cardrow['sum_label'], counts)
    c.text((x, ya), lab, 'x', SIZE['bar'], ACCENT_TEXT, 'card.tsv:sum_label')
    sp = counts['acted_span:together']
    c.text((x + colw - c.d.textlength(sp, font=fs), ya + 4), sp, 'r', SIZE['small'], MUTED, 'count:acted_span:together')
    ya += 96
    tw = colw - 200
    c.rect((x, ya, x + tw, ya + 40), HAIR, 'track', 'acted:together')
    x0 = x
    for i, (key, label, value, _) in enumerate(acted):
        w_ = max(8, int(tw * value / maxv))
        c.rect((x0, ya, x0 + w_, ya + 40), ACCENT if i % 2 == 0 else ACCENT_TEXT, 'bar', f'{key} value={value} part={i + 1}')
        x0 += w_ + 4
    c.text((x + tw + 24, ya - 18), counts['acted:together'], 'x', SIZE['bar'], ACCENT_TEXT, 'count:acted:together', 'C.acted:together')
    ya += 84
    c.text((x, ya), cardrow['panel_answer_acted'], 'r', SIZE['small'], MUTED, 'card.tsv:panel_answer_acted')
    ya += 92
    for i, (key, label, value, sp_) in enumerate(acted):
        c.rect((x, ya + 22, x + 40, ya + 62), ACCENT if i % 2 == 0 else ACCENT_TEXT, 'swatch', key)
        c.text((x + 64, ya), label, 'b', SIZE['bar'], INK, f'emails.tsv:{key}')
        vw = c.d.textlength(str(value), font=fb)
        c.text((x + colw - vw, ya), str(value), 'x', SIZE['bar'], ACCENT_TEXT, f'count:{key}', f'C.{key}')
        ya += 96
    yb = bars(c, MARGIN + colw + 120, y, colw, '', rest, set(), maxv, 'label:blank')
    y = max(ya, yb) + 30
    y = foot(c, y, cardrow, counts)
    return c, y + 90


# ======================= the cut: rows of the page image, re-broken at gaps between words =======================
_INK, _PAGES = {}, {}


def pieces_of(img, row, scale, maxw):
    if row['page_image'] not in _INK:
        _INK[row['page_image']] = np.asarray(img.convert('L')) < 140
    a = _INK[row['page_image']]
    x0, y0, x1, y1 = (int(row[k]) for k in ('x0', 'y0', 'x1', 'y1'))
    if (x1 - x0) * scale <= maxw:
        return [(x0, x1)]
    ink = a[y0:y1, x0:x1].any(0)
    gaps, run = [], 0
    for i, v in enumerate(ink):
        if not v:
            run += 1
        else:
            if run >= 14:
                gaps.append(x0 + i - run // 2)
            run = 0
    ok = [g for g in gaps if (g - x0) * scale <= maxw and (x1 - g) * scale <= maxw]
    if not ok:
        raise SystemExit(f'cut row {row["row"]}: no gap between words splits it within {maxw}px')
    mid = (x0 + x1) / 2
    g = min(ok, key=lambda g: (abs(g - mid), g))
    return [(x0, g), (g, x1)]


def card_cut(cardrow, rows, counts, total_cards, provisional, scale, dry=False):
    c = Card(3, 'card_3_one_e-mail_on_its_page.png', MAXH + 400)
    y = head(c, cardrow, counts, total_cards, provisional)
    y = c.wrap(MARGIN, y, fill(cardrow['headline'], counts), 'h', SIZE['headline'] - 10, INK, W - 2 * MARGIN, 1.08, 'card.tsv:headline', 'Q.answer Q.forward')
    y = c.wrap(MARGIN, y + 18, fill(cardrow['sub'], counts), 'r', SIZE['small'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:sub', 'P.page')
    y += 40
    sheet_top = y
    inner = W - 2 * MARGIN - 2 * 50
    pages = {}
    yy = y + 50
    prev_block = None
    for r in rows:
        if r['page_image'] not in _PAGES:
            _PAGES[r['page_image']] = Image.open(here(r['page_image'])).convert('RGB')
        img = _PAGES[r['page_image']]
        if prev_block is not None and r['block'] != prev_block:
            yy += 46
        prev_block = r['block']
        y0, y1 = int(r['y0']) - 6, int(r['y1']) + 6
        parts = pieces_of(img, r, scale, inner)
        for i, (px0, px1) in enumerate(parts):
            px0 = px0 - 10 if i == 0 else px0
            px1 = px1 + 10 if i == len(parts) - 1 else px1
            w_, h_ = round((px1 - px0) * scale), round((y1 - y0) * scale)
            if dry:
                yy += h_ + 2
                continue
            reg = img.crop((px0, y0, px1, y1)).resize((w_, h_), Image.LANCZOS)
            x = MARGIN + 50 + (0 if i == 0 else 60)
            if r['mark'] == 'yes':
                arr = np.asarray(reg).astype(np.int16)
                wash = np.array(Image.new('RGB', (1, 1), ACCENT_BG)).reshape(1, 1, 3).astype(np.int16)
                reg = Image.fromarray(np.minimum(arr, wash).astype(np.uint8))
            c.im.paste(reg, (x, yy))
            c.layout.append([3, 'piece', x, yy, x + w_, yy + h_, '', f"{r['page_image']} row={r['row']} part={i + 1} box={px0},{y0},{px1},{y1} scale={scale:.4f} mark={r['mark']}"])
            if r['mark'] == 'yes':
                c.rect((x, yy + h_ - 2, x + w_, yy + h_ + 6), ACCENT, 'underline', f"row={r['row']}")
            yy += h_ + 2
    sheet_bottom = yy + 50
    # the sheet: a hairline frame round the page's own white (drawn under nothing: lines only)
    for box in ((MARGIN, sheet_top, W - MARGIN, sheet_top + 3), (MARGIN, sheet_bottom - 3, W - MARGIN, sheet_bottom),
                (MARGIN, sheet_top, MARGIN + 3, sheet_bottom), (W - MARGIN - 3, sheet_top, W - MARGIN, sheet_bottom)):
        c.rect(box, HAIR, 'frame')
    y = sheet_bottom + 30
    y = c.wrap(MARGIN, y, fill(cardrow['number_label'], counts), 'r', SIZE['small'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:number_label', 'P.page')
    y += 20
    split = any(l[1] == 'piece' and 'part=2' in l[7] for l in c.layout)
    y = foot(c, y, cardrow, counts, {'rebroken': LABELS['rebroken'] if split else ''})
    return c, y + 90


def draw_all(out):
    emails = tsv(here('data', 'input', 'emails.tsv'))
    cards = {r['card']: r for r in tsv(here('data', 'input', 'card.tsv'))}
    rows = tsv(here('data', 'input', 'cut_rows.tsv'))
    N = 3
    for caps in CAPS:
        C = make_counts(emails, caps)
        counts = {k: v for k, v, _ in C}
        provisional = any(s != 'RULED' for _, _, s in C)
        c1, h1 = card_count(cards['1'], counts, N, provisional)
        c2, h2 = card_answers(cards['2'], counts, N, provisional)
        if max(h1, h2) <= MAXH:
            break
    # card 3: the largest scale (in steps of 0.01) that keeps the card within MAXH
    for s in [x / 100 for x in range(180, 100, -1)]:
        _, h3 = card_cut(cards['3'], rows, counts, N, provisional, s, dry=True)
        if h3 <= MAXH:
            break
    c3, h3 = card_cut(cards['3'], rows, counts, N, provisional, s)
    made = []
    for c, h in ((c1, h1), (c2, h2), (c3, h3)):
        im = c.im.crop((0, 0, W, h))
        im.save(os.path.join(out, c.name), format='PNG', optimize=False)
        made.append((c, h))
    w = lambda name, header, rowsout: _write(os.path.join(out, name), header, rowsout)
    w('counts.tsv', ['count', 'value', 'status'], C)
    w('elements.tsv', ['element', 'card', 'picture', 'text', 'claims', 'source', 'font', 'size', 'x0', 'y0', 'x1', 'y1'],
      [e for c, _ in made for e in c.elements])
    w('layout.tsv', ['card', 'kind', 'x0', 'y0', 'x1', 'y1', 'color', 'detail'], [l for c, _ in made for l in c.layout])
    w('cards.tsv', ['card', 'picture', 'kind', 'width', 'height', 'scale_of_the_cut', 'bars_before_all_other'],
      [[1, c1.name, 'count', W, h1, '', ' '.join(map(str, caps))], [2, c2.name, 'count', W, h2, '', ' '.join(map(str, caps))],
       [3, c3.name, 'cut', W, h3, f'{s:.2f}', '']])
    return 0


def _write(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_MINIMAL)
        w.writerow(header)
        for r in rows:
            w.writerow(r)
