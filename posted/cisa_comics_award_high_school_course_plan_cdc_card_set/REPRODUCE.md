# Reproduce this card set

1. Download the released files from the addresses in data/pages.tsv (column address_of_the_file) and check each against
   sha256_of_the_file: DHS_Part_42_pp_18616-19069.pdf, DHS_Part_43_pp_19070-19523.pdf and DHS_Part_44_pp_19524-19977.pdf.
2. Render each page of data/pages.tsv one at a time: `pdftoppm -r 300 -f N -l N -png <file>.pdf pages/<stem>_p`.
   The images used here are in pages/ with their sha256 in data/pages.tsv; compare.
3. Read the lines used on each image: data/pages.tsv holds the file's text layer and, for the many pages that are pictures, the
   lines read on the image (lines_read_on_the_image_as_json_string). Most pages here have no text layer: a word search of the
   release will not find them.
4. Draw the cards and their tables (Python 3, Pillow, numpy; fonts in build/fonts/):
   `python3 -I -B build/build_cards.py --out out` then `cd out && sha256sum -c ../build/EXPECTED.sha256`.
   The inputs: data/input/steps.tsv (the award's sums, each with its page and words), data/input/reports.tsv (the eight reports),
   data/input/card.tsv (every sentence of the cards), data/input/cut_rows.tsv and data/input/marks.tsv (the parts of the page
   images shown as printed and the sentences marked on them, in pixels of the 300 dpi images; cards 1 and 2), data/input/pieces.tsv
   (card 3: the pieces of the page lines, each between two gaps of the page, in the order they are set; `words` says what each
   holds). Layout and every drawn word: layout.tsv, elements.tsv.
5. Check: `python3 -I check_card.py` (0 failures) and `python3 -I check_card.py --control` (every plant reported).
