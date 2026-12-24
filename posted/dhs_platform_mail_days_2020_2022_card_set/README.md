# The records print mail between Homeland Security and Facebook on at least 151 different days, and Twitter on at least 92, from 2020 to 2022

![Bars by month from January 2020 to October 2022 for four companies: Facebook or Meta 151 days, Twitter 92, Microsoft or LinkedIn 40, Google or YouTube 30.](card_1_the_months.png)

A day counts when the records print an e-mail of that date between a Homeland Security address and an address of the company, in either direction. Copies do not raise the count. Microsoft or LinkedIn has at least 40 such days, Google or YouTube 30. In the 61 days from October 1 to November 30, 2020, Twitter has 36.

## Limits

This page does not show:

- **What the mail was about.** The subject lines are of forwarded reports, of meetings, and of the companies' own notices.
- **That somebody wrote a message every day.** Calendar invitations count as mail, and nine days rest only on them.
- **The exact number.** Pages that are pictures are not in the count.

[All limits, each with its page](LIMITS.md)

## Files

- Data: [every day, before the corrections in the limits](data/input/days.tsv) · [every header with its page](data/input/blocks.tsv) · [the rule of the count](data/input/rule.txt) · [the counts](counts.tsv) · [everything drawn](elements.tsv)
- Rebuild: [how to draw the pictures again](REPRODUCE.md) · [the checks](CHECKS.md)

## Sources

Homeland Security records from the [reading room](https://www.paul.senate.gov/readingroom/) on Senator Rand Paul's Senate site, released December 18, 2026. The pages shown or quoted here are in:

- [DHS_Part_01_pp_00001-00455.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_01_pp_00001-00455.pdf)
- [DHS_Part_03_pp_00910-01363.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_03_pp_00910-01363.pdf)
- [DHS_Part_19_pp_08174-08627.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_19_pp_08174-08627.pdf)
- [DHS_Part_24_pp_10444-10897.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_24_pp_10444-10897.pdf)
- [DHS_Part_28_pp_12260-12713.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_28_pp_12260-12713.pdf)

The sha256 of every file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

## Check it

```sh
git clone https://github.com/kevinnbass/dhs-cisa-records-analysis.git
python3 -I -B dhs-cisa-records-analysis/posted/dhs_platform_mail_days_2020_2022_card_set/check_card.py
```

The last line begins with `0 failures`.

## The other pictures

### In the 61 days from Oct. 1 to Nov. 30, 2020, the release prints mail between Homeland Security and Twitter on at least 36 of them.

![In the 61 days from Oct. 1 to Nov. 30, 2020, the release prints mail between Homeland Security and Twitter on at least 36 of them.](card_2_the_election_weeks.png)

### A day counts when a header prints its date, a sender at one side and a recipient at the other.

![A day counts when a header prints its date, a sender at one side and a recipient at the other.](card_3_the_headers_2020.png)

### On Feb. 18, 2022, one header from a cisa.dhs.gov address lists Facebook, Twitter, Google and Microsoft addresses together.

![On Feb. 18, 2022, one header from a cisa.dhs.gov address lists Facebook, Twitter, Google and Microsoft addresses together.](card_4_the_header_2022.png)
