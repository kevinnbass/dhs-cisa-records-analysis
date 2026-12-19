# Checks of this card set

- `python3 -I check_card.py`: every quotation of claims.tsv on its page (the lines read on the page image, data/pages.tsv: none of the
  seven pages has a text layer of words), every quotation on a card held by a claim, every count drawn equal to counts.tsv, every
  number on a card in a table, every picture against SHA256SUMS.txt and at most 1.25 times as tall as wide. `--control` plants one
  fault of each kind.
- The build stops when a printed line of a disclaimer splits into another number of words than were read on the image, and when the
  count's rule, run on the words read, differs from data/input/places.tsv.
- Legibility, with the picture at 390 px wide: every printed line of both cuts stands at least 11 px from the line before (baseline
  to baseline) and its x-height is at least 5 px. Smallest measured: cut A 11.3 and 5.1; cut B 11.1 and 5.2.
- The build is byte for byte the same on a second run: build/EXPECTED.sha256.
- Every quotation was read by the builder on the page image at 300 dpi. For these pages the check of a quotation against "its page"
  is a check against that reading, not an independent one; the transcriptions of the records' owner were used only to find pages.
- Typographic quotation marks, apostrophes and dashes of the pages are compared in their plain forms.
