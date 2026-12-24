# The earliest of 136 e-mails in which CISA passed a report on to a company is of March 3, 2020, eight months before the 2020 election

![136 e-mails by month: 9 in March 2020, 1 in June, 1 in August, 5 in September, 64 in October, 51 in November, 3 in December, 2 in February 2021; and by company.](card_1_when_it_started.png)

CISA is the Cybersecurity and Infrastructure Security Agency of the Department of Homeland Security. At least 136 e-mails pass a report on to a company and carry its notice, which says that the agency "is not the originator of this information". The last is of February 1, 2021. Nine are of March 2020, all sent by Brian Scully of CISA. The first began with an address at the Colorado Secretary of State, which asked CISA staff: "Anything we can reach out to Twitter about?" Scully passed it on to Facebook.

## Limits

This page does not show:

- **That it was the first of all.** An earlier one may stand on a page without a transcription, or carry no notice.
- **That the companies always agreed.** On one of the nine, Twitter wrote: "The account is not in violation of any policies."
- **Who the members of the public were.** Their names and accounts are not shown.
- **What stands on pages that could not be searched.** Many pages are pictures, and some of them have no transcription.

[All limits, each with its page](LIMITS.md)

## Files

- Data: [every e-mail with its pages](data/input/emails.tsv) · [the counts](counts.tsv) · [every claim with its page](claims.tsv) · [everything drawn](elements.tsv)
- Rebuild: [how to draw the pictures again](REPRODUCE.md) · [the checks](CHECKS.md)

## Sources

Homeland Security records from the [reading room](https://www.paul.senate.gov/readingroom/) on Senator Rand Paul's Senate site, released December 18, 2026. The pages shown or quoted here are in:

- [DHS_Part_09_pp_03634-04087.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_09_pp_03634-04087.pdf)
- [DHS_Part_12_pp_04996-05449.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_12_pp_04996-05449.pdf)

The sha256 of every file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

## Check it

```sh
git clone https://github.com/kevinnbass/dhs-cisa-records-analysis.git
python3 -I -B dhs-cisa-records-analysis/posted/cisa_reports_passed_march_2020_card_set/check_card.py
```

The last line begins with `0 failures`.

## The other pictures

### One morning, March 13, 2020: CISA's Brian Scully passes a tweet on to four companies, and Twitter writes back.

![One morning, March 13, 2020: CISA's Brian Scully passes a tweet on to four companies, and Twitter writes back.](card_2_one_morning_march_13_2020.png)

### The first, March 3, 2020. A Colorado Secretary of State address writes to CISA staff: "Anything we can reach out to Twitter about?" Brian Scully passes it on to Facebook.

![The first, March 3, 2020. A Colorado Secretary of State address writes to CISA staff: "Anything we can reach out to Twitter about?" Brian Scully passes it on to Facebook.](card_3_the_first_march_3_2020.png)

### March 25, 2020: Brian Scully passes a State Department Global Engagement Center report on to Google, Twitter and Facebook.

![March 25, 2020: Brian Scully passes a State Department Global Engagement Center report on to Google, Twitter and Facebook.](card_4_march_25_2020_the_state_department_report.png)
