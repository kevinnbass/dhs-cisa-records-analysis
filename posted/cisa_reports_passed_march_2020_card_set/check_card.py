#!/usr/bin/env python3
"""check_card.py: the checks of this card set (CHECKS.md; the first post's checks, fitted to this set's flow card and March 2020 notice). Reads only this folder; writes nothing.

  python3 -I -B check_card.py              # one line a check, last line `<n> failures`; exit 0 only with 0 failures
  python3 -I -B check_card.py --measure    # prints the phone-width measure of every line of the cuts (c12)
  python3 -I -B check_card.py --control    # plants a fault of each kind in a copy held in memory; each must be reported
Needs Python 3 with Pillow and numpy."""
import copy, csv, hashlib, json, os, re, sys
import numpy as np
from PIL import Image
csv.field_size_limit(10 ** 9)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'build'))
import card  # noqa: E402

NOTICE = lambda r: r['what'].startswith('the notice')          # a row of CISA's notice
FORWARD = lambda r: r['what'].startswith(('Scully to Facebook', 'Scully to Google'))   # a row of a forward to a company
PRIVATE = re.compile(r'twitter\.com/(?!\[)[A-Za-z0-9_]{2,}|instagram\.com/p/[A-Za-z0-9_-]+|/status/\d{6,}')


def norm(t):
    t = t.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', t).strip()


def tsv(*p, quoting=csv.QUOTE_NONE):
    with open(os.path.join(HERE, *p), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=quoting))


def load():
    S = dict(emails=tsv('data', 'input', 'emails.tsv'), cardtsv=tsv('data', 'input', 'card.tsv'), cut_rows=tsv('data', 'input', 'cut_rows.tsv'), flow=tsv('data', 'input', 'flow.tsv'),
             counts=tsv('counts.tsv', quoting=csv.QUOTE_MINIMAL), claims=tsv('claims.tsv'), elements=tsv('elements.tsv', quoting=csv.QUOTE_MINIMAL),
             layout=tsv('layout.tsv', quoting=csv.QUOTE_MINIMAL), cards=tsv('cards.tsv', quoting=csv.QUOTE_MINIMAL), pages=tsv('data', 'pages.tsv'),
             sums=[l.rstrip('\n').split('  ', 1) for l in open(os.path.join(HERE, 'SHA256SUMS.txt'), encoding='utf-8') if l.strip()])
    S['files'] = {f: hashlib.sha256(open(os.path.join(HERE, f), 'rb').read()).hexdigest() for _, f in S['sums'] if os.path.exists(os.path.join(HERE, f))}
    S['images'] = {p['image_in_this_folder']: hashlib.sha256(open(os.path.join(HERE, p['image_in_this_folder']), 'rb').read()).hexdigest() for p in S['pages']}
    S['pix'] = {c['picture']: np.asarray(Image.open(os.path.join(HERE, c['picture'])).convert('RGB')).copy() for c in S['cards']}
    S['texts'] = {f: open(os.path.join(HERE, f), encoding='utf-8', errors='replace').read() for f in
                  [os.path.relpath(x, HERE) for x in __import__('glob').glob(os.path.join(HERE, '**', '*'), recursive=True)]
                  if os.path.isfile(os.path.join(HERE, f)) and f.endswith(('.tsv', '.md', '.txt', '.py'))}
    return S


def checks(S):
    F = []
    # c1
    bad = [f for h, f in S['sums'] if S['files'].get(f) != h]
    F.append(('c1', bad))
    # c2
    got = [(k, v, s) for k, v, s in card.make_counts(S['emails'])]
    have = [(r['count'], r['value'], r['status']) for r in S['counts']]
    bad = [] if got == have else [f'counts.tsv differs from a recount ({len(have)} rows; first difference {next((a, b) for a, b in zip(got + [None] * 99, have + [None] * 99) if a != b)})']
    bad += [r['email_id'] for r in S['emails'] if not r['first_place'] or r['status'] not in ('PROVISIONAL', 'RULED')]
    F.append(('c2', bad))
    # c3
    text = {(p['file'], p['page']): norm(json.loads(p['file_text_as_json_string'])) for p in S['pages']}
    bad, pos = [], {}
    for c in S['claims']:
        if c['kind'] != 'quote_piece': continue
        t = text.get((c['file'], c['page']))
        base = c['id'].split('.')[0]
        start = pos.get(base, 0)
        i = -1 if t is None else t.find(norm(c['value']), start)
        if i < 0: bad.append(f"{c['id']} not on {c['file']} p. {c['page']}")
        else: pos[base] = i + 1
    F.append(('c3', bad))
    # c4
    counts = {r['count']: r['value'] for r in S['counts']}
    srcs = {}
    for r in S['cardtsv']:
        for k, v in r.items():
            if k != 'card':
                try: srcs[('card.tsv:' + k, r['card'])] = card.fill(v, counts, {'rebroken': card.LABELS['rebroken']})
                except KeyError: srcs[('card.tsv:' + k, r['card'])] = v
                srcs[('card.tsv:' + k + ':plain', r['card'])] = card.fill(v, counts, {'rebroken': ''}) if '{rebroken}' in v else srcs[('card.tsv:' + k, r['card'])]
    bad = []
    for e in S['elements']:
        s, t = e['source'], e['text']
        if s.startswith('card.tsv'):
            ok = norm(t) in norm(srcs.get((s, e['card']), '')) or norm(t) in norm(srcs.get((s + ':plain', e['card']), ''))
        elif s.startswith('count:'):
            ok = counts.get(s[6:]) == t
        elif s.startswith('emails.tsv:'):
            col, val = s[11:].split(':', 1)
            ok = t == val and any(r[col] == val for r in S['emails'])
        elif s.startswith('label:'):
            ok = t == card.LABELS.get(s[6:]) or (s == 'label:n_of' and re.fullmatch(r'\d+ / \d+', t))
        elif s.startswith('flow.tsv:'):
            _, ev, col = s.split(':')
            ok = any(norm(t) in norm(m[col]) for m in S['flow'] if m['event'] == ev)
        elif s.startswith('month:'):
            ok = t == card.MONTHS[int(s[-2:]) - 1] and ('month:' + s[6:]) in counts
        elif s.startswith('year:'):
            ok = t == s[5:] and any(k.startswith('month:' + s[5:]) for k in counts)
        else:
            ok = False
        if not ok: bad.append(f"{e['element']} {t[:40]!r} not in {s}")
    F.append(('c4', bad))
    # c5
    vals = set(counts.values())
    bad = []
    for e in S['elements']:
        if e['card'] != '1' or not e['source'].startswith(('count:', 'card.tsv')): continue
        for n in re.findall(r'\d+(?:,\d{3})*', e['text']):
            if e['source'].startswith('count:') and e['text'] not in vals: bad.append(f"{e['element']} {e['text']}")
            elif e['source'].startswith('card.tsv') and not any(n in v for v in vals) and n not in ('2020', '18', '2026', '47', '19,955'):
                bad.append(f"{e['element']} number {n} not a count")
    F.append(('c5', bad))
    # c6 and c7
    bad, rows_drawn, covered = [], set(), {}
    pages_img = {}
    for l in S['layout']:
        if l['kind'] != 'piece': continue
        m = re.match(r'(\S+) row=(\S+) part=(\d+) box=(\d+),(\d+),(\d+),(\d+) scale=([\d.]+) mark=(\w+)', l['detail'])
        img, row, part, x0, y0, x1, y1, sc, mark = m.groups()
        rows_drawn.add((l['card'], row))
        covered.setdefault((l['card'], row), []).append((int(x0), int(y0), int(x1), int(y1)))
        if img not in pages_img: pages_img[img] = Image.open(os.path.join(HERE, img)).convert('RGB')
        X0, Y0, X1, Y1 = (int(l[k]) for k in ('x0', 'y0', 'x1', 'y1'))
        rr = [r for r in S['cut_rows'] if r['row'] == row]   # the row's own box: nothing outside it is shown (white above or below)
        if not rr: bad.append(f'piece {row} has no row in cut_rows.tsv'); continue
        rr = rr[0]
        reg = Image.new('RGB', (int(x1) - int(x0), int(y1) - int(y0)), (255, 255, 255))
        b0, b1 = max(int(y0), int(rr['y0'])), min(int(y1), int(rr['y1']))
        reg.paste(pages_img[img].crop((int(x0), b0, int(x1), b1)), (0, b0 - int(y0)))
        reg = reg.resize((X1 - X0, Y1 - Y0), Image.LANCZOS)
        a = np.asarray(reg).astype(np.int16)
        if mark == 'yes':
            a = np.minimum(a, np.array(Image.new('RGB', (1, 1), card.ACCENT_BG)).reshape(1, 1, 3).astype(np.int16))
        drawn = S['pix'][[c['picture'] for c in S['cards'] if c['card'] == l['card']][0]][Y0:Y1, X0:X1].astype(np.int16)
        if drawn.shape != a.shape or (np.abs(drawn - a) > 0).any():
            # an underline may stand over the piece's last two rows: compare above it
            if not (drawn.shape == a.shape and mark == 'yes' and (np.abs(drawn[:-2] - a[:-2]) > 0).sum() == 0):
                bad.append(f'piece {row} part {part} differs from its page region')
    F.append(('c6', bad))
    # c7: every row named for a card is drawn on it; a card that shows a forward to a company shows its notice whole: both
    # paragraphs, seven printed lines (the March 2020 notice has two paragraphs), from the same page as the forward
    need = {(r['card'], r['row']) for r in S['cut_rows']}
    fwd = {(r['card'], r['page_image']) for r in S['cut_rows'] if FORWARD(r)}
    bad = sorted(map(str, need - rows_drawn))
    for c, pg in sorted(fwd):
        nrows = [r for r in S['cut_rows'] if r['card'] == c and NOTICE(r) and r['page_image'] == pg]
        paras = {r['what'].split(',')[1].strip() for r in nrows}
        if len(nrows) != 7 or paras != {'first paragraph', 'second paragraph'}: bad.append(f'card {c}: the notice is not whole ({len(nrows)} lines, {sorted(paras)})')
    F.append(('c7', bad + ([] if fwd else ['no forward rows in cut_rows.tsv'])))
    # c11: re-breaking a row loses no ink: every dark column of the row stands in one of its pieces, and in one only
    bad = []
    for r in S['cut_rows']:
        img = pages_img.get(r['page_image'])
        if img is None: bad.append(f"{r['row']} page not drawn"); continue
        x0, y0, x1, y1 = (int(r[k]) for k in ('x0', 'y0', 'x1', 'y1'))
        ink = np.flatnonzero((np.asarray(img.convert('L').crop((x0, y0, x1, y1))) < card.INK_LEVEL).any(0)) + x0
        pcs = covered.get((r['card'], r['row']), [])
        n = sum(((ink >= a) & (ink < c)).astype(int) for a, b, c, d in pcs) if pcs else np.zeros(len(ink), int)
        if (n != 1).any() or any(b > y0 or d < y1 for a, b, c, d in pcs): bad.append(f"{r['row']}: {int((n != 1).sum())} columns of ink not drawn once")
    F.append(('c11', bad))
    # c12: at 390 wide every line of a cut stands 11 pixels or more from the next, baseline to baseline, and its letters' x-height is 5 or more
    F.append(('c12', [m['say'] for m in phone_measure(S['layout'], S['cut_rows'], S['pix'], {c['card']: c['picture'] for c in S['cards']}) if not m['ok']]))
    # c8
    F.append(('c8', [f'{f}: {m.group(0)}' for f, t in S['texts'].items() if f != 'check_card.py' for m in PRIVATE.finditer(t)]))
    # c9
    F.append(('c9', [p['image_in_this_folder'] for p in S['pages'] if S['images'][p['image_in_this_folder']] != p['sha256_of_the_image']]))
    # c10
    F.append(('c10', [c['picture'] for c in S['cards'] if S['pix'][c['picture']].shape[0] > 1.25 * S['pix'][c['picture']].shape[1]]))
    return F


PHONE, MIN_PITCH, MIN_XHEIGHT = 390 / 3000, 11.0, 5.0


def phone_measure(layout, cut_rows, pix, picture_of):
    """One dict a piece of a cut: its x-height (the commonest height of the letters that stand on the baseline, read on the
    drawn picture) and the distance from its baseline to the nearest baseline below it, both in pixels at 390 wide."""
    base = {r['row']: int(r['baseline']) for r in cut_rows}
    P = []
    for l in layout:
        if l['kind'] != 'piece' or not any(f'row={r} ' in l['detail'] for r in base): continue   # a row missing from the table is c7's to report
        row, y0, sc = re.search(r'row=(\S+) ', l['detail']).group(1), int(re.search(r'box=\d+,(\d+)', l['detail']).group(1)), float(re.search(r'scale=([\d.]+)', l['detail']).group(1))
        P.append(dict(card=l['card'], row=row, part=re.search(r'part=(\d+)', l['detail']).group(1), x0=int(l['x0']), y0=int(l['y0']), x1=int(l['x1']), y1=int(l['y1']), b=int(l['y0']) + (base[row] - y0) * sc))
    out = []
    for p in P:
        a = pix[picture_of[p['card']]][p['y0']:p['y1'] - 3, p['x0']:p['x1']].astype(int)   # without the last rows, where an underline may stand
        ink = a.sum(2) < 3 * card.INK_LEVEL
        cols = ink.any(0); ed = np.flatnonzero(np.diff(np.concatenate([[0], cols.astype(int), [0]])))
        hs = []
        for s, e in zip(ed[::2], ed[1::2]):
            ys = np.flatnonzero(ink[:, s:e].any(1)); foot = p['y0'] + ys[-1] + 1
            h = ys[-1] + 1 - ys[0]
            if abs(foot - p['b']) <= 5 and h >= 20 and e - s >= 12: hs.append(h)
        # the x-height is the lowest of the two heights letters come in: the commonest height among the lower half of the spread
        x = 0.0
        if hs:
            mid = (min(hs) + max(hs)) / 2 if max(hs) > 1.25 * min(hs) else max(hs) + 1
            x = float(np.median([h for h in hs if h <= mid]))
        nxt = [q['b'] for q in P if q['card'] == p['card'] and q['b'] > p['b'] + 20]
        pitch = (min(nxt) - p['b']) * PHONE if nxt else None
        xh = x * PHONE
        ok = xh >= MIN_XHEIGHT and (pitch is None or pitch >= MIN_PITCH)
        out.append(dict(card=p['card'], row=p['row'], part=p['part'], pitch=pitch, xheight=xh, ok=ok, letters=len(hs),
                        say=f"card {p['card']} {p['row']}.{p['part']}: {'-' if pitch is None else f'{pitch:.1f}'} to the next line, x-height {xh:.2f}"))
    return out


def report(F, quiet=False):
    n = 0
    for name, bad in F:
        n += bool(bad)
        if not quiet: print(f"{name}: {'ok' if not bad else 'FAIL ' + '; '.join(map(str, bad[:4]))}")
    return n


def control(S):
    plants = []
    def plant(name, check, f):
        T = {k: dict(v) if k == 'pix' else copy.deepcopy(v) for k, v in S.items()}; f(T);   # the pictures are shared; a plant that changes one copies it first
        got = dict(checks(T))[check]
        plants.append((name, bool(got)))
    plant('a sha line that does not hold', 'c1', lambda T: T['sums'].append(['0' * 64, 'LIMITS.md']))
    plant('a count changed', 'c2', lambda T: T['counts'][0].__setitem__('value', str(int(T['counts'][0]['value']) + 1)))
    plant('a word of a quotation changed', 'c3', lambda T: [c.__setitem__('value', c['value'].replace('Twitter', 'Facebook')) for c in T['claims'] if c['id'] == 'Q01.1'])
    plant('a drawn string unlike its source', 'c4', lambda T: T['elements'][2].__setitem__('text', T['elements'][2]['text'] + ' never'))
    plant('a drawn number not a count', 'c5', lambda T: [e.__setitem__('text', '103') for e in T['elements'] if e['source'] == 'count:emails'][:1])
    def px(T):
        l = [l for l in T['layout'] if l['kind'] == 'piece'][3]
        p = [c['picture'] for c in T['cards'] if c['card'] == l['card']][0]   # the piece's own card
        T['pix'][p] = T['pix'][p].copy(); T['pix'][p][int(l['y0']) + 5, int(l['x0']) + 5] = [255, 0, 0]
    plant('a pixel of a piece changed', 'c6', px)
    plant('a row of the notice left out', 'c7', lambda T: T.__setitem__('layout', [l for l in T['layout'] if 'row=H06 ' not in l['detail']]))
    plant('a paragraph of the notice left out of the table', 'c7', lambda T: T.__setitem__('cut_rows', [r for r in T['cut_rows'] if not (NOTICE(r) and 'second paragraph' in r['what'] and r['card'] == '4')]))
    broken = next(re.search(r'row=(\S+) part=2 ', l['detail']).group(1) for l in S['layout'] if ' part=2 ' in l['detail'])
    plant('a part of a re-broken row left out', 'c11', lambda T: T.__setitem__('layout', [l for l in T['layout'] if f'row={broken} part=2 ' not in l['detail']]))
    plant('a drawn flow label unlike flow.tsv', 'c4', lambda T: [e.__setitem__('text', 'It was removed.') for e in T['elements'] if e['source'] == 'flow.tsv:E3:words'][:1])
    def small(T):   # card 4 as if it were drawn at seven tenths of its size
        p = [c['picture'] for c in T['cards'] if c['card'] == '4'][0]
        im = Image.fromarray(T['pix'][p]); T['pix'][p] = np.asarray(im.resize((im.width * 7 // 10, im.height * 7 // 10), Image.LANCZOS))
        for l in T['layout']:
            if l['card'] == '4' and l['kind'] == 'piece':
                for k in ('x0', 'y0', 'x1', 'y1'): l[k] = str(round(int(l[k]) * 0.7))
                l['detail'] = re.sub(r'scale=([\d.]+)', lambda m: f'scale={float(m.group(1)) * 0.7:.4f}', l['detail'])
    plant('a cut too small to read at 390 wide', 'c12', small)
    plant('a reported post in a table', 'c8', lambda T: T['texts'].__setitem__('data/x.tsv', 'https://twitter.com/someone/status/1333885769493131269'))
    plant('a page image sha changed', 'c9', lambda T: T['pages'][0].__setitem__('sha256_of_the_image', '0' * 64))
    plant('a picture too tall', 'c10', lambda T: T['pix'].__setitem__(T['cards'][0]['picture'], np.zeros((3800, 3000, 3), np.uint8)))
    for name, ok in plants: print(f"control {'reported' if ok else 'MISSED'}: {name}")
    missed = sum(not ok for _, ok in plants)
    print(f'{len(plants) - missed} of {len(plants)} plants reported')
    return missed


if __name__ == '__main__':
    S = load()
    if '--control' in sys.argv:
        sys.exit(1 if control(S) else 0)
    if '--measure' in sys.argv:
        for m in phone_measure(S['layout'], S['cut_rows'], S['pix'], {c['card']: c['picture'] for c in S['cards']}): print(m['say'], 'ok' if m['ok'] else 'TOO SMALL')
        sys.exit(0)
    n = report(checks(S))
    print(f'{n} failures')
    sys.exit(1 if n else 0)
