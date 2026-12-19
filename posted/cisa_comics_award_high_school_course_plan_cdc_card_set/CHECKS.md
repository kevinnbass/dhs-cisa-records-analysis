# Checks of this card set

- `python3 -I check_card.py`: every quotation on its page (text layer, or the lines read on the page image where the page is a
  picture), every quotation on a card held by a claim, every drawn sum and date equal to counts.tsv, every number on a card in a
  table, every picture against SHA256SUMS.txt and at most 1.25 times as tall as wide. `--control` plants one fault of each kind.
- Legibility, with the picture at 390 px wide: every printed line of every cut stands at least 11 px from the line before (baseline to
  baseline) and its x-height is at least 5 px. Smallest measured: card 1 16.0 and 5.2; card 2 13.0 and 5.3; card 3 14.0 and 6.0.
- The build is byte for byte the same on a second run: build/EXPECTED.sha256.
- Every quotation was read by the builder on the page image at 110 and 300 dpi (DHS_Part_42 file pages 251, 252, 253, 261, 332,
  333, 341, 396, 409, 410, 417, 418, 427, 428, 434, 435, 444, 445, 451, 452; DHS_Part_43 file pages 20 and 74; DHS_Part_44 file
  page 52). For pages without a text layer the check of a quotation against "its page" is a check against that reading, not an
  independent one. After the first round a second reader rendered the pages again and read the cards' and texts' quotations
  on them: all stood letter for letter; that reader's corrections (the date of the third bar, the source line of card 1, the joined
  cut of card 3) are in this version.
- Typographic quotation marks and dashes of the pages are compared in their plain forms.
