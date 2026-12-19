# Reproducing the card set: when CISA started passing reports on to companies (March 2020), in the Homeland Security records released by Senator Rand Paul

This folder reads nothing outside itself.

| picture | what it shows |
|---|---|
| `card_1_when_it_started.png` | the count of e-mails in which CISA passed a report on to a company, by month (March 2020 marked, the election marked) and by company |
| `card_2_one_morning_march_13_2020.png` | March 13, 2020 as a flow by the printed times, with cuts of DHS_Part_09 file pages 277 and 278 |
| `card_3_the_first_march_3_2020.png` | March 3, 2020: Colorado's words, Masterson's words, Facebook's answer; cuts of DHS_Part_09 file pages 283 and 284 |
| `card_4_march_25_2020_the_state_department_report.png` | March 25, 2020: Scully's forward to Facebook and CISA's notice whole; cut of DHS_Part_12 file page 244 |

The words on the cards are cells of `data/input/card.tsv` and `data/input/flow.tsv` with their `{slots}` filled from `counts.tsv`, the companies named in `data/input/emails.tsv`, or the fixed labels of `build/card.py` (LABELS). Every number is made by `build/card.py` (make_counts) from `data/input/emails.tsv`, one row an e-mail with its file and page, made from the records owner's ruled table (`data/RULED_TABLE.tsv`).

## The files

| file | address | sha256 of the file | pages used (images in pages/) |
|---|---|---|---|
| `DHS_Part_09_pp_03634-04087.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_09_pp_03634-04087.pdf | `7152cf8adf8a7d8e149130c8387fbe2a9ad4ef05198c87503fe456ab2bcdadfd` | 270, 274, 276, 279 to 282 (texts and notes), 277, 278 (card 2), 283, 284 (card 3) |
| `DHS_Part_12_pp_04996-05449.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_12_pp_04996-05449.pdf | `e3ea8f4fea6bab561b4d23a3ad1c7e3c7514a168d4111b2d7e3ad02f7fa001b6` | 240, 241, 242, 245 (texts and notes), 244 (card 4) |

## From the released file to the pictures

```sh
curl -L -o DHS_Part_09_pp_03634-04087.pdf https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_09_pp_03634-04087.pdf
sha256sum DHS_Part_09_pp_03634-04087.pdf            # must equal the table above (likewise Part_12)
pdftoppm -r 300 -f 270 -l 284 -png DHS_Part_09_pp_03634-04087.pdf DHS_Part_09_p
pdftoppm -r 300 -f 240 -l 245 -png DHS_Part_12_pp_04996-05449.pdf DHS_Part_12_p
sha256sum DHS_Part_09_p-277.png ...                 # must equal sha256_of_the_image in data/pages.tsv
python3 -I -B build/build_cards.py --out out        # draws the four pictures and counts.tsv, elements.tsv, layout.tsv, cards.tsv
cd out && sha256sum -c ../build/EXPECTED.sha256     # the same bytes as in this folder
cd .. && python3 -I -B check_card.py                # the checks (CHECKS.md); --control plants a fault of each kind
```

The page images in `pages/` were made with `pdftoppm` (poppler 26.01.0) at 300 dpi. The pages are pictures: the words of each, as read on the image, are in `data/read_on_the_image/` and in `data/pages.tsv` (column file_text_as_json_string), with the transcription beside them as a lead. The cuts follow the rows of `data/input/cut_rows.tsv` (column `card`; each row's box and baseline on the page image; `word_gap`; `runs_on`); `layout.tsv` gives every piece drawn, its box on the page, its scale and whether it is marked. The build needs Python 3 with Pillow and numpy; the fonts (Newsreader and Inter, SIL Open Font License) are in `build/fonts/`.

From the owner's table to this folder (outside this folder, by the builder): `python3 -I -B tools/take_table.py <EMAILS_ruled.tsv> <COUNTS.tsv>` in the round folder; it refuses unless every count equals COUNTS.tsv.
