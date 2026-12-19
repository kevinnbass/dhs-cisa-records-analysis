#!/usr/bin/env python3
"""check_card.py [--control]: checks this folder against its own tables.

1. Every quotation of claims.tsv (kind quote_name: subject lines as printed) stands letter for letter in the text of its page in
   data/pages.tsv: the file's text layer or the lines read on the page image (lines_read_on_the_image_as_json_string). Spaces, line breaks and the curly forms of quotation marks are made plain first.
2. Every quotation on a card (elements.tsv) is held by a claim; every element that names a count (C.<key>) prints its value.
3. Every number on a card stands in counts.tsv, claims.tsv or data/pages.tsv (page numbers and printed numbers).
4. Every picture matches SHA256SUMS.txt and is at most 1.25 times as tall as wide.
--control plants one fault of each kind in copies held in memory and exits 0 only if every plant is reported."""
import csv, hashlib, json, os, re, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
csv.field_size_limit(1 << 30)
rd = lambda f: list(csv.DictReader(open(os.path.join(H, f), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
plain = lambda s: re.sub(r'\s+', ' ', s.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
                         .replace('\u2013', '-').replace('\u2010', '-').replace('\u2011', '-')).strip()


def page_text(p):
    # the file's text layer and the lines the builder read on the page image (a subject line whose text layer is damaged, "AP t weets",
    # is found in the reading; claims.tsv says which)
    return plain(json.loads(p['file_text_as_json_string'])) + ' || ' + plain(json.loads(p['lines_read_on_the_image_as_json_string']))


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
            if not any(q.rstrip(',:') in v for v in qvals):
                errs.append(f'card {n}: quotation held by no claim: {q[:70]}')
    cv = {c['count']: c['value'] for c in counts}
    grp = {}
    for e in elements:
        grp.setdefault((e['card'], e['source'], e['claims']), []).append(e['text'])
    for e in elements:
        whole = ' '.join(grp[(e['card'], e['source'], e['claims'])])
        for k in e['claims'].split():
            if k.startswith('C.') and k[2:] in cv and k[2:] + '_text' not in cv and cv[k[2:]] not in whole:
                errs.append(f"card {e['card']}: {e['text'][:60]} names {k}, but counts.tsv's {cv[k[2:]]} is not in it")
            if k.startswith('C.') and k[2:] not in cv:
                errs.append(f"card {e['card']}: {k} stands in no row of counts.tsv")
    corpus = ' '.join(list(cv.values()) + [c['value'] + ' ' + c['rests_on'] for c in claims] +
                      [p['page'] + ' ' + p['number_printed_on_the_page'] + ' ' + p['file'] + ' ' + p['render'] + ' ' + p['address_of_the_file'] for p in pages])
    tokens = set(re.findall(r'\d[\d,.]*\d|\d', corpus))
    tokens |= {t.rstrip('.,') for t in tokens}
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
        c1 = copy.deepcopy(claims); q = next(c for c in c1 if c['kind'] == 'quote_name' and len(c['value']) > 12); q['value'] = q['value'][:5] + ('X' if q['value'][5] != 'X' else 'Y') + q['value'][6:]
        plants.append(('a quotation changed by one letter', c1, elements, counts, pages, sums))
        fb = next(c['value'] for c in counts if c['count'] == 'facebook_days'); wrong = str(int(fb) + 1)
        e1 = copy.deepcopy(elements); e = next(e for e in e1 if 'C.facebook_days' in e['claims'] and fb in e['text']); e['text'] = e['text'].replace(fb, wrong)
        plants.append((f'a count drawn wrong ({wrong} for Facebook)', claims, e1, counts, pages, sums))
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
