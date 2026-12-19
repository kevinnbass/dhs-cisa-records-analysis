#!/usr/bin/env python3
"""card.py: draws the four cards of this folder from its own tables.

  python3 -I -B build/build_cards.py --out <folder>      (the one command; it calls draw_all below)

Reads data/input/meetings.tsv (every dated meeting of the working group the pages print, with the agency list as printed where the
page prints one), data/input/card.tsv (the cards' own sentences, with {count} slots), data/input/lines.tsv (the lines of the page
images shown on cards 2 to 4, with the stretch of each line that is marked) and pages/. Writes card_1_the_roster.png,
card_2_the_founding_page.png, card_3_the_agenda_of_may_27_2022.png, card_4_the_draft_report.png, counts.tsv, elements.tsv,
layout.tsv, cards.tsv.

Every word on a card is a cell of data/input/card.tsv with its slots filled from counts.tsv, a cell of meetings.tsv, or a name as
an agency list prints it. The crops are the page images' own pixels: each shown line is cut into its words at the page's own word
spaces and the words are set again, in the page's order, on lines that fit the card (the lines re-broken, nothing else changed),
enlarged PIECE_SCALE times. The marks are a translucent highlight multiplied over the marked words and an underline beneath them;
every letter stays as dark as printed. Needs Python 3 with Pillow and numpy; fonts in build/fonts/."""
import csv, os, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# ======================= THE ONE TABLE: colours, type (the project's LOOK.md, sections 2 and 3) =======================
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT = (
    '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20')
HIGHLIGHT = (244, 208, 188)          # multiplied over the marked words: the letters stay as dark as printed
FONT_FILES = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650)}
W, MAXH, MARGIN = 3000, 3750, 135
SIZE = {'kicker': 70, 'headline': 100, 'sub': 70, 'label': 70, 'small': 70, 'panel': 70}
PIECE_SCALE, SHEET_PAD, LINE_GAP, WORD_GAP = 2.0, 40, 30, 9
CARDS = [('1', 'card_1_the_roster.png'), ('2', 'card_2_the_founding_page.png'),
         ('3', 'card_3_the_agenda_of_may_27_2022.png'), ('4', 'card_4_the_draft_report.png')]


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
def names(s):
    return [n.strip() for n in s.split(',') if n.strip()]


def roster(meetings, canceled_too=False):
    """The agency labels of the lists (the names the release prints over the blanked recipients), in order of first appearance,
    and for each the meetings whose list prints it. Card 1 draws the entries not printed as canceled; canceled_too counts all ten."""
    order, on = [], {}
    for m in meetings:
        if m['list_kind'] != 'agency_list' or (m['status'] == 'canceled as printed' and not canceled_too):
            continue
        for n in names(m['list_as_printed']):
            if n not in on:
                order.append(n); on[n] = []
            if m['meeting'] not in on[n]:
                on[n].append(m['meeting'])
    return order, on


def make_counts(meetings):
    """(key, value, file, page, rests_on)."""
    C = []
    held = [m for m in meetings if m['status'] != 'canceled as printed']
    canceled = [m for m in meetings if m['status'] == 'canceled as printed']
    lists = [m for m in held if m['list_kind'] == 'agency_list']
    order, on = roster(meetings)
    F = meetings[0]['file']
    C.append(('meetings', str(len(held)), 'meetings.tsv', '', 'rows of meetings.tsv not printed as canceled: ' + ', '.join(m['meeting'] for m in held)))
    C.append(('canceled', str(len(canceled)), 'meetings.tsv', '', 'rows printed as canceled: ' + ', '.join(m['meeting'] + ' p. ' + m['page'] for m in canceled)))
    C.append(('lists', str(len(lists)), 'meetings.tsv', '', 'meetings whose page prints an agency list: ' + ', '.join(m['meeting'] + ' p. ' + m['page'] for m in lists)))
    C.append(('no_list', str(len(held) - len(lists)), 'meetings.tsv', '', 'meetings whose copy prints mailing lists only: ' +
              ', '.join(m['meeting'] + ' p. ' + m['page'] for m in held if m['list_kind'] == 'mailing_lists_only')))
    C.append(('bodies', str(len(order)), 'meetings.tsv', '', 'distinct agency labels on the lists not printed as canceled: ' + ', '.join(order)))
    every = [n for n in order if len(on[n]) == len(lists)]
    C.append(('on_every_list', str(len(every)), 'meetings.tsv', '', 'labels on all agency lists not printed as canceled: ' + ', '.join(every)))
    labelled = [m for m in meetings if m['list_kind'] == 'agency_list']
    order10, on10 = roster(meetings, canceled_too=True)
    assert order10 == order, 'the canceled entries print a label no other list prints'
    C.append(('labelled', str(len(labelled)), 'meetings.tsv', '', 'dated entries whose page prints agency labels, canceled ones included: ' +
              ', '.join(m['meeting'] + ' p. ' + m['page'] for m in labelled)))
    every10 = [n for n in order10 if len(on10[n]) == len(labelled)]
    C.append(('on_every_labelled', str(len(every10)), 'meetings.tsv', '', 'labels on all ten labelled entries: ' + ', '.join(every10)))
    canc = [m for m in canceled if m['list_kind'] == 'agency_list']
    sets = {frozenset(names(m['list_as_printed'])) for m in canc}
    assert len(canc) == len(canceled) and len(sets) == 1 and set(next(iter(sets))) == set(every) | {'NIST'}, 'canceled lists differ'
    C.append(('canceled_list', str(len(next(iter(sets)))), 'meetings.tsv', '', 'labels on each canceled entry (the same on all three): the '
              + str(len(every)) + ' labels on every list and NIST: ' + ', '.join(names(canc[0]['list_as_printed']))))
    first = next(m for m in meetings if m['list_kind'] == 'agency_list')
    C.append(('first_list', str(len(names(first['list_as_printed']))), F, first['page'], 'agency labels the release prints over the blanked recipients of July 30, 2021'))
    last = lists[-1]
    C.append(('last_list', str(len(set(names(last['list_as_printed'])))), F, last['page'], 'distinct agency labels on the list of Oct. 28, 2022'))
    for n in order:
        C.append(('n_' + re.sub(r'[^A-Za-z]+', '_', n).strip('_'), str(len(on[n])), 'meetings.tsv', '', f'lists not canceled printing {n}: ' + ', '.join(on[n])))
    for n in order10:
        C.append(('all_' + re.sub(r'[^A-Za-z]+', '_', n).strip('_'), str(len(on10[n])), 'meetings.tsv', '', f'labelled entries printing {n}, canceled ones included: ' + ', '.join(on10[n])))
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
        self.elements.append([f'c{self.n}.e{len(self.elements) + 1}', self.n, self.name, s, claims, source, kind, size, x0, y0, x1, y1])
        return x1, y1

    def lines(self, s, kind, size, width):
        f = font(kind, size)
        out, line = [], ''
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


def fill(template, counts):
    d = {k: v for k, v, *_ in counts}
    return re.sub(r'\{([^}]+)\}', lambda m: d[m.group(1)], template)


def slots(template):
    return ' '.join('C.' + k for k in re.findall(r'\{([^}]+)\}', template))


def head(c, row):
    y = 110
    c.text((MARGIN, y), row['kicker'], 'b', SIZE['kicker'], MUTED, 'card.tsv:kicker')
    t = f"{c.n} / {len(CARDS)}"
    tw = c.d.textlength(t, font=font('b', SIZE['kicker']))
    c.text((W - MARGIN - tw, y), t, 'b', SIZE['kicker'], MUTED, 'label:n_of')
    y += 110
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    return y + 70


def foot(c, y, row):
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 36
    if row['foot_principle']:
        y = c.wrap(MARGIN, y, row['foot_principle'], 'b', SIZE['small'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:foot_principle')
    y = c.wrap(MARGIN, y + 6, row['foot_source'], 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.3, 'card.tsv:foot_source')
    return y


# ======================= card 1: the roster =======================
MONTHS = ['Jan.', 'Feb.', 'Mar.', 'Apr.', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def card1(row, meetings, counts, height):
    c = Card(1, CARDS[0][1], height)
    y = head(c, row)
    y = c.wrap(MARGIN, y, fill(row['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08,
               'card.tsv:headline', slots(row['headline']))
    if row['sub']:
        y = c.wrap(MARGIN, y + 30, row['sub'], 'r', SIZE['sub'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:sub', 'Q01')
    y += 40
    c.rect((MARGIN, y, W - MARGIN, y + 3), HAIR, 'rule')
    y += 44
    y = c.wrap(MARGIN, y, row['panel'], 'b', SIZE['panel'], MUTED, W - 2 * MARGIN, 1.25, 'card.tsv:panel')
    y += 20
    held = [m for m in meetings if m['status'] != 'canceled as printed']
    order, on = roster(meetings)
    cochairs = names(row['cochairs'])
    rows_ = cochairs + sorted([n for n in order if n not in cochairs], key=lambda n: (-len(on[n]), order.index(n)))
    assert set(rows_) == set(order) and len(rows_) == len(order)
    label_w, count_w = 640, 230
    gx0, gx1 = MARGIN + label_w, W - MARGIN - count_w
    colw = (gx1 - gx0) / len(held)
    # years over the columns
    years = {}
    for i, m in enumerate(held):
        years.setdefault(m['date'][:4], []).append(i)
    for yr, idx in years.items():
        x0 = gx0 + idx[0] * colw + 8
        c.text((x0, y), yr, 'b', SIZE['label'], MUTED, 'meetings.tsv:date:year')
        c.rect((x0, y + 88, gx0 + (idx[-1] + 1) * colw - 8, y + 91), HAIR, 'rule', 'year ' + yr)
    y += 102
    top_grid = y
    for i, m in enumerate(held):
        cx = gx0 + i * colw
        mx = cx + colw / 2
        for k, s in enumerate((m['month_on_card'], m['day_on_card'])):
            tw = c.d.textlength(s, font=font('b', SIZE['label']))
            c.text((mx - tw / 2, y + k * 84), s, 'b', SIZE['label'], SECOND, f'meetings.tsv:{"month" if k == 0 else "day"}_on_card:{m["meeting"]}')
    t = row['count_head']
    tw = c.d.textlength(t, font=font('b', SIZE['label']))
    c.text((W - MARGIN - tw, y), t, 'b', SIZE['label'], MUTED, 'card.tsv:count_head')
    y += 176
    rh, sq = 70, 46
    grid_top = y
    for j, n in enumerate(rows_):
        if j == len(cochairs):
            c.rect((MARGIN, y + 6, W - MARGIN, y + 9), HAIR, 'rule', 'below the co-chairs')
            y += 22
        col = ACCENT if n in cochairs else INK
        c.text((MARGIN, y - 2), n, 'b' if n in cochairs else 'r', SIZE['label'], ACCENT_TEXT if n in cochairs else INK, f'list name:{n}')
        for i, m in enumerate(held):
            cx = gx0 + i * colw + (colw - sq) / 2
            if m['list_kind'] != 'agency_list':
                continue
            if m['meeting'] in on[n]:
                c.rect((cx, y + 10, cx + sq, y + 10 + sq), col, 'mark', f'{n} {m["meeting"]} p. {m["page"]}')
            else:
                c.rect((cx + sq / 2 - 10, y + 10 + sq / 2 - 2, cx + sq / 2 + 10, y + 10 + sq / 2 + 2), HAIR, 'dash', f'{n} not on {m["meeting"]}')
        k = 'n_' + re.sub(r'[^A-Za-z]+', '_', n).strip('_')
        v = dict((a, b) for a, b, *_ in counts)[k]
        tw = c.d.textlength(v, font=font('x', SIZE['label']))
        c.text((W - MARGIN - tw - 20, y - 2), v, 'x', SIZE['label'], col, f'count:{k}', f'C.{k}')
        y += rh
    grid_bot = y
    # the copies that print mailing lists only: a soft band, drawn under nothing
    for i, m in enumerate(held):
        if m['list_kind'] == 'mailing_lists_only':
            cx = gx0 + i * colw
            c.rect((cx + 10, grid_top, cx + colw - 10, grid_bot), PANEL, 'band', f'{m["meeting"]}: mailing lists only, p. {m["page"]}')
    # redraw nothing on the band: marks are never drawn there (list_kind), so the band stands empty
    y += 22
    c.rect((MARGIN, y + 12, MARGIN + 52, y + 64), PANEL, 'key', 'band')
    y = c.wrap(MARGIN + 90, y, fill(row['legend_band'], counts), 'r', SIZE['small'], SECOND, W - 2 * MARGIN - 90, 1.3, 'card.tsv:legend_band', slots(row['legend_band']))
    y += 10
    y = c.wrap(MARGIN + 90, y, fill(row['legend_canceled'], counts), 'r', SIZE['small'], SECOND, W - 2 * MARGIN - 90, 1.3, 'card.tsv:legend_canceled', slots(row['legend_canceled']))
    y += 40
    y = foot(c, y, row)
    return c, y + 90


# ======================= cards 2 to 4: crops of the page images, lines re-broken =======================
_pages = {}


def page_image(rel):
    if rel not in _pages:
        _pages[rel] = Image.open(here(rel)).convert('RGB')
    return _pages[rel]


def words_of(r):
    """The words of one shown line: runs of ink between gaps of at least WORD_GAP blank columns of the page."""
    x0, y0, x1, y1 = (int(r[k]) for k in ('x0', 'y0', 'x1', 'y1'))
    a = np.asarray(page_image(r['page_image']).crop((x0, y0, x1, y1)))[:, :, 0] < 150
    col = a.any(0)
    out, start, gap = [], None, 0
    for x in range(len(col) + 1):
        on = x < len(col) and col[x]
        if on:
            if start is None:
                start = x
            gap = 0
            end = x
        elif start is not None:
            gap += 1
            if gap >= WORD_GAP or x == len(col):
                out.append((x0 + start, x0 + end + 1)); start = None
    rows = a.sum(1)
    base = y0 + int(np.flatnonzero(rows >= 0.3 * rows.max())[-1]) + 1
    return out, base


def put_lines(c, y, cut, rows):
    """Sets the words of the rows of one cut on a sheet the width of the card, in the page's order; a row whose para differs from
    the row before begins a new line. Returns the bottom of the sheet."""
    s = PIECE_SCALE
    width = W - 2 * MARGIN - 2 * SHEET_PAD
    items, prev = [], None
    for r in rows:
        ws, base = words_of(r)
        mx0, mx1 = (int(r['mark_x0']), int(r['mark_x1'])) if r['mark_x0'] else (None, None)
        for k, (a, b) in enumerate(ws):
            items.append({'r': r, 'x0': a, 'x1': b, 'base': base, 'above': base - int(r['y0']), 'below': int(r['y1']) - base,
                          'mark': mx0 is not None and a >= mx0 - 2 and b <= mx1 + 2,
                          'new': k == 0 and (prev is None or r['para'] != prev['para']),
                          'join': k == 0 and prev is not None and r['para'] == prev['para']})
        prev = r
    # flow
    lines, cur, cw = [], [], 0
    for it in items:
        w = (it['x1'] - it['x0']) * s
        if cur and it['new']:
            lines.append(cur); cur, cw = [], 0
        if not cur:
            sp = 0
        elif it['r'] is cur[-1]['r']:
            sp = (it['x0'] - cur[-1]['x1']) * s          # the page's own space between the two words
        else:
            sp = 12 * s                                  # a line of the page ends: one word space
        if cur and cw + sp + w > width:
            lines.append(cur); cur, cw, sp = [], 0, 0
        it['gap_before'] = sp
        cur.append(it); cw += sp + w
    if cur:
        lines.append(cur)
    top = y
    yy = y + SHEET_PAD
    placed = []
    for ln in lines:
        above = max(it['above'] for it in ln) * s
        below = max(it['below'] for it in ln) * s
        xx = MARGIN + SHEET_PAD
        for k, it in enumerate(ln):
            if k:
                xx += it['gap_before']
            w = round((it['x1'] - it['x0']) * s)
            placed.append((it, round(xx), round(yy + above)))
            xx += w
        yy += above + below + LINE_GAP
    bottom = round(yy - LINE_GAP + SHEET_PAD)
    c.rect((MARGIN, top, W - MARGIN, bottom), PANEL, 'mat', f'cut {cut}')
    c.rect((MARGIN + 10, top + 10, W - MARGIN - 10, bottom - 10), '#ffffff', 'sheet', f'cut {cut}')
    c.layout.append([c.n, 'cut', MARGIN + 10, top + 10, W - MARGIN - 10, bottom - 10, '',
                     f'cut {cut}: lines.tsv rows ' + ', '.join(r['row'] for r in rows) + f'; words re-set in order; scale {s:.3f}'])
    runs = []
    for it, xx, base in placed:
        r = it['r']
        h0, h1 = it['above'], it['below']
        im = page_image(r['page_image']).crop((it['x0'], it['base'] - h0, it['x1'], it['base'] + h1))
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        if it['mark']:
            a = np.asarray(im).astype(np.float32) * (np.array(HIGHLIGHT, np.float32) / 255.0)
            im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        y_top = round(base - h0 * s)
        c.im.paste(im, (xx, y_top))
        c.layout.append([c.n, 'piece', xx, y_top, xx + im.width, y_top + im.height, '',
                         f"cut {cut} row {r['row']}: {r['page_image']} {it['x0']},{it['base'] - h0},{it['x1']},{it['base'] + h1}"])
        if it['mark']:
            if runs and runs[-1][3] == base and xx - runs[-1][1] <= 12 * s * 2 + 4:
                runs[-1][1] = xx + im.width
            else:
                runs.append([xx, xx + im.width, y_top, base, round(base + h1 * s)])
    for x0, x1, yt, base, yb in runs:
        # the highlight runs on between marked words; the underline sits under the line's lowest ink
        seg = c.im.crop((x0, yt, x1, yb))
        a = np.asarray(seg).astype(np.float32)
        white = (a.min(2) > 235)[:, :, None]
        a = np.where(white, a * (np.array(HIGHLIGHT, np.float32) / 255.0), a)
        c.im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (x0, yt))
        c.layout.append([c.n, 'highlight', x0, yt, x1, yb, '#f4d0bc', f'cut {cut}, multiplied'])
        c.rect((x0, yb + 2, x1, yb + 8), ACCENT, 'underline', f'cut {cut}')
    return bottom


def crop_card(n, row, counts, height):
    c = Card(int(n), CARDS[int(n) - 1][1], height)
    y = head(c, row)
    y = c.wrap(MARGIN, y, fill(row['headline'], counts), 'h', SIZE['headline'], INK, W - 2 * MARGIN, 1.08,
               'card.tsv:headline', slots(row['headline']))
    if row['sub']:
        y = c.wrap(MARGIN, y + 30, fill(row['sub'], counts), 'r', SIZE['sub'], SECOND, W - 2 * MARGIN, 1.3, 'card.tsv:sub', slots(row['sub']))
    y += 50
    allrows = tsv(here('data', 'input', 'lines.tsv'))
    for cut in row['cuts'].split(','):
        rows = [r for r in allrows if r['cut'] == cut]
        y = put_lines(c, y, cut, rows)
        y = c.wrap(MARGIN, y + 22, row['cut_label_' + cut], 'r', SIZE['small'], MUTED, W - 2 * MARGIN, 1.3, 'card.tsv:cut_label_' + cut)
        y += 50
    y = foot(c, y, row)
    return c, y + 90


def write_tsv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(header) + '\n')
        for r in rows:
            f.write('\t'.join(str(v) for v in r) + '\n')


def draw_all(out):
    meetings = tsv(here('data', 'input', 'meetings.tsv'))
    rows = {r['card']: r for r in tsv(here('data', 'input', 'card.tsv'))}
    counts = make_counts(meetings)
    cards = []
    for n, _ in CARDS:
        fn = (lambda r, h: card1(r, meetings, counts, h)) if n == '1' else (lambda r, h, n=n: crop_card(n, r, counts, h))
        _, h = fn(rows[n], MAXH + 3000)       # a dry pass measures the height
        h = max(h, 2400)
        c, h2 = fn(rows[n], h)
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
