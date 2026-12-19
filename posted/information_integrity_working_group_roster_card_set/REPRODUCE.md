# Reproduce this card set

1. Download the released file from the address in data/pages.tsv (column address_of_the_file) and check it against
   sha256_of_the_file: DHS_Part_41_pp_18162-18615.pdf.
2. Render each page of data/pages.tsv one at a time: `pdftoppm -r 300 -f N -l N -png DHS_Part_41_pp_18162-18615.pdf pages/DHS_Part_41_p`.
   The images used here are in pages/ with their sha256 in data/pages.tsv; compare.
3. Read the lines used on each image. Every page here is a picture: its text layer holds only the release's stamps, so a word
   search of the release will not find these pages. data/pages.tsv holds, for each page, the lines read on the image
   (lines_read_on_the_image_as_json_string).
4. Draw the cards and their tables (Python 3, Pillow, numpy; fonts in build/fonts/):
   `python3 -I -B build/build_cards.py --out out` then `cd out && sha256sum -c ../build/EXPECTED.sha256`.
   The inputs: data/input/meetings.tsv (the 14 dated meetings, each with its page, the agency labels its page prints over the blanked recipients, and the kind of list;
   ten entries carry labels, three of them canceled),
   data/input/card.tsv (every sentence of the cards), data/input/lines.tsv (cards 2 to 4: the parts of the page images shown
   as printed, in pixels of the 300 dpi images, with the span marked on each). The crops set the page's own words again in
   new line breaks, word by word as cut from the image at the page's own gaps; nothing is retyped. Layout and every drawn
   word: layout.tsv, elements.tsv. The counts of card 1 come from meetings.tsv alone: counts.tsv (n_ the seven drawn lists, all_ the ten labelled entries).
5. Check: `python3 -I check_card.py` (0 failures) and `python3 -I check_card.py --control` (every plant reported).
