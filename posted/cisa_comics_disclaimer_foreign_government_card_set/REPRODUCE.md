# Reproduce this card set

From the public files of the release (data/pages.tsv: the address and sha256 of each file) to the cards.

1. Download the four files of the release named in data/pages.tsv (DHS_Part_40, DHS_Part_42, DHS_Part_43 and DHS_Part_44) and check
   their sha256 there.
2. Render the pages at 300 dpi: `pdftoppm -r 300 -png -f N -l N <file>.pdf <stem>_p` for each page of data/pages.tsv (DHS_Part_43
   file pages 56, 58 and 453; DHS_Part_40 file pages 128, 129, 130 and 168; DHS_Part_42 file pages 427 and 434; DHS_Part_44 file
   pages 26 and 212), into pages/.
   The sha256 of each image is in data/pages.tsv (pdftoppm 26.01.0, poppler).
3. Read the two disclaimers on the images; data/input/lines.tsv holds every printed line as read, word for word.
4. Draw: `python3 -I -B build/build_cards.py --out .` (Python 3, Pillow, numpy; fonts in build/fonts/). It finds the printed lines and
   their words on the images, stops if a line has another number of words than lines.tsv, makes the count by its rule (RULE in
   build/card.py) and stops if it differs from data/input/places.tsv, and writes the two cards, counts.tsv, elements.tsv,
   layout.tsv and cards.tsv. Byte for byte the same on a second run (build/EXPECTED.sha256).
5. Check: `python3 -I check_card.py` and `python3 -I check_card.py --control`.
6. The published "Bug Bytes", for the comparison in LIMITS.md (a): a public file and NOT a page of the release,
   https://www.cisa.gov/sites/default/files/publications/bug_bytes_graphic_novel_508_v2.pdf (the address the third comic's preface
   prints, DHS_Part_40 file page 129, without the hyphen at its line break: the preface prints it on two lines,
   "https://www.cisa.gov/sites/default/files/publications/-" and "bug_bytes_graphic_novel_508_v2.pdf"; with the hyphen the site
   answers 404, without it it serves the file; the records' owner's reading and fetch), sha256 4c9c0e3210e6366b296529becaddd938582fb3633081f23917b929cdfb010054, 15,915,151 bytes, 37
   pages, no text layer, fetched by the records' owner on 2026-12-19 at 05:48Z. Its page 3 prints the disclaimer under DISCLAIMER, in
   capitals; the comparison with file page 453 is the records' owner's reading of that image. Nothing in this card set is drawn from it.
