# The invitations of a federal working group on "information integrity" are labelled for 24 agencies and offices. The FBI, USAID and the State Department are on every list

![A table of 24 agencies and offices by meeting, from August 13, 2021, to October 28, 2022: 13 are on all seven lists, among them the FBI, USAID, CISA, State and the NSC. The CIA is on the first list only.](card_1_the_roster.png)

The group is the Information Integrity R&D Interagency Working Group, R&D for research and development. The records blank the names of the people invited and print the names of their agencies instead. The pictures draw the seven lists of meetings that were not canceled. Thirteen names are on all seven, and the CIA is on the first only. A reminder of August 3, 2021, has the first list again without the label NSC. Three lists of canceled meetings have the same thirteen names and NIST.

## Limits

This page does not show:

- **That anybody from an agency came.** A label stands for somebody who was invited.
- **The e-mails' own words.** We read the agency names as labels that were added for the release.
- **The group's report or plan.** Neither was found in the records.
- **What stands on pages that could not be searched.** Many pages are pictures, and some of them have no transcription.

[All limits, each with its page](LIMITS.md)

## Files

- Data: [every meeting with its page and labels](data/input/meetings.tsv) · [the counts](counts.tsv) · [every claim with its page](claims.tsv) · [everything drawn](elements.tsv)
- Rebuild: [how to draw the pictures again](REPRODUCE.md) · [the checks](CHECKS.md)

## Sources

Homeland Security records from the [reading room](https://www.paul.senate.gov/readingroom/) on Senator Rand Paul's Senate site, released December 18, 2026. The pages shown or quoted here are in:

- [DHS_Part_41_pp_18162-18615.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_41_pp_18162-18615.pdf)

The sha256 of every file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

## Check it

```sh
git clone https://github.com/kevinnbass/dhs-cisa-records-analysis.git
python3 -I -B dhs-cisa-records-analysis/posted/information_integrity_working_group_roster_card_set/check_card.py
```

The last line begins with `0 failures`.

## The other pictures

### July 30, 2021: an invitation to the first meeting of the Information Integrity R&D Interagency Working Group. The release labels the blanked recipients of that invitation with the agency's name: 17 agencies and offices.

![July 30, 2021: an invitation to the first meeting of the Information Integrity R&D Interagency Working Group. The release labels the blanked recipients of that invitation with the agency's name: 17 agencies and offices.](card_2_the_founding_page.png)

### May 27, 2022: the agenda lists three briefings on reports in information integrity, the first two by their co-authors, among them Chris Krebs, printed as the former Director of CISA.

![May 27, 2022: the agenda lists three briefings on reports in information integrity, the first two by their co-authors, among them Chris Krebs, printed as the former Director of CISA.](card_3_the_agenda_of_may_27_2022.png)

### Nov. 2022: a roll-up sent to CISA addresses says its team passed its inputs for the draft IIRD report to DHS Science and Technology, which was to pass them on to the IIRD working group.

![Nov. 2022: a roll-up sent to CISA addresses says its team passed its inputs for the draft IIRD report to DHS Science and Technology, which was to pass them on to the IIRD working group.](card_4_the_draft_report.png)
