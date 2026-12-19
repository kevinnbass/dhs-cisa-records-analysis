#!/usr/bin/env python3
"""days.py: every number of the cards and texts, counted from data/input/days.tsv (record E's table: one row a platform, side,
direction and day, with the header blocks printed for that day and how many of them are not list mailings).

THE UNIT: a calendar day on which the release prints at least one e-mail header dated that day with a sender at one side's
printed address and a To or Cc at the other's. A day counts once (both directions together), so copies cannot inflate it.
THE SET OF NUMBERS ON EVERY CARD AND TEXT: Department of Homeland Security side, either direction, WITHOUT list mailings (a day
counts only when at least one of its header blocks is not a list mailing: blocks_not_list_mailing > 0), less the days listed in
data/input/days_excluded.tsv (round 2: one day on a second clock).

  python3 -I -B build/days.py            prints the counts and checks them against record E's counts.tsv (exit 1 on a difference)
"""
import csv, datetime as dt, os, re, sys

PLATFORMS = ['Twitter', 'Facebook or Meta', 'Microsoft or LinkedIn', 'Google or YouTube']
START, END = (2020, 1), (2022, 10)
ELECTION = dt.date(2020, 11, 3)
WEEKS = (dt.date(2020, 10, 1), dt.date(2020, 11, 30))


def here(*p):
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *p)


def tsv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


# THIS ROUND'S ONE CORRECTION OF RECORD E (read on the images, tools/READ_ON_THE_IMAGE.tsv rows 1 and 4): a numeric sent line whose
# month prints as a digit, a sign and a digit before a further day/year ("1.1/6/2020", "1'1/11/2020", "1.2/2/2020") is a damaged
# 11 or 12, not January: record E read it as January. Such blocks are left out here (they are copies of messages the release also
# prints under their November and December dates, which count already). The pattern and the blocks it takes: DAMAGED below.
DAMAGED = re.compile(r'^\s*\d[^\d/\s]\d{1,2}\s*/\s*\d{1,2}\s*/')


def damaged_blocks(blocks):
    """(platform, other_side, direction, day) -> number of blocks that are not list mailings and print a DAMAGED month."""
    out = {}
    for b in blocks:
        if b['list_mailing'] == 'no' and DAMAGED.search(b['sent_as_printed']):
            k = (b['platform'], b['other_side'], b['direction'], b['day'])
            out[k] = out.get(k, 0) + 1
    return out


# ROUND 2: DAYS TAKEN OUT BY A LISTED EXCLUSION (data/input/days_excluded.tsv, one row a platform and day, with its reason). The one
# row: Facebook or Meta, Sept. 10, 2021, a day that rests only on a message the release also prints on Sept. 9, 2021 on another clock
# (DHS_Part_21 file page 208 "9/10/2021 12:27:44 AM"; file page 168 "9/9/2021 8:27:44 PM"; the records owner's change 2).
def excluded_days():
    return {(r['platform'], r['day']) for r in tsv(here('data', 'input', 'days_excluded.tsv'))}


def day_sets(rows, lists=False, damaged=None, excluded=None):
    """{platform: sorted list of dates}. lists=False: without list mailings (the cards' set). damaged: damaged_blocks(), whose
    blocks are taken off the row's count of blocks that are not list mailings. excluded: excluded_days(), (platform, day) pairs
    left out."""
    out = {p: set() for p in PLATFORMS}
    for r in rows:
        if r['other_side'] != 'DHS' or r['platform'] not in out:
            continue
        if excluded and (r['platform'], r['day']) in excluded:
            continue
        k = (r['platform'], r['other_side'], r['direction'], r['day'])
        n = int(r['blocks_not_list_mailing']) - (damaged or {}).get(k, 0)
        if lists or n > 0:
            out[r['platform']].add(dt.date.fromisoformat(r['day']))
    return {p: sorted(v) for p, v in out.items()}


def months():
    y, m = START
    while (y, m) <= END:
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def longest_run(ds):
    best, cur, s = (0, None, None), 0, None
    prev = None
    for d in ds:
        if prev is not None and (d - prev).days == 1:
            cur += 1
        else:
            cur, s = 1, d
        if cur > best[0]:
            best = (cur, s, d)
        prev = d
    return best


def counts(rows, blocks=None):
    """(key, value, rests_on) for every number the pack prints. blocks: data/input/blocks.tsv (for the correction); None = record
    E's own count, without the correction."""
    dmg = damaged_blocks(blocks) if blocks is not None else None
    S = day_sets(rows, damaged=dmg, excluded=excluded_days() if blocks is not None else None)
    A = day_sets(rows, lists=True)
    C = []
    for p in PLATFORMS:
        k = p.split(' ')[0].lower()
        ds = S[p]
        C.append((f'{k}_days', len(ds), 'days.tsv: distinct days, DHS side, either direction, blocks_not_list_mailing > 0'))
        C.append((f'{k}_days_with_lists', len(A[p]), 'days.tsv: distinct days, DHS side, either direction, list mailings included'))
        for y in (2020, 2021, 2022):
            C.append((f'{k}_{y}', sum(d.year == y for d in ds), f'days.tsv: as {k}_days, year {y}'))
        C.append((f'{k}_first', ds[0].isoformat(), f'days.tsv: first day of {k}_days'))
        C.append((f'{k}_last', ds[-1].isoformat(), f'days.tsv: last day of {k}_days'))
        for y, m in months():
            C.append((f'{k}_m{y}-{m:02d}', sum(d.year == y and d.month == m for d in ds), f'days.tsv: as {k}_days, month {y}-{m:02d}'))
        C.append((f'{k}_weeks', sum(WEEKS[0] <= d <= WEEKS[1] for d in ds), 'days.tsv: as above, Oct. 1 to Nov. 30, 2020'))
        n, a, b = longest_run(ds)
        C.append((f'{k}_run', n, 'days.tsv: longest run of consecutive calendar days, as above'))
        C.append((f'{k}_run_from', a.isoformat(), 'days.tsv: first day of that run'))
        C.append((f'{k}_run_to', b.isoformat(), 'days.tsv: last day of that run'))
        C.append((f'{k}_nov3', int(ELECTION in ds), 'days.tsv: 1 if Nov. 3, 2020 is a day'))
        C.append((f'{k}_nov4', int(ELECTION + dt.timedelta(1) in ds), 'days.tsv: 1 if Nov. 4, 2020 is a day'))
    allds = sorted(set(d for p in PLATFORMS for d in S[p]))
    # ROUND 2: the row any_days is dropped (the records owner's change 6): no card or text uses it. Recomputed here it is 224 after
    # change 2 (225 before it); the owner's recount gave 228 before change 2, a difference not settled in this round.
    C.append(('any_weeks', sum(WEEKS[0] <= d <= WEEKS[1] for d in allds), 'days.tsv: as any_days, Oct. 1 to Nov. 30, 2020'))
    C.append(('weeks_len', (WEEKS[1] - WEEKS[0]).days + 1, 'calendar: days from Oct. 1 to Nov. 30, 2020'))
    return C, S


def check_against_record(rows, rec, blocks=None):
    """Our recount against record E's counts.tsv: sections '1b total/by year/by month, no list mailings' (either direction, DHS),
    and with lists sections '1 total', '2 election weeks total', '3 longest run'. Returns the lines of differences."""
    C, S = counts(rows, blocks)
    c = {k: v for k, v, _ in C}
    diffs, n = [], 0
    for r in rec:
        if r['other_side'] != 'DHS' or r['direction'] != 'either direction' or r['platform'] not in PLATFORMS:
            continue
        k = r['platform'].split(' ')[0].lower()
        sec, per, v = r['section'], r['period'], int(r['count_at_least'])
        ours = None
        if sec == '1b total, no list mailings':
            ours = c[f'{k}_days']
        elif sec == '1b by year, no list mailings':
            ours = c[f'{k}_{per}']
        elif sec == '1b by month, no list mailings' and per >= '2020-01' and per <= '2022-10':
            ours = c[f'{k}_m{per}']
        elif sec == '1 total':
            ours = c[f'{k}_days_with_lists']
        if ours is None:
            continue
        n += 1
        if ours != v:
            diffs.append(f'{sec} {r["platform"]} {per}: record {v}, ours {ours}')
    return n, diffs


EXPECTED_DIFFERENCES = 10  # the four cells the correction takes (Twitter Jan. 6, Jan. 14, Feb. 2, 2020; Google Jan. 11, 2020) move
                           # 7 compared cells: Twitter total, 2020, January, February; Google total, 2020, January (as printed by main);
                           # round 2's one excluded day (Facebook Sept. 10, 2021) moves 3 more: Facebook total, 2021, September 2021


def main():
    rows, blocks = tsv(here('data', 'input', 'days.tsv')), tsv(here('data', 'input', 'blocks.tsv'))
    rec = tsv(here('data', 'input', 'counts.tsv'))
    n0, d0 = check_against_record(rows, rec)
    print(f'record E count, recounted from days.tsv without the correction: {n0} cells compared with counts.tsv, {len(d0)} differ')
    C, _ = counts(rows, blocks)
    if '--all' in sys.argv:
        for k, v, why in C:
            if '_m20' not in k:
                print(f'{k}\t{v}')
    n, diffs = check_against_record(rows, rec, blocks)
    print(f'with the correction (DAMAGED, {sum(damaged_blocks(blocks).values())} blocks) and {len(excluded_days())} excluded day(s): {n} cells compared, {len(diffs)} differ:')
    for d in diffs:
        print('  ' + d)
    return 1 if d0 or len(diffs) != EXPECTED_DIFFERENCES else 0


if __name__ == '__main__':
    sys.exit(main())
