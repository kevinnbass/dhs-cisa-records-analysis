# Checks of this card set

- `python3 -I -B build/days.py`: the recount from data/input/days.tsv equals record E's counts.tsv in all 90 compared cells
  (total, by year and by month, either direction, Homeland Security side, the four platforms) before the correction; with the
  correction and round 2's one excluded day (data/input/days_excluded.tsv) the 10 cells it names move, and no other.
- `python3 -I check_card.py`: every subject line quoted (claims.tsv, kind quote_name) stands letter for letter in its page's text
  layer or in the header lines read on its image ("AP tweets" only in the reading: the text layer prints "AP t weets"); every
  quotation on a card held by a claim; every element that names a count prints counts.tsv's value; every number on a card in a
  table; every picture against SHA256SUMS.txt and at most 1.25 times as tall as wide. `--control` plants one fault of each kind.
- Read on the page images at 300 dpi (tools/READ_ON_THE_IMAGE.tsv; date, sender's and recipient's address domains): the 13 days
  the cards and texts show or name by record E's count and the two first days after the correction: 13 of 15 held; the two that
  did not are the misread first days the correction removes. A fresh seeded sample of 30 further (platform, day) cells (seed
  20261220, tools/proofs.py): 30 of 30 held.
- Legibility, each picture at 390 px wide: every printed line of every cut at least 11 px from the line before (baseline to
  baseline) and at least 5 px in x-height (views/LINE_HEIGHTS.tsv). The control: card 4's header as first drawn in one cut
  (x-height 4.0), which fails.
- The build is byte for byte the same on a second run: build/EXPECTED.sha256.
