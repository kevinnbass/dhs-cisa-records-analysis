# What check_card.py checks

- c1: every line of SHA256SUMS.txt holds.
- c2: counts.tsv is made again from data/input/emails.tsv (build/card.py make_counts) and equals the file; every row of emails.tsv has a file and page; counts.tsv says PROVISIONAL wherever one row behind a number is not RULED.
- c3: every quotation piece of claims.tsv (kind quote_piece) stands on its page in the page's text as read on the image (data/pages.tsv; white space as one blank, curly marks folded); the pieces of one quotation stand in their order.
- c4: every drawn string (elements.tsv) stands in its source: a cell of data/input/card.tsv or data/input/flow.tsv with its slots filled from counts.tsv, a company of data/input/emails.tsv, a month or year label, a count, or a fixed label of build/card.py.
- c5: every number drawn on card 1 is a value of counts.tsv or a date of the page.
- c6: every piece of the cuts on cards 2, 3 and 4 is the region of the page image that layout.tsv names, held to its row's own box (white outside it), resized by its scale (with the darken wash where marked): pixel for pixel.
- c7: every row that data/input/cut_rows.tsv names for a card is drawn on it, and the card that shows a forward to a company (card 4) shows CISA's notice whole: seven printed lines in two paragraphs, from the forward's own page (the March 2020 notice has two paragraphs).
- c8: no address of a reported post or account (twitter.com/<name>, instagram.com/p/<id>, /status/<number>) stands in any file of this folder.
- c9: every page image in pages/ has the sha256 that data/pages.tsv gives.
- c10: every picture is at most 1.25 times as tall as it is wide.
- c11: re-breaking loses nothing: every dark column of every row of the cuts stands in one drawn piece, and in one only.
- c12: at 390 pixels wide every line of the cuts stands 11 pixels or more from the next, baseline to baseline, and its small letters (x-height, read on the drawn picture) are 5 pixels high or more. `python3 -I -B check_card.py --measure` prints the numbers line by line.

`--control` plants, each in a copy held in memory: a line of SHA256SUMS.txt that does not hold; a count changed; a word of a quotation changed; a drawn string unlike its source; a drawn number not in counts.tsv; a piece of the cut with one pixel changed; a row of the notice left out of the layout; a paragraph of the notice left out of the table; a part of a re-broken row left out; a drawn flow label unlike flow.tsv; a cut drawn too small; a reported post's address in a table; a page image's sha256 changed; a picture too tall. Each must be reported.

The round's ladder (tests/ladder.py, outside this folder) adds: the build twice byte for byte, the shape check, every quotation of the texts found whole in claims.tsv, the texts equal to their templates filled from counts.tsv, barred words and pronouns outside quotations, the private bands of the cuts, the notice on the forward, voice and frame checks, and the phone measure on cards 2 to 4; each level with a control that must fail.
