#!/usr/bin/env python3
"""check_card.py [--control]: checks this folder against its own tables.

1. Every quotation of claims.tsv (kinds quote_*) stands letter for letter in the lines read on the image of its page
   (data/pages.tsv, lines_read_on_the_image_as_json_string), and, where the page has a text layer, at least 90 percent of its
   letters and digits stand in order in that text layer (the text layer misreads some letters: "l&A" for "I&A", "Z" for "2").
2. Every quotation on a card (elements.tsv) is held by a claim; every count drawn on a card equals counts.tsv.
3. Every number on a card stands in counts.tsv, claims.tsv or data/pages.tsv.
4. Every picture matches SHA256SUMS.txt and is at most 1.25 times as tall as wide.
5. counts.tsv equals a count made here from data/input/calls.tsv.
--control plants one fault of each kind in copies held in memory and exits 0 only if every plant is reported."""
import csv, difflib, hashlib, json, os, re, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(1 << 30)
rd = lambda f: list(csv.DictReader(open(os.path.join(H, f), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
plain = lambda s: re.sub(r'\s+', ' ', s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
                         .replace('\u2013', '-').replace('\u2014', '-')).strip()
squeeze = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())


def in_order(q, t):
    q, t = squeeze(q), squeeze(t)
    if not q:
        return 0.0
    best = 0
    for i in range(0, max(1, len(t) - len(q) + 1), max(1, len(q) // 4)):
        w = t[i:i + len(q) + 20]
        m = sum(b.size for b in difflib.SequenceMatcher(None, q, w, autojunk=False).get_matching_blocks())
        best = max(best, m)
    return best / len(q)


def recount(calls):
    plat = lambda r: [p.strip() for p in r['platforms'].split(';') if p.strip()] + (['others'] if r['other_platforms'].strip() else [])
    c = {'calls': len(calls), 'from_facebook': sum(r['invitation_from'] == 'Facebook or Meta' for r in calls),
         'from_platforms': sum(r['invitation_from'] in ('Facebook or Meta', 'Twitter', 'Microsoft', 'Google') for r in calls),
         'series': sum(r['series'].startswith('USG | Industry') for r in calls)}
    for k in ('Facebook or Meta', 'Twitter', 'Microsoft', 'Google', 'others'):
        c['platform:' + k] = sum(k in plat(r) for r in calls)
    return {k: str(v) for k, v in c.items()}


def check(claims, elements, counts, pages, sums, calls):
    errs = []
    pg = {(p['file'], p['page']): p for p in pages}
    for c in claims:
        if not c['kind'].startswith('quote'):
            continue
        p = pg.get((c['file'], c['page']))
        if p is None:
            errs.append(f"{c['id']}: no page {c['file']} {c['page']} in data/pages.tsv"); continue
        if plain(c['value']) not in plain(json.loads(p['lines_read_on_the_image_as_json_string'])):
            errs.append(f"{c['id']}: not in the lines read on the image of its page: {c['value'][:70]}")
        if p['text_source'] == 'the_file_text' and in_order(c['value'], json.loads(p['file_text_as_json_string'])) < 0.9:
            errs.append(f"{c['id']}: under 90 percent of its letters in the page's text layer: {c['value'][:70]}")
    qvals = [plain(c['value']) for c in claims if c['kind'].startswith('quote')]
    cards = {}
    for e in elements:
        cards.setdefault(e['card'], []).append(e['text'])
    for n, lines in cards.items():
        for q in re.findall(r'"([^"]+)"', plain(' '.join(lines))):
            if not any(q.rstrip(',:') in v for v in qvals):
                errs.append(f'card {n}: quotation held by no claim: {q[:70]}')
    cv = {c['count']: c['value'] for c in counts}
    for e in elements:
        if e['source'].startswith('count:'):
            k = e['source'][6:]
            m = re.match(r'[\d,]+', e['text'])
            if not m or m.group(0) != cv.get(k):
                errs.append(f"card {e['card']}: {e['text']} drawn for {k}, counts.tsv says {cv.get(k)}")
    for k, v in recount(calls).items():
        if cv.get(k) != v:
            errs.append(f'counts.tsv {k} = {cv.get(k)}, calls.tsv gives {v}')
    corpus = ' '.join(list(cv.values()) + [c['value'] + ' ' + c['rests_on'] for c in claims] +
                      [p['page'] + ' ' + p['number_printed_on_the_page'] + ' ' + p['file'] + ' ' + p['production_label_printed'] for p in pages] +
                      [r['date'] + ' ' + r['time_as_printed'] for r in calls])
    tokens = set(re.findall(r'\d[\d,.]*\d|\d', corpus)) | {'2026', '18', '4', '1', '2', '3'}
    tokens |= {t.rstrip('.,') for t in tokens}
    tokens |= {str(int(t)) for t in re.findall(r'\b\d{1,3}\b', corpus)}
    for e in elements:
        for t in re.findall(r'\d[\d,.]*\d|\d', e['text']):
            if t.rstrip('.,') not in tokens:
                errs.append(f"card {e['card']}: the number {t} stands in no table: {e['text'][:60]}")
    for name, want in sums.items():
        p = os.path.join(H, name)
        if not os.path.exists(p):
            errs.append(f'{name}: missing'); continue
        if hashlib.sha256(open(p, 'rb').read()).hexdigest() != want:
            errs.append(f'{name}: sha256 differs from SHA256SUMS.txt')
        w, h = Image.open(p).size
        if h > 1.25 * w + 1:
            errs.append(f'{name}: {w}x{h}, taller than 1.25 times its width')
    return errs


def load():
    sums = {}
    for ln in open(os.path.join(H, 'SHA256SUMS.txt'), encoding='utf-8'):
        if ln.strip():
            h, n = ln.rstrip('\n').split('  ', 1)
            sums[n] = h
    sums = {n: h for n, h in sums.items() if n.startswith('card_')}
    return rd('claims.tsv'), rd('elements.tsv'), rd('counts.tsv'), rd('data/pages.tsv'), sums, rd('data/input/calls.tsv')


def main(argv):
    claims, elements, counts, pages, sums, calls = load()
    if '--control' in argv:
        import copy
        plants = []
        c1 = copy.deepcopy(claims); q = next(c for c in c1 if c['kind'] == 'quote_whole'); q['value'] = q['value'][:5] + ('X' if q['value'][5] != 'X' else 'Y') + q['value'][6:]
        plants.append(('a quotation changed by one letter', c1, elements, counts, pages, sums, calls))
        e1 = copy.deepcopy(elements); e = next(e for e in e1 if e['source'] == 'count:calls'); e['text'] = '30'
        plants.append(('a count drawn wrong', claims, e1, counts, pages, sums, calls))
        e2 = copy.deepcopy(elements); e2[0] = dict(e2[0], text=e2[0]['text'] + ' "a sentence no page prints"')
        plants.append(('a quotation held by no claim', claims, e2, counts, pages, sums, calls))
        e3 = copy.deepcopy(elements); e3[0] = dict(e3[0], text=e3[0]['text'] + ' 987654')
        plants.append(('a number in no table', claims, e3, counts, pages, sums, calls))
        s1 = dict(sums); k = next(iter(s1)); s1[k] = '0' * 64
        plants.append(('a picture changed', claims, elements, counts, pages, s1, calls))
        k1 = copy.deepcopy(calls); k1.append(dict(k1[0], unit='U9999'))
        plants.append(('a call added to calls.tsv', claims, elements, counts, pages, sums, k1))
        p1 = copy.deepcopy(pages)
        for p in p1:
            if p['file'].startswith('DHS_Part_28') and p['page'] == '62':
                p['file_text_as_json_string'] = json.dumps('nothing of the kind')
        plants.append(('a text layer without the quotation', claims, elements, counts, p1, sums, calls))
        caught, base = 0, check(claims, elements, counts, pages, sums, calls)
        for name, *args in plants:
            errs = [e for e in check(*args) if e not in base]
            print(('caught  ' if errs else 'MISSED  ') + name + (': ' + errs[0] if errs else ''))
            caught += bool(errs)
        print(f'control: {caught} of {len(plants)} plants reported')
        return 0 if caught == len(plants) else 1
    errs = check(claims, elements, counts, pages, sums, calls)
    for e in errs:
        print('FAIL', e)
    print(f"{len(errs)} failures ({sum(c['kind'].startswith('quote') for c in claims)} quotations, {len(elements)} elements, {len(pages)} pages, {len(calls)} calls)")
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
