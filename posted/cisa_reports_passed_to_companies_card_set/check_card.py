#!/usr/bin/env python3
"""check_card.py: the checks of this card set (CHECKS.md). Reads only this folder; writes nothing.

  python3 -I -B check_card.py              # one line a check, last line `<n> failures`; exit 0 only with 0 failures
  python3 -I -B check_card.py --control    # plants a fault of each kind in a copy held in memory; each must be reported
Needs Python 3 with Pillow and numpy."""
import copy, csv, hashlib, json, os, re, sys
import numpy as np
from PIL import Image
csv.field_size_limit(10 ** 9)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'build'))
import card  # noqa: E402

NOTICE_BLOCKS = ('H', 'I', 'J')
PRIVATE = re.compile(r'twitter\.com/(?!\[)[A-Za-z0-9_]{2,}|instagram\.com/p/[A-Za-z0-9_-]+|/status/\d{6,}')


def norm(t):
    t = t.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', t).strip()


def tsv(*p, quoting=csv.QUOTE_NONE):
    with open(os.path.join(HERE, *p), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=quoting))


def load():
    S = dict(emails=tsv('data', 'input', 'emails.tsv'), cardtsv=tsv('data', 'input', 'card.tsv'), cut_rows=tsv('data', 'input', 'cut_rows.tsv'),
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
        else:
            ok = False
        if not ok: bad.append(f"{e['element']} {t[:40]!r} not in {s}")
    F.append(('c4', bad))
    # c5
    vals = set(counts.values())
    bad = []
    for e in S['elements']:
        if e['card'] not in ('1', '2') or not e['source'].startswith(('count:', 'card.tsv')): continue
        for n in re.findall(r'\d+(?:,\d{3})*', e['text']):
            if e['source'].startswith('count:') and e['text'] not in vals: bad.append(f"{e['element']} {e['text']}")
            elif e['source'].startswith('card.tsv') and not any(n in v for v in vals) and n not in ('2020', '18', '2026', '47', '19,955'):
                bad.append(f"{e['element']} number {n} not a count")
    F.append(('c5', bad))
    # c6 and c7
    bad, rows_drawn = [], set()
    pages_img = {}
    for l in S['layout']:
        if l['kind'] != 'piece': continue
        m = re.match(r'(\S+) row=(\S+) part=(\d+) box=(\d+),(\d+),(\d+),(\d+) scale=([\d.]+) mark=(\w+)', l['detail'])
        img, row, part, x0, y0, x1, y1, sc, mark = m.groups()
        rows_drawn.add(row)
        if img not in pages_img: pages_img[img] = Image.open(os.path.join(HERE, img)).convert('RGB')
        X0, Y0, X1, Y1 = (int(l[k]) for k in ('x0', 'y0', 'x1', 'y1'))
        reg = pages_img[img].crop((int(x0), int(y0), int(x1), int(y1))).resize((X1 - X0, Y1 - Y0), Image.LANCZOS)
        a = np.asarray(reg).astype(np.int16)
        if mark == 'yes':
            a = np.minimum(a, np.array(Image.new('RGB', (1, 1), card.ACCENT_BG)).reshape(1, 1, 3).astype(np.int16))
        drawn = S['pix'][[c['picture'] for c in S['cards'] if c['card'] == l['card']][0]][Y0:Y1, X0:X1].astype(np.int16)
        if drawn.shape != a.shape or (np.abs(drawn - a) > 0).any():
            # an underline may stand over the piece's last two rows: compare above it
            if not (drawn.shape == a.shape and mark == 'yes' and (np.abs(drawn[:-2] - a[:-2]) > 0).sum() == 0):
                bad.append(f'piece {row} part {part} differs from its page region')
    F.append(('c6', bad))
    need = {r['row'] for r in S['cut_rows'] if r['block'] in NOTICE_BLOCKS}
    F.append(('c7', sorted(need - rows_drawn) + ([] if need else ['no notice rows in cut_rows.tsv'])))
    # c8
    F.append(('c8', [f'{f}: {m.group(0)}' for f, t in S['texts'].items() if f != 'check_card.py' for m in PRIVATE.finditer(t)]))
    # c9
    F.append(('c9', [p['image_in_this_folder'] for p in S['pages'] if S['images'][p['image_in_this_folder']] != p['sha256_of_the_image']]))
    # c10
    F.append(('c10', [c['picture'] for c in S['cards'] if S['pix'][c['picture']].shape[0] > 1.25 * S['pix'][c['picture']].shape[1]]))
    return F


def report(F, quiet=False):
    n = 0
    for name, bad in F:
        n += bool(bad)
        if not quiet: print(f"{name}: {'ok' if not bad else 'FAIL ' + '; '.join(map(str, bad[:4]))}")
    return n


def control(S):
    plants = []
    def plant(name, check, f):
        T = copy.deepcopy(S); f(T); got = dict(checks(T))[check]
        plants.append((name, bool(got)))
    plant('a sha line that does not hold', 'c1', lambda T: T['sums'].append(['0' * 64, 'LIMITS.md']))
    plant('a count changed', 'c2', lambda T: T['counts'][0].__setitem__('value', str(int(T['counts'][0]['value']) + 1)))
    plant('a word of a quotation changed', 'c3', lambda T: [c.__setitem__('value', c['value'].replace('actioned', 'removed')) for c in T['claims'] if c['id'] == 'Q01.1'])
    plant('a drawn string unlike its source', 'c4', lambda T: T['elements'][2].__setitem__('text', T['elements'][2]['text'] + ' never'))
    plant('a drawn number not a count', 'c5', lambda T: [e.__setitem__('text', '103') for e in T['elements'] if e['source'] == 'count:emails'][:1])
    def px(T):
        l = [l for l in T['layout'] if l['kind'] == 'piece'][3]
        T['pix'][[c['picture'] for c in T['cards'] if c['kind'] == 'cut'][0]][int(l['y0']) + 5, int(l['x0']) + 5] = [255, 0, 0]
    plant('a pixel of a piece changed', 'c6', px)
    plant('a row of the notice left out', 'c7', lambda T: T.__setitem__('layout', [l for l in T['layout'] if 'row=R15 ' not in l['detail']]))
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
    n = report(checks(S))
    print(f'{n} failures')
    sys.exit(1 if n else 0)
