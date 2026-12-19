# CHECKS: what was checked, how, and what it found

- Every one of the 35 rows of the records survey's platform table was read on its 300 dpi page image (tools/READINGS_300DPI.tsv
  in the round folder): 29 calls counted in round 1, 7 rows not counted, one call added (U0023). In round 2 the records owner's check (two
  independent readers on images rendered from the PDFs, and an own search) left out four more rows (U0009, U0018, U0052, U0085;
  reasons and pages in data/input/not_counted.tsv): 25 calls counted, 11 rows not counted.
- Every quotation of claims.tsv stands letter for letter in the lines read on the image of its page, and at least 90 percent of
  its letters in order in the page's text layer (check_card.py, rule 1).
- counts.tsv is recounted from calls.tsv by check_card.py; every count drawn on card 1 equals it.
- Every picture is at most 1.25 times as tall as wide (drafts/tools/figure_shape_check.py and check_card.py) and every line of
  every cut is legible at 390 px (11 px baseline to baseline, 5 px x-height; the round's views/LINE_HEIGHTS.tsv).
- The texts pass the voice and frame checks, carry no handle or address, and every number in them stands in a table.
- The ten levels of tests/ladder.py in the round folder, each with a control that fails, ran three times on the final bytes
  (LADDER_RUNS.txt).
