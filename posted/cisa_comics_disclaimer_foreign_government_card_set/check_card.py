#!/usr/bin/env python3
"""check_card.py [--control]: checks this folder against its own tables.

1. Every quotation of claims.tsv (kinds quote_whole, quote_name) stands letter for letter in the
   text of its page in data/pages.tsv: the file's text layer where the page has one, else the lines read on the page image
   (lines_read_on_the_image_as_json_string). Spaces, line breaks and the curly forms of quotation marks are made plain first.
2. Every quotation on a card (elements.tsv) is held by a claim (a quotation in capitals, as in a panel title, regardless of case);
   every count of counts.tsv drawn on a card equals its value.
3. Every number on a card stands in counts.tsv, claims.tsv or data/pages.tsv (page numbers and printed numbers).
4. Every picture matches SHA256SUMS.txt and is at most 1.25 times as tall as wide.
--control plants one fault of each kind in copies held in memory and exits 0 only if every plant is reported."""
import csv, hashlib, json, os, re, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(1 << 30)
rd = lambda f: list(csv.DictReader(open(os.path.join(H, f), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
plain = lambda s: re.sub(r'\s+', ' ', s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
                         .replace('\u2013', '-')).strip()


def page_text(p):
    t = json.loads(p['file_text_as_json_string']) if p['text_source'] == 'the_file_text' else json.loads(p['lines_read_on_the_image_as_json_string'])
    return plain(t)


def check(claims, elements, counts, pages, sums):
    errs = []
    pt = {(p['file'], p['page']): page_text(p) for p in pages}
    for c in claims:
        if not c['kind'].startswith('quote'):
            continue
        t = pt.get((c['file'], c['page']))
        if t is None:
            errs.append(f"{c['id']}: no page {c['file']} {c['page']} in data/pages.tsv")
        elif plain(c['value']) not in t:
            errs.append(f"{c['id']}: not found on its page: {c['value'][:70]}")
    qvals = [plain(c['value']) for c in claims if c['kind'].startswith('quote')]
    cards = {}
    for e in elements:
        cards.setdefault(e['card'], []).append(e['text'])
    for n, lines in cards.items():
        s = plain(' '.join(lines))
        for q in re.findall(r'"([^"]+)"', s):
            q2 = q.rstrip(',:')
            if not any(q2 in v or (q2.isupper() and q2.lower() in v.lower()) for v in qvals):
                errs.append(f'card {n}: quotation held by no claim: {q[:70]}')
    cv = {c['count']: c['value'] for c in counts}
    for e in elements:
        if e['source'].startswith('count:'):
            k = e['source'][6:]
            if e['text'] != cv.get(k):
                errs.append(f"card {e['card']}: {e['text']} drawn for {k}, counts.tsv says {cv.get(k)}")
    corpus = ' '.join(list(cv.values()) + [c['value'] + ' ' + c['rests_on'] for c in claims] +
                      [p['page'] + ' ' + p['number_printed_on_the_page'] + ' ' + p['file'] for p in pages])
    tokens = set(re.findall(r'\d[\d,.]*\d|\d', corpus))
    tokens |= {t.rstrip('.,') for t in tokens}
    for e in (e for e in elements if e['source'] != 'cut'):      # a cut's row describes the cut; its words are the page's pixels
        for t in re.findall(r'\d[\d,.]*\d|\d', e['text']):
            if t.rstrip('.,') not in tokens:
                errs.append(f"card {e['card']}: the number {t} stands in no table: {e['text'][:60]}")
    for name, want in sums.items():
        p = os.path.join(H, name)
        if not os.path.exists(p):
            errs.append(f'{name}: missing'); continue
        if hashlib.sha256(open(p, 'rb').read()).hexdigest() != want:
            errs.append(f'{name}: sha256 differs from SHA256SUMS.txt')
        if name.endswith('.png') and '/' not in name:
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
    return rd('claims.tsv'), rd('elements.tsv'), rd('counts.tsv'), rd('data/pages.tsv'), sums


def main(argv):
    claims, elements, counts, pages, sums = load()
    if '--control' in argv:
        import copy
        plants = []
        c1 = copy.deepcopy(claims); q = next(c for c in c1 if c['kind'] == 'quote_whole'); q['value'] = q['value'][:5] + ('X' if q['value'][5] != 'X' else 'Y') + q['value'][6:]
        plants.append(('a quotation changed by one letter', c1, elements, counts, pages, sums))
        e1 = copy.deepcopy(elements); e = next(e for e in e1 if e['source'] == 'count:places_A'); e['text'] = '5'
        plants.append(('a count drawn wrong', claims, e1, counts, pages, sums))
        e2 = copy.deepcopy(elements); e2[0] = dict(e2[0], text=e2[0]['text'] + ' "a sentence no page prints"')
        plants.append(('a quotation held by no claim', claims, e2, counts, pages, sums))
        e3 = copy.deepcopy(elements); e3[0] = dict(e3[0], text=e3[0]['text'] + ' 987654')
        plants.append(('a number in no table', claims, e3, counts, pages, sums))
        s1 = dict(sums); k = next(iter(s1)); s1[k] = '0' * 64
        plants.append(('a picture changed', claims, elements, counts, pages, s1))
        caught = 0
        for name, *args in plants:
            errs = check(*args)
            print(('caught  ' if errs else 'MISSED  ') + name + (': ' + errs[0] if errs else ''))
            caught += bool(errs)
        print(f'control: {caught} of {len(plants)} plants reported')
        return 0 if caught == len(plants) else 1
    errs = check(claims, elements, counts, pages, sums)
    for e in errs:
        print('FAIL', e)
    print(f"{len(errs)} failures ({sum(c['kind'].startswith('quote') for c in claims)} quotations, {len(elements)} elements, {len(pages)} pages)")
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
