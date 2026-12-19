# Reproduce this card set

1. The counts. data/input/days.tsv and data/input/blocks.tsv are record E's tables (one row a platform, side, direction and day;
   one row a header block), made from the text layer of the release's files by record E's scripts (its rule:
   data/input/rule.txt). Their sha256 are in data/input/SOURCE_SHA256.txt.
   `python3 -I -B build/days.py` counts every number of the cards and texts from them and compares with record E's own
   data/input/counts.tsv: without the corrections 0 cells differ; with them exactly the 10 cells it lists move (Twitter and
   Google, January and February 2020: the misread dates; Facebook or Meta, total, 2021 and September 2021: the day on a second clock,
   data/input/days_excluded.tsv; LIMITS.md).
2. The pages. Download the released files from the addresses in data/pages.tsv (column address_of_the_file) and check each
   against sha256_of_the_file. Render each page one at a time: `pdftoppm -r 300 -f N -l N -png <file>.pdf pages/<stem>_p`.
   The images used are in pages/ with their sha256 in data/pages.tsv. data/pages.tsv also holds each page's text layer and the
   header lines read on its image.
3. Draw the cards and their tables (Python 3, Pillow, numpy; fonts in build/fonts/):
   `python3 -I -B build/build_cards.py --out out` then `cd out && sha256sum -c ../build/EXPECTED.sha256`.
   Inputs: data/input/card.tsv (every sentence of the cards, with {count} slots), data/input/cut_rows.tsv (the strips of the page
   images shown, in pixels of the 300 dpi images; a cut of several strips re-breaks a long line between words) and
   data/input/marks.tsv (the Sent line marked on each). Layout and every drawn word: layout.tsv, elements.tsv.
4. Check: `python3 -I check_card.py` (0 failures) and `python3 -I check_card.py --control` (every plant reported).
