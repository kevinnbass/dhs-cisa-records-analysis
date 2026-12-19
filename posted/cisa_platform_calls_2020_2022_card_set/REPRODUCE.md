# REPRODUCE: how to make the four cards and their tables again

Needs Python 3 with Pillow and NumPy; the fonts are in build/fonts (Inter and Newsreader, with their licences).

1. `python3 -I -B build/build_cards.py --out .` writes card_1_the_calls.png, card_2_the_standing_call.png,
   card_3_february_2020.png, card_4_september_2022.png and counts.tsv, elements.tsv, layout.tsv, cards.tsv from data/input/
   and pages/. The output is the same byte for byte on every run (build/EXPECTED.sha256).
2. `python3 -I check_card.py` checks the folder against its own tables; `python3 -I check_card.py --control` plants seven
   faults and must report every one.
3. `sha256sum -c SHA256SUMS.txt` checks every file against its hash.

What each input holds:
- data/input/calls.tsv: one row a call (25 rows): its date, the time and title as printed, the platforms whose addresses the
  page prints, who sent the invitation, the series, its file, page and the number printed on the page, and how the row of the
  records survey was read on the page.
- data/input/not_counted.tsv: the eleven rows that are not counted, and why (seven from round 1; four left out at the records owner's ruling of round 2: U0009, U0018, U0052, U0085).
- data/input/from_the_survey/: verbatim copies of the survey's tables (SHA256_AT_COPY.txt); rule.txt was reworded in one place after the copy (CHANGED_AFTER_COPY.txt).
- data/input/card.tsv: every line of typeset words on the cards. data/input/pieces.tsv: every cut of a page (image, box in the
  pixels of the 300 dpi page, indent). data/input/marks.tsv: every highlight and underline, in the same pixels.
- pages/: the page images, rendered from the release's files with `pdftoppm -r 300 -f N -l N -png -singlefile`;
  data/pages.tsv gives each page's file, address, sha256, the number printed on it, its text layer and the lines read on the image.
- claims.tsv: every quotation, name and fact on the cards and in the texts, with its file and page, and every count.

To count again by hand: the 25 rows of calls.tsv; Facebook or Meta in the platforms of 19 rows; invitation_from is a
platform in 15 rows, Facebook or Meta in 13, CISA or DHS in 5, Microsoft in none; series begins "USG | Industry" in 10 rows.
