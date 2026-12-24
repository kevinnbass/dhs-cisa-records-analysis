# CISA passed reports on to companies in at least 127 e-mails, from June 2020 to February 2021. In 31, the company's answer says it acted

![Bars by company: Twitter 80, Facebook 27, Google 10, Twilio 5, Microsoft 3, more than one company 2; and by who had made the report.](card_1_the_count.png)

CISA is the Cybersecurity and Infrastructure Security Agency of the Department of Homeland Security. It passed on reports of posts, websites and messages. Counted are the e-mails that carry its notice, which says that the agency "is not the originator of this information", each once, however often it is printed. In 101 of them a state or local election official had made the report. In 37 no answer of the company stands on these pages. A later count that took in the pages that are pictures found 9 more, all of March 2020, so at least 136: [when it started](../cisa_reports_passed_march_2020_card_set/).

## Limits

This page does not show:

- **That CISA asked for a removal.** Its notice of November 3, 2020, says: "CISA makes no recommendations about how the information it is sharing should be handled or used by social media companies."
- **Why a company acted.** Only its own answer is counted.
- **That the reports were right.** Twitter took one action back: "This was a false positive, with accurate information."
- **E-mails without that notice.** Some are in the records and are not counted.
- **What stands on pages that could not be searched.** Many pages are pictures, and some of them have no transcription.

[All limits, each with its page](LIMITS.md)

## Files

- Data: [every e-mail with its pages](data/input/emails.tsv) · [the counts](counts.tsv) · [every claim with its page](claims.tsv) · [everything drawn](elements.tsv)
- Rebuild: [how to draw the pictures again](REPRODUCE.md) · [the checks](CHECKS.md)

## Sources

Homeland Security records from the [reading room](https://www.paul.senate.gov/readingroom/) on Senator Rand Paul's Senate site, released December 18, 2026. The pages shown or quoted here are in:

- [DHS_Part_01_pp_00001-00455.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_01_pp_00001-00455.pdf)
- [DHS_Part_02_pp_00456-00909.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_02_pp_00456-00909.pdf)
- [DHS_Part_04_pp_01364-01817.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_04_pp_01364-01817.pdf)

The sha256 of every file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

## Check it

```sh
git clone https://github.com/kevinnbass/dhs-cisa-records-analysis.git
python3 -I -B dhs-cisa-records-analysis/posted/cisa_reports_passed_to_companies_card_set/check_card.py
```

The last line begins with `0 failures`.

## The other pictures

### In at least 31 e-mails, the company's answer says it acted on the report. 37 have no reply on these pages.

![In at least 31 e-mails, the company's answer says it acted on the report. 37 have no reply on these pages.](card_2_what_the_companies_answered.png)

### Election night, Nov. 3, 2020. A DHS task-force mailbox (CFITF) writes to Twitter: "Please see the below report from GA." Thirty-one minutes later Twitter answers: "This tweet has been actioned for misinformation."

![Election night, Nov. 3, 2020. A DHS task-force mailbox (CFITF) writes to Twitter: "Please see the below report from GA." Thirty-one minutes later Twitter answers: "This tweet has been actioned for misinformation."](card_3_twitters_two_answers.png)

### The e-mail that passed the Georgia report on to Twitter carries this notice: "CISA affirms that it neither has nor seeks the ability to remove or edit what information is made available on social media platforms."

![The e-mail that passed the Georgia report on to Twitter carries this notice: "CISA affirms that it neither has nor seeks the ability to remove or edit what information is made available on social media platforms."](card_4_the_e-mail_and_its_notice.png)
