# What check_card.py checks

- c1: every line of SHA256SUMS.txt holds.
- c2: counts.tsv is made again from data/input/emails.tsv (build/card.py make_counts) and equals the file; every row of emails.tsv has a file and page; a row's status is PROVISIONAL or RULED, and counts.tsv says PROVISIONAL wherever one row behind a number is not RULED.
- c3: every quotation piece of claims.tsv (kind quote_piece) stands on its page in the file's text of that page (data/pages.tsv; white space as one blank, curly marks folded); the pieces of one quotation stand in their order. Where the file's text misreads a word ("action s" for "actions" on DHS_Part_04 file page 51), the whole quotation (kind quote_whole) is given as read on the page image and the pieces leave that word out.
- c4: every drawn string (elements.tsv) stands in its source: a cell of data/input/card.tsv with its slots filled from counts.tsv, a company or class of data/input/emails.tsv, a count, or a fixed label of build/card.py.
- c5: every number drawn on cards 1 and 2 is a value of counts.tsv, or stands in a card.tsv cell that is a quotation or a date of the page.
- c6: every piece of the cuts on cards 3 and 4 is the region of the page image that layout.tsv names, resized by its scale (with the darken wash where marked): pixel for pixel.
- c7: every row that data/input/cut_rows.tsv names for a card is drawn on it, and the card that shows the forward (blocks F and G: card 4) shows every paragraph of CISA's notice (blocks H, I, J): the shown forward keeps its notice.
- c8: no address of a reported post or account (twitter.com/<name>, instagram.com/p/<id>, /status/<number>) stands in any file of this folder.
- c9: every page image in pages/ has the sha256 that data/pages.tsv gives.
- c10: every picture is at most 1.25 times as tall as it is wide.
- c11: re-breaking loses nothing: every dark column of every row of the cuts stands in one drawn piece, and in one only.
- c12: at 390 pixels wide every line of the cuts stands 11 pixels or more from the next, baseline to baseline, and its small letters (x-height, read on the drawn picture) are 5 pixels high or more. `python3 -I -B check_card.py --measure` prints the numbers line by line.

`--control` plants, each in a copy held in memory: a line of SHA256SUMS.txt that does not hold; a count changed; a word of a quotation changed; a drawn string unlike its source; a drawn number not in counts.tsv; a piece of the cut with one pixel changed; a row of the notice left out of the layout; a paragraph of the notice left out of the table; a part of a re-broken row left out; a cut drawn too small; a reported post's address in a table; a page image's sha256 changed; a picture too tall. Each must be reported.
