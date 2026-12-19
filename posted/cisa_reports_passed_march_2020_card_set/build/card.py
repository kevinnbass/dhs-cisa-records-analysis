#!/usr/bin/env python3
"""card.py: draws the four cards of this folder from its own tables (the look, the type, the bars and the cut engine are those of
the first post's pack, cisa_reports_passed_to_companies_card_set; the count panel, the flow of card 2 and the cuts are this set's).

  python3 -I -B build/build_cards.py --out <folder>      (the one command; it calls draw_all below)

Reads data/input/emails.tsv (one row a distinct e-mail in which CISA passed a report on to a company: the records owner's ruled
table), data/input/card.tsv (the cards' own sentences, with {count} slots), data/input/flow.tsv (card 2's printed times, who wrote
to whom, the words), data/input/cut_rows.tsv (the rows of the page images shown on cards 2 to 4) and pages/.
Writes card_1_when_it_started.png, card_2_one_morning_march_13_2020.png, card_3_the_first_march_3_2020.png,
card_4_march_25_2020_the_state_department_report.png, counts.tsv, elements.tsv, layout.tsv and cards.tsv.
Every word on a card is a cell of data/input/card.tsv or flow.tsv with its slots filled from counts.tsv, a company named in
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
    'election': 'election, Nov. 3, 2020',
    'blank': '',
    'cut_M09': 'Scully, 11:10:08 AM:',   # card 2: our label in the gap before Scully's words (the records owner's wording, round 2)
}
CUT_LABELS = {'M09': 'cut_M09'}   # a group of the cut that opens with this row gets the label of LABELS drawn above it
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



#----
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



#----
# ======================= the cut: rows of the page image, re-broken at gaps between words =======================
INK_LEVEL, PAD, BLOCK_GAP, INDENT, SHEET_X, SHEET_Y = 140, 10, 36, 60, 46, 38
LABEL_H = 72   # the height a label of CUT_LABELS takes in the cut (round 2)
_INK, _PAGES = {}, {}


def page_of(name):
    if name not in _PAGES:
        _PAGES[name] = Image.open(here(name)).convert('RGB')
        _INK[name] = np.asarray(_PAGES[name].convert('L')) < INK_LEVEL
    return _PAGES[name]


def words_of(row):
    """The row's pieces between gaps of at least word_gap blank columns: [(first ink column, column after the last ink)]."""
    page_of(row['page_image'])
    x0, y0, x1, y1 = (int(row[k]) for k in ('x0', 'y0', 'x1', 'y1'))
    cols = np.flatnonzero(_INK[row['page_image']][y0:y1, x0:x1].any(0)) + x0
    cuts = np.flatnonzero(np.diff(cols) > int(row['word_gap']))
    starts = [cols[0]] + [cols[i + 1] for i in cuts]
    ends = [cols[i] + 1 for i in cuts] + [cols[-1] + 1]
    return [(int(a), int(b)) for a, b in zip(starts, ends)]


def groups_of(rows):
    """Rows that run on (one paragraph of the page) make one group; every other row is a group of its own."""
    G = []
    for r in rows:
        if r['runs_on'] == 'yes':
            G[-1].append(r)
        else:
            G.append([r])
    return G


_WORDS = {}


def lines_of(group, scale, maxw):
    """The group's lines: each a list of spans (row, first page column, last page column), in the page's order. A group is broken
    only where the page has a gap between words, into the fewest lines that fit maxw, as even as they come."""
    key = group[0]['row']
    if key not in _WORDS:
        _WORDS[key] = []
        for r in group:
            ww = words_of(r)
            for i, (a, b) in enumerate(ww):   # up to PAD blank columns on each side, never past the middle of a gap
                left = PAD if i == 0 else min(PAD, (a - ww[i - 1][1]) // 2)
                right = PAD if i == len(ww) - 1 else min(PAD, (ww[i + 1][0] - b) // 2)
                _WORDS[key].append((r, i, a - left, b + right))
    W_ = _WORDS[key]
    n = len(W_)

    def spans(i, j):
        out = []
        for r, k, a, b in W_[i:j]:
            if out and out[-1][0] is r:
                out[-1][2] = b
            else:
                out.append([r, a, b])
        return out

    def width(i, j):
        return sum(round((b - a) * scale) for _, a, b in spans(i, j))
    if width(0, n) <= maxw:
        return [spans(0, n)]
    best = {0: (0, 0, None)}
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            w_ = width(i, j) + (INDENT if i and len(group) == 1 else 0)
            if w_ > maxw:
                break
            if i in best:
                c = (best[i][0] + 1, best[i][1] + (maxw - w_) ** 2, i)
                if j not in best or c[:2] < best[j][:2]:
                    best[j] = c
    if n not in best:
        return None   # a word wider than the card at this scale
    cut, j = [], n
    while j:
        cut.append(spans(best[j][2], j)); j = best[j][2]
    return cut[::-1]


def cut_sheet(c, y, n, cardrow, rows, counts, scale, line_gap, dry=False):
    name = c.name
    sheet_top = y
    inner = W - 2 * MARGIN - 2 * SHEET_X
    yy = y + SHEET_Y
    prev_block, split = None, False
    for g in groups_of(rows):
        if prev_block is not None and g[0]['block'] != prev_block:
            yy += BLOCK_GAP
        prev_block = g[0]['block']
        lk = CUT_LABELS.get(g[0]['row'])
        if lk:   # a label of ours, in the caption type and colour, on the card's paper outside the page's white: not part of the page
            if not dry:
                c.text((MARGIN + SHEET_X, yy - 6), LABELS[lk], 'b', SIZE['small'], MUTED, 'label:' + lk)
            yy += LABEL_H
        # one height above and below the baseline for the whole paragraph, so its lines stand evenly
        above = max(int(r['baseline']) - int(r['y0']) for r in g) + 4
        below = max(int(r['y1']) - int(r['baseline']) for r in g) + 4
        if g[0]['mark'] == 'yes':
            below = max(below, 11)   # room for the underline
        h_ = round((above + below) * scale)
        lines = lines_of(g, scale, inner)
        if lines is None:
            return None, MAXH * 9
        split = split or len(lines) != len(g) or len(lines) > 1
        part = {}
        for i, line in enumerate(lines):
            x = MARGIN + SHEET_X + (INDENT if i and len(g) == 1 else 0)
            for r, px0, px1 in line:
                w_ = round((px1 - px0) * scale)
                part[r['row']] = part.get(r['row'], 0) + 1
                if not dry:
                    y0, y1 = int(r['baseline']) - above, int(r['baseline']) + below
                    # a row never shows a pixel outside its own box (the lines of these pages stand close): the band above or
                    # below the box is left white
                    reg = Image.new('RGB', (px1 - px0, y1 - y0), (255, 255, 255))
                    b0, b1 = max(y0, int(r['y0'])), min(y1, int(r['y1']))
                    reg.paste(page_of(r['page_image']).crop((px0, b0, px1, b1)), (0, b0 - y0))
                    reg = reg.resize((w_, h_), Image.LANCZOS)
                    if r['mark'] == 'yes':
                        arr = np.asarray(reg).astype(np.int16)
                        wash = np.array(Image.new('RGB', (1, 1), ACCENT_BG)).reshape(1, 1, 3).astype(np.int16)
                        reg = Image.fromarray(np.minimum(arr, wash).astype(np.uint8))
                    c.im.paste(reg, (x, yy))
                    c.layout.append([n, 'piece', x, yy, x + w_, yy + h_, '', f"{r['page_image']} row={r['row']} part={part[r['row']]} box={px0},{y0},{px1},{y1} scale={scale:.4f} mark={r['mark']}"])
                    if r['mark'] == 'yes':
                        c.rect((x, yy + h_ - 2, x + w_, yy + h_ + 6), ACCENT, 'underline', f"row={r['row']}")
                x += w_
            yy += h_ + line_gap
    sheet_bottom = yy - line_gap + SHEET_Y
    # the sheet: a hairline frame round the page's own white (drawn under nothing: lines only)
    for box in ((MARGIN, sheet_top, W - MARGIN, sheet_top + 3), (MARGIN, sheet_bottom - 3, W - MARGIN, sheet_bottom),
                (MARGIN, sheet_top, MARGIN + 3, sheet_bottom), (W - MARGIN - 3, sheet_top, W - MARGIN, sheet_bottom)):
        c.rect(box, HAIR, 'frame')
    y = sheet_bottom + 30
    y = c.wrap(MARGIN, y, fill(cardrow['number_label'], counts), 'r', SIZE['small'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:number_label', 'P.page')
    y += 20
    y = foot(c, y, cardrow, counts, {'rebroken': LABELS['rebroken'] if split else ''})
    return c, y + 90




# ======================= counts: every number on a card comes from here =======================
ELECTION = '2020-11-03'   # the 2020 general election (a calendar date, not a page's)
WORDS = {i: w for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split())}


def month_list(a, b):
    y, m = int(a[:4]), int(a[5:7]); out = []
    while f'{y}-{m:02d}' <= b:
        out.append(f'{y}-{m:02d}'); m += 1
        if m == 13: y, m = y + 1, 1
    return out


def make_counts(emails):
    C = []
    add = lambda k, v: C.append((k, str(v), 'RULED' if all(r['status'] == 'RULED' for r in emails) else 'PROVISIONAL'))
    add('emails', len(emails))
    first, last = min(r['sent'] for r in emails), max(r['sent'] for r in emails)
    add('first_day', day(first)); add('last_day', day(last))
    add('first_month', mspan([first])); add('last_month', mspan([last]))
    gap = (int(ELECTION[:4]) - int(first[:4])) * 12 + int(ELECTION[5:7]) - int(first[5:7])
    add('months_before_election', WORDS[gap] if first[8:] == ELECTION[8:] else 'REFUSED: not a whole number of months')
    for m in month_list(first[:7], last[:7]):
        add(f'month:{m}', sum(r['sent'][:7] == m for r in emails))
    fm = first[:7]
    mrows = [r for r in emails if r['sent'][:7] == fm]
    add('first_month_senders', len({r['sender'] for r in mrows}))
    add('first_month_sender', ' / '.join(sorted({r['sender'] for r in mrows})))
    for v in sorted({r['answer'] for r in mrows}):
        add(f'first_month_answer:{v}', sum(r['answer'] == v for r in mrows))
    n = lambda v: sum(r['company'] == v for r in emails)
    for v in sorted({r['company'] for r in emails}, key=lambda v: (v in LAST_CLASSES, -n(v), v)):
        rr = [r for r in emails if r['company'] == v]
        add(f'company:{v}', len(rr)); add(f'company_span:{v}', mspan([r['sent'] for r in rr]))
    for d_ in sorted({r['sent'] for r in mrows}):
        add(f'first_month_day:{d_}', sum(r['sent'] == d_ for r in mrows))
    return C


def card_count(cardrow, counts, total_cards, provisional):
    c = Card(1, 'card_1_when_it_started.png', MAXH + 1200)
    y = head(c, cardrow, counts, total_cards, provisional)
    y = c.wrap(MARGIN, y, fill(cardrow['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08, 'card.tsv:headline', 'C.emails C.first_day C.months_before_election')
    y = c.wrap(MARGIN, y + 20, fill(cardrow['sub'], counts), 'r', SIZE['sub'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:sub')
    y += 40
    c.rect((MARGIN, y + 40, MARGIN + 16, y + 300), ACCENT, 'number_bar')
    x1, _ = c.text((MARGIN + 60, y - 20), counts['emails'], 'N', SIZE['number'], INK, 'count:emails', 'C.emails')
    c.wrap(x1 + 60, y + 90, fill(cardrow['number_label'], counts), 'b', SIZE['label'], SECOND, W - MARGIN - x1 - 60, 1.25, 'card.tsv:number_label')
    y += 350
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 50
    # panel A: one column a calendar month, from the first e-mail's month to the last's; a month with none has no column
    c.text((MARGIN, y), fill(cardrow['panel_month'], counts), 'b', SIZE['panel'], MUTED, 'card.tsv:panel_month')
    y += 110
    months = [k.split(':', 1)[1] for k in counts if k.startswith('month:')]
    slot = (W - 2 * MARGIN) // len(months)
    top, hmax = y + 190, 520
    base = top + hmax
    maxv = max(int(counts['month:' + m]) for m in months)
    fv, fm = font('x', SIZE['bar']), font('b', SIZE['small'])
    # the election: a hairline at Nov. 3 inside its month's slot, named at the top
    ei = months.index(ELECTION[:7]) if ELECTION[:7] in months else None
    if ei is not None:
        ex = MARGIN + ei * slot + int(slot * (int(ELECTION[8:]) - 1) / 30)
        c.rect((ex, top - 120, ex + 4, base), MUTED, 'election_line', ELECTION)
        lab = LABELS['election']
        c.text((ex + 22, top - 150), lab, 'b', SIZE['small'], MUTED, 'label:election')
    for i, m in enumerate(months):
        v = int(counts['month:' + m]); x0 = MARGIN + i * slot + 34; x1_ = MARGIN + (i + 1) * slot - 34
        acc = (i == 0)
        if v:
            h = max(10, round(hmax * v / maxv))
            c.rect((x0, base - h, x1_, base), ACCENT if acc else INK, 'column', f'month:{m} value={v}')
            t = str(v); tw = c.d.textlength(t, font=fv)
            c.text(((x0 + x1_ - tw) / 2, base - h - 100), t, 'x', SIZE['bar'], ACCENT_TEXT if acc else INK, f'count:month:{m}', f'C.month:{m}')
        lab = MONTHS[int(m[5:]) - 1]
        tw = c.d.textlength(lab, font=fm)
        c.text(((x0 + x1_ - tw) / 2, base + 24), lab, 'b', SIZE['small'], ACCENT_TEXT if acc else SECOND, f'month:{m}')
    c.rect((MARGIN, base, W - MARGIN, base + 4), HAIR, 'axis')
    # the years under the months
    for yv in sorted({m[:4] for m in months}):
        idx = [i for i, m in enumerate(months) if m[:4] == yv]
        xa = MARGIN + idx[0] * slot + 34
        c.rect((xa, base + 120, MARGIN + (idx[-1] + 1) * slot - 34, base + 123), HAIR, 'year_rule', yv)
        c.text((xa, base + 136), yv, 'r', SIZE['small'], MUTED, f'year:{yv}')
    # the first: named beside its column
    v0 = int(counts['month:' + months[0]])
    h0 = max(10, round(hmax * v0 / maxv))
    c.wrap(MARGIN + slot + 10, base - h0 - 140, fill(cardrow['first_label'], counts), 'x', SIZE['small'], ACCENT_TEXT, 5 * slot, 1.25, 'card.tsv:first_label', 'C.first_day C.month:' + months[0])
    y = base + 250
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 50
    # panel B: by company, two columns
    c.text((MARGIN, y), fill(cardrow['panel_company'], counts), 'b', SIZE['panel'], MUTED, 'card.tsv:panel_company')
    y += 100
    comp = [(k, k.split(':', 1)[1], int(counts[k]), counts['company_span:' + k.split(':', 1)[1]]) for k in counts if k.startswith('company:')]
    half = (len(comp) + 1) // 2
    colw = (W - 2 * MARGIN - 120) // 2
    yl = bars(c, MARGIN, y, colw, '', comp[:half], set(), int(counts['emails']), 'label:blank')
    yr = bars(c, MARGIN + colw + 120, y, colw, '', comp[half:], set(), int(counts['emails']), 'label:blank')
    y = max(yl, yr) + 30
    y = foot(c, y, cardrow, counts)
    return c, y + 90


# ======================= card 2: one morning as a flow by the printed clock, then the cut =======================
def clock(s):
    """minutes after midnight of a printed time "10:41:04 AM" or "11:03 AM"."""
    m = re.match(r'(\d{1,2}):(\d{2})(?::(\d{2}))? (AM|PM)$', s)
    h = int(m.group(1)) % 12 + (12 if m.group(4) == 'PM' else 0)
    return h * 60 + int(m.group(2)) + int(m.group(3) or 0) / 60


def flow(c, y, cardrow, marks):
    """marks: rows of data/input/flow.tsv. One line from the first printed time to the last; a tick at each printed time; each
    event's label (its time as printed, who wrote to whom, the words) above or below the line, in the width flow.tsv gives it,
    so that no two labels meet (the ladder's level L3 checks that no two drawn strings overlap)."""
    c.text((MARGIN, y), cardrow['panel_month'], 'b', SIZE['panel'], MUTED, 'card.tsv:panel_month')
    y += 110
    t = [clock(m['time_printed']) for m in marks]
    t0, t1 = min(t), max(t)
    lx0, lx1 = MARGIN + 40, W - MARGIN - 40
    X = lambda v: lx0 + (lx1 - lx0) * (v - t0) / (t1 - t0)
    # the labels above
    def block(m, x, ytop, below):
        lw = int(m['width'])
        xa = min(max(MARGIN, x - 40), W - MARGIN - lw) if m['align'] == 'left' else max(MARGIN, min(x + 40, W - MARGIN) - lw)
        acc = m['accent'] == 'yes'
        yy = ytop
        c.text((xa, yy), m['time_label'], 'x', SIZE['bar'], ACCENT_TEXT if acc else INK, f"flow.tsv:{m['event']}:time_label", m['claims'])
        yy += 92
        yy = c.wrap(xa, yy, m['who'], 'b', SIZE['small'], MUTED, lw, 1.25, f"flow.tsv:{m['event']}:who", m['claims'])
        yy = c.wrap(xa, yy + 6, m['words'], 'h', 76, INK, lw, 1.12, f"flow.tsv:{m['event']}:words", m['claims'])
        return xa, yy
    ups = [m for m in marks if m['side'] == 'above' and m['label'] == 'yes']; downs = [m for m in marks if m['side'] == 'below' and m['label'] == 'yes']
    # measure the tallest block above with a dry card
    dry = Card(0, 'dry', 3000)
    def height(m):
        lw = int(m['width'])
        d0 = dry.wrap(0, 0, m['who'], 'b', SIZE['small'], MUTED, lw, 1.25, '')
        d1 = dry.wrap(0, 0, m['words'], 'h', 76, INK, lw, 1.12, '')
        return 92 + d0 + 6 + d1
    hup = max(height(m) for m in ups)
    line_y = y + hup + 70
    events = {}
    for m in marks:
        events.setdefault(m['event'], []).append(m)
    for m in ups:
        xs = [X(clock(e['time_printed'])) for e in events[m['event']]]
        xa, yb = block(m, min(xs) if m['align'] == 'left' else max(xs), line_y - 50 - height(m), False)
        c.rect((int(min(xs)) - 2, int(yb + 8), int(min(xs)) + 3, line_y - 6), MUTED, 'leader', m['event'])
    c.rect((lx0, line_y - 3, lx1, line_y + 3), INK, 'line', f"{marks[0]['time_printed']} to {marks[-1]['time_printed']}")
    for m in marks:
        x = int(X(clock(m['time_printed'])))
        acc = m['accent'] == 'yes'
        c.rect((x - 9, line_y - 30, x + 9, line_y + 30), ACCENT if acc else INK, 'tick', f"{m['event']} {m['time_printed']} {m['who_short']}")
    yb_max = line_y
    for m in downs:
        xs = [X(clock(e['time_printed'])) for e in events[m['event']]]
        c.rect((int(min(xs)) - 2, line_y + 34, int(min(xs)) + 3, line_y + 70), MUTED, 'leader', m['event'])
        xa, yb = block(m, min(xs) if m['align'] == 'left' else max(xs), line_y + 76, True)
        yb_max = max(yb_max, yb)
    return yb_max + 20   # round 2: 40 -> 20, room for card 2's label (the flow stands on card 2 only)


def card_cut(n, name, cardrow, rows, counts, total_cards, provisional, scale, line_gap, dry=False, pre=None):
    c = Card(n, name, MAXH + 2400)
    y = head(c, cardrow, counts, total_cards, provisional)
    y = c.wrap(MARGIN, y, fill(cardrow['headline'], counts), 'h', SIZE['headline'] - 10, INK, W - 2 * MARGIN, 1.08, 'card.tsv:headline', cardrow['claims'])
    y = c.wrap(MARGIN, y + 18, fill(cardrow['sub'], counts), 'r', SIZE['small'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:sub', cardrow['claims'])
    y += 34
    if pre:
        c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
        y = pre(c, y + 50)
        y += 10
    return cut_sheet(c, y, n, cardrow, rows, counts, scale, line_gap, dry)


# card, picture, claims of its headline and sub, largest scale tried (hundredths), blank between two lines
CUTS = [(2, 'card_2_one_morning_march_13_2020.png', 'Q10 Q11 Q12 Q13', 245, 4),   # round 2: the gap between lines 12 -> 4, to make room for the label at the same scale
        (3, 'card_3_the_first_march_3_2020.png', 'Q01 Q02 Q03 Q04', 245, 6),
        (4, 'card_4_march_25_2020_the_state_department_report.png', 'Q24 T17', 245, 0)]


def draw_all(out):
    emails = tsv(here('data', 'input', 'emails.tsv'))
    cards = {r['card']: r for r in tsv(here('data', 'input', 'card.tsv'))}
    rows = tsv(here('data', 'input', 'cut_rows.tsv'))
    marks = tsv(here('data', 'input', 'flow.tsv'))
    N = 1 + len(CUTS)
    C = make_counts(emails)
    counts = {k: v for k, v, _ in C}
    if any(v.startswith('REFUSED') for v in counts.values()):
        raise SystemExit('REFUSED: ' + str([k for k, v in counts.items() if v.startswith('REFUSED')]))
    provisional = any(s != 'RULED' for _, _, s in C)
    c1, h1 = card_count(cards['1'], counts, N, provisional)
    made = [(c1, h1)]
    cut_scale = {}
    for n, name, claims, smax, line_gap in CUTS:
        cr = dict(cards[str(n)], claims=claims)
        mine = [r for r in rows if r['card'] == str(n)]
        pre = (lambda c, y, cr=cr: flow(c, y, cr, marks)) if n == 2 else None
        for s in [x / 100 for x in range(smax, 100, -1)]:
            _, h = card_cut(n, name, cr, mine, counts, N, provisional, s, line_gap, dry=True, pre=pre)
            if h <= MAXH:
                break
        c, h = card_cut(n, name, cr, mine, counts, N, provisional, s, line_gap, pre=pre)
        cut_scale[n] = s
        made.append((c, h))
    for c, h in made:
        c.im.crop((0, 0, W, h)).save(os.path.join(out, c.name), format='PNG', optimize=False)
    w = lambda name, header, rowsout: _write(os.path.join(out, name), header, rowsout)
    w('counts.tsv', ['count', 'value', 'status'], C)
    w('elements.tsv', ['element', 'card', 'picture', 'text', 'claims', 'source', 'font', 'size', 'x0', 'y0', 'x1', 'y1'],
      [e for c, _ in made for e in c.elements])
    w('layout.tsv', ['card', 'kind', 'x0', 'y0', 'x1', 'y1', 'color', 'detail'], [l for c, _ in made for l in c.layout])
    w('cards.tsv', ['card', 'picture', 'kind', 'width', 'height', 'scale_of_the_cut'],
      [[1, c1.name, 'count', W, h1, '']] + [[c.n, c.name, 'flow and cut' if c.n == 2 else 'cut', W, h, f'{cut_scale[c.n]:.2f}'] for c, h in made[1:]])
    return 0


def _write(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_MINIMAL)
        w.writerow(header)
        for r in rows:
            w.writerow(r)
