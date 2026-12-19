# Homeland Security records released by Senator Rand Paul on December 18, 2026: counts and cards

Counts and cards drawn from the Department of Homeland Security records that the "Reading Room" page of Senator Rand Paul's Senate site
(https://www.paul.senate.gov/readingroom/) released under the heading "Department of Homeland Security Records from Chairman Paul's
Censorship Investigation", dated December 18, 2026 on that page. A card is a picture that shows cuts of the released pages or dated
lines in the pages' own words, with whose words each is, the file, the page and the number printed on the page.

Compiled by Kevin Bass (@kevinnbass). Corrections are welcome as issues: name the card and the page.

## What the records are

As fetched on 2026-12-18: 47 PDF files, 19,955 pages and 2,920,029,738 bytes in all. One file is the page's "One Pager" (1 page); the
other 46 are linked there as "Files Part 1" to "Files Part 44" (Parts 5 and 6 stand in two files each) and hold 19,954 pages. The
names of 42 files carry page ranges from 00001 to 19977 (the four files of Parts 5 and 6 carry none); five files as served hold fewer pages than the range in their name (Part 01: 452 for 455;
Part 02: 452 for 454; Part 03: 448 for 454; Part 40: 449 for 454; Part 41: 447 for 454), 23 pages fewer in all, and why is not known.
`SOURCE_FILES.tsv` lists every file with its address on the Senate site, its pages, its length and its sha256. The files themselves are
not in this repository (about 2.9 GB); each card's folder holds the text or the image of the pages it shows and says how to fetch a
file and find a page in it.

What the pages print about themselves, counted in the text layer of the 19,954 pages of the 46 files: every page holds the mark
"Released by Chairman Rand Paul" (on 31 of them other words of the page stand between its words). 12,712 pages hold "DHS to HGSAC
3-7-25", 12,710 of them beside "Tranche 1". Most pages hold one of four further labels, nearly always beside a page
number of its own: "CISA to Sen. Paul 1/26/23 Letter" (8,303 pages); "CISA to HJC 3/22/23 Letter & 4/28/23 Subpoena" (4,497 pages)
or "CISA to HJC 3/20/24 Letter" (285 pages); "DHS to CHS 5/10/2023" (1,216 pages) or "DHS to CHS 5/10/23 & 9/18/23" (2,741 pages);
and "CISA to HSGAC 7/21/2025 Letter" (883 pages). 2,029 pages hold none of the four. The same e-mail thread often stands in several files. Many names in the
e-mails are blanked.

The text layer of 7,147 of the 19,955 pages holds fewer than five words beside those marks: such a page is a picture.
7,088 of them embed a picture, 4,916 distinct pictures in all, because the same page stands in several files; 59 embed none. No search of the files' text sees the words on these pages. Each folder says under
"Limits" what that means for its count.

## What this repository is not

- It is not the "USAID Files" that usaid.gov posted (https://github.com/kevinnbass/usaid-files-data and
  https://github.com/kevinnbass/usaid-files-analysis), and it is not the State Department records of the same Reading Room
  (https://github.com/kevinnbass/state-gec-records-analysis). It is kept apart so that every picture in a repository rests on one source.
- The records were selected by those who produced and released them; the page that links them does not say what was left out. Nothing
  here is a share of the work of the Department of Homeland Security or of the Cybersecurity and Infrastructure Security Agency (CISA),
  and nothing here says what the records are mostly about.
- A card shows what its pages print. It names no person whose name is blanked, and each folder says under "Limits" what its pages do
  not say.

## What is here

| path | what |
|---|---|
| `SOURCE_FILES.tsv` | the 47 files: pages, length, sha256, address, the date the server gave, when fetched |
| `POSTED.md` | whether and where each card was posted by the compiler |
| `LICENSE.md` | the licences |
| `MANIFEST.sha256` | the sha256 of every file of this repository but itself |

Card folders stand under `posted/`, one row here for each as it enters.

To check that the files are as listed: `sha256sum -c MANIFEST.sha256`.
