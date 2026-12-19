# Checks

- check_card.py: every quotation of claims.tsv letter for letter in the text of its page (the file's text layer where it has one, else the lines read on the page image); every quotation on a card held by a claim; every score drawn equal to counts.tsv; every number on a card in a table; every picture equal to SHA256SUMS.txt and at most 1.25 times as tall as wide. `--control` plants one fault of each kind and must report all five.
- The build draws both cards byte for byte the same on a second run (build/EXPECTED.sha256).
- Every quotation was read by the builder on the page image at 300 dpi (DHS_Part_40 at 72 dpi) before it was used.
- The legibility of every cut was measured at 390 px wide (the builder's views/LINE_HEIGHTS.tsv).
