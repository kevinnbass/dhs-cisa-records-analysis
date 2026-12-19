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
7,088 of them embed a picture, 4,916 distinct pictures in all, because the same page stands in several files; 59 embed none. No
search of the files' text sees the words on these pages. Each folder says under "Limits" what that means for its count.

CORRECTED 2026-12-18 (US Central): that count is too low. 463 more pages, all in DHS_Part_41 to DHS_Part_44 (49, 199, 145 and 70
pages), hold in their text layer only the marks and a handling banner ("Not for Further Distribution // May Contain Personally
Identifiable, Procurement Sensitive, ..."): they are pictures too, so at least 7,610 pages are pictures, and every page of
DHS_Part_44 is one. Transcribed by machine: the first 7,147 (4,958 of their 4,975 distinct pictures; the service declined
17) and 454 of the 463; nine pages are not transcribed (DHS_Part_43, file pages 446 to 454). Where a folder here says "393 picture pages of DHS_Part_41 to 43 are not transcribed", that was so when it was written; 384 of them were transcribed later the same night, and a search of them for the words of CISA's notice, for "CDC", and for "high school", "curriculum", "student" and "classroom" found none. A transcription is a lead: a line stands
on a card only after it was read on the image of its page. A statement in a folder here that "no page" shows something holds for
the pages read and the pages transcribed.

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
| `posted/cisa_reports_passed_to_companies_card_set/` | four pictures of one entry: the e-mails in which the Cybersecurity and Infrastructure Security Agency (CISA) passed a report on to a company under its notice ("CISA affirms that it neither has nor seeks the ability to remove or edit what information is made available on social media platforms."), June 12, 2020 to Feb. 1, 2021. At least 127 such e-mails, copies counted once, on the pages whose text can be searched: by company (Twitter 80, Facebook 27, Google 10, Twilio 5, Microsoft 3, more than one company 2) and by who had made the report (a state or local election official 101); and what the company answered on the pages (its answer says it acted 31; received, reviewing or escalated 51; no reply on these pages 37; no violation or no action 6; other 2). The third and fourth pictures show one e-mail thread of election night, Nov. 3, 2020, cut from its page images (DHS_Part_02, file pages 52 and 53; lines re-broken to fit, no word changed): Twitter's answer "This tweet has been actioned for misinformation." and Twitter's second answer, "Quick update. This was a false positive, with accurate information. The tweet and the account have been reinstated."; and the forward of the Georgia report with CISA's notice whole. Every count is a floor: the picture pages of the release were not read for it. READ LATER (2026-12-18, after the pictures were posted; the pictures and the folder stay as posted): the picture pages were transcribed by machine (4,958 of 4,975 distinct pictures; the service declined 17), the notice was found on 250 of them, and those pages were read twice. All but nine of their e-mails were copies of e-mails already counted. The nine others were sent in March 2020 (March 3, 13, 17 and 25; DHS_Part_09 file pages 270 to 284 and DHS_Part_12 file pages 240 to 245) and carry a shorter notice, without the sentence quoted above: with them the count is at least 136, from March 3, 2020 (Twitter 83, Facebook 30, Google 12, Twilio 5, Microsoft 4, more than one company 2; the answers that say the company acted stay at 31). `LIMITS.md` there says what the counts do not hold; `REPRODUCE.md` says how to rebuild the pictures and check every element |
| `posted/cisa_comics_award_high_school_course_plan_cdc_card_set/` | three pictures of one entry on the task order under which the third graphic novel of CISA's "Resilience" series was written, and on where the novels were to go. The award: CISA's task order 70RCSA21FR0000081 to Cybermedia Technologies obligated $3,628,965.79 at signing (Sept. 22, 2021), $4,834,545.79 in total after a change of Feb. 16, 2022 and $9,149,216.67 after Option Period 1 (Aug. 5, 2022); the order prints "The total amount of award: $15,732,398.66." with all four option periods, which is not money obligated or paid. The order buys support to identify mis-, dis- and mal-information activities, content development and production; no page read prints what the novels cost under it. The high school course plan: at least eight monthly reports of the contractor in a row, March to October 2022, carry it (a plan in reports No. 6 to 12, which name the Resilience graphic novel series; in No. 13 a discussion with high school teachers and administrators in Rhode Island); no page read shows a lesson given to a student. CDC: a CISA message of March 6, 2023, "CDC requested and received approval to create a graphic novel focused on the COVID vaccine.", and the contractor's report for that month; no page read shows that novel funded or made. `LIMITS.md` there gives each limit with its page and its search; `REPRODUCE.md` says how to rebuild the pictures and check every element |
| `posted/cisa_comics_title_tests_believability_card_set/` | two pictures of one entry on how the title of the third graphic novel of CISA's "Resilience" series was scored. An e-mail of May 23, 2022 from Zach Schwitzky (a yourtrustedpartners.net address), with three CISA addresses in copy, gives two tables, "U.S. Adults" and "Essential Workers", with Virality, Believability and PFI for four titles, and says: "For context, Believability quantifies the likelihood of U.S. Adults or Essential workers finding the title believable, credible, and/or trustworthy." "Train Reaction" has the highest Believability in both tables (108 and 136). The contractor's monthly report for May 2022: "As it stands currently, 'Train Reaction,' which obtained the highest Believability with U.S. Adults and Essential Workers, will be the title of the latest graphic novel." The page prints no unit or scale for the scores and does not say whether people were asked or a model predicted; the script was already called "Train Reaction" in the thread before the test. `LIMITS.md` there gives each limit with its page and its search; `REPRODUCE.md` says how to rebuild the pictures and check every element |
| `posted/cisa_comics_disclaimer_foreign_government_card_set/` | two pictures of one entry on the disclaimers of CISA's "Resilience" graphic novels. The disclaimer of the second novel, "Bug Bytes", as CISA's contractor quotes it on July 4, 2022 when asking CISA to review it for the third novel, names a foreign government three times and a nation-state once ("foreign government-backed disinformation campaigns", "a foreign government", "a foreign government-backed campaign", "actual nation-state adversary activity"); the disclaimer page of the copy of the third novel, "Train Reaction", in the release names neither, and reads "CISA respects the first amendment rights of all U.S. persons without restriction." where the earlier text reads "CISA celebrates the First Amendment rights ...". Both texts stand whole on the second picture, cut from the pages. The published "Bug Bytes" on cisa.gov, a public file that is not a page of the release, prints the quoted disclaimer word for word. No page read says who changed the wording or why; the copy of the third novel is undated. `LIMITS.md` there gives each limit with its page and its search; `REPRODUCE.md` says how to rebuild the pictures and check every element |
| `POSTED.md` | whether and where each card was posted by the compiler |
| `LICENSE.md` | the licences |
| `MANIFEST.sha256` | the sha256 of every file of this repository but itself |

To check that the files are as listed: `sha256sum -c MANIFEST.sha256`.
