# Reproduce

1. Get the public files: DHS_Part_44_pp_19524-19977.pdf, DHS_Part_42_pp_18616-19069.pdf, DHS_Part_40_pp_17708-18161.pdf from Senator Rand Paul's reading room (addresses and sha256 in data/pages.tsv).
2. Render the pages used, one at a time: `pdftoppm -r 300 -f N -l N -png <file> out` (DHS_Part_40 at `-r 72`). Compare with pages/ (sha256 in data/pages.tsv).
3. Read the lines (most of these pages are pictures; data/pages.tsv holds the lines read on each image).
4. The scores: data/input/scores.tsv, cell for cell from DHS_Part_44 file page 7.
5. Draw the cards: `python3 -I -B build/build_cards.py --out out`, then `cd out && sha256sum -c ../build/EXPECTED.sha256`.
6. Check: `python3 -I check_card.py` (0 failures) and `python3 -I check_card.py --control` (every plant reported); `sha256sum -c SHA256SUMS.txt`.
Needs Python 3 with Pillow and numpy; the fonts are in build/fonts/ with their licences.
