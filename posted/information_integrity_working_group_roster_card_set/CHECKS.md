# Checks of this card set

- `python3 -I check_card.py`: every quotation on its page (the lines read on the page image: every page here is a picture), every
  quotation on a card held by a claim, every drawn count equal to counts.tsv, every number on a card in a table, every picture
  against SHA256SUMS.txt and at most 1.25 times as tall as wide. `--control` plants one fault of each kind.
- Legibility, with the picture at 390 px wide: every printed line of every cut stands at least 11 px from the line before (baseline to
  baseline) and its x-height is at least 5 px. Smallest measured (either measure): card 2 13.1 and 5.2; card 3 15.4 and 5.2;
  card 4 13.8 and 5.4 (round 2, views/LINE_HEIGHTS.tsv).
- The build is byte for byte the same on a second run: build/EXPECTED.sha256.
- Every quotation was read by the builder on the page image at 300 dpi (DHS_Part_41 file pages 151, 154, 156, 158, 160, 164, 166, 168,
  172, 251, 252, 256, 296, 298, 299). For pages without a text layer the check of a quotation against "its page" is a check against that reading, not an
  independent one.
- Typographic quotation marks and dashes of the pages are compared in their plain forms.
