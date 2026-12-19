# Reproducing the card set: what CISA passed on to social media companies, in the Homeland Security records released by Senator Rand Paul

This folder reads nothing outside itself.

| picture | what it shows |
|---|---|
| `card_1_the_count.png` | the count of e-mails in which CISA passed a report on to a company: by company and by who had made the report; every bar with its number and its time span |
| `card_2_what_the_companies_answered.png` | the companies' answers in the records owner's classes; the classes whose words report an action drawn together with their sum |
| `card_3_twitters_two_answers.png` | DHS_Part_02 file page 52 (printed "Page 000678"): Twitter's answer of Nov. 3, 2020 and Twitter's later message, each with its From, Sent and Subject lines |
| `card_4_the_e-mail_and_its_notice.png` | DHS_Part_02 file pages 52 and 53 (printed "Page 000678" and "Page 000679"): the forward of Nov. 3, 2020 and CISA's notice whole |

The words on the cards are cells of `data/input/card.tsv` with their `{slots}` filled from `counts.tsv`, the classes and companies named in `data/input/emails.tsv`, or the fixed labels of `build/card.py` (LABELS). Every number is made by `build/card.py` (make_counts) from `data/input/emails.tsv`, one row an e-mail with its file and page, made from the records owner's ruled table (`data/RULED_TABLE.tsv`).

## The files

| file | address | sha256 of the file | pages used (images in pages/) |
|---|---|---|---|
| `DHS_Part_02_pp_00456-00909.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_02_pp_00456-00909.pdf | `da5022817fd447936d22cfcd1a953d9211433802d59611abdf2919cbaf5e874b` | 52 (cards 3 and 4; texts), 53 (card 4; texts) |
| `DHS_Part_04_pp_01364-01817.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_04_pp_01364-01817.pdf | `1cca6c344fc58515f7254c4a8b53feab0f6ced426340b0c320f0a0cfe10bc455` | 50, 51 (texts) |
| `DHS_Part_01_pp_00001-00455.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_01_pp_00001-00455.pdf | `b24483eccdfcd39167a7632afd8658f6207840c6ea09c9975e489449a6f0a262` | 342, 343 (texts) |

## From the released file to the pictures

```sh
curl -L -o DHS_Part_02_pp_00456-00909.pdf https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_02_pp_00456-00909.pdf
sha256sum DHS_Part_02_pp_00456-00909.pdf            # must equal the table above (likewise Part_04 and Part_01)
pdftoppm -r 300 -f 52 -l 53 -png DHS_Part_02_pp_00456-00909.pdf DHS_Part_02_p
sha256sum DHS_Part_02_p-052.png DHS_Part_02_p-053.png   # must equal sha256_of_the_image in data/pages.tsv
python3 -I -B build/build_cards.py --out out        # draws the four pictures and counts.tsv, elements.tsv, layout.tsv, cards.tsv
cd out && sha256sum -c ../build/EXPECTED.sha256     # the same bytes as in this folder
cd .. && python3 -I -B check_card.py                # the checks (CHECKS.md); --control plants a fault of each kind
```

The page images in `pages/` were made with `pdftoppm` (poppler 26.01.0) at 300 dpi. Card 3 is drawn from `pages/DHS_Part_02_p-052.png`, card 4 from `pages/DHS_Part_02_p-052.png` and `pages/DHS_Part_02_p-053.png`, by the rows of `data/input/cut_rows.tsv` (column `card`; each row's box and baseline on the page image; `word_gap`, the blank columns that count as a gap between words; `runs_on`, whether the row continues the paragraph of the row above it); `layout.tsv` gives every piece drawn, its box on the page, its scale and whether it is marked. Cut from the page image; no word changed. The build needs Python 3 with Pillow (12.1.1 used) and numpy; the fonts (Newsreader and Inter, SIL Open Font License) are in `build/fonts/`.
