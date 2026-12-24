# The order under which CISA's contractor drafted the agency's third comic had $9,149,216.67 obligated by August 2022

![Three bars, the running total obligated under the order: $3,628,965.79 on Sept. 22, 2021, $4,834,545.79 on Feb. 16, 2022, $9,149,216.67 on Aug. 5, 2022. An outline: $15,732,398.66, the total that the order prints with all option periods.](card_1_the_award.png)

CISA, the Cybersecurity and Infrastructure Security Agency, has a series of comics on disinformation, called "Resilience". It gave the order to Cybermedia Technologies on Sept. 22, 2021. "Obligated" means that the government has bound itself to pay. The contractor's report for March 2022 says: "we drafted the first draft of the script for the third graphic novel". At least 8 monthly reports in a row, from March to October 2022, tell of a high school course. Seven of them plan it with the comics. In March 2023 a CISA e-mail said that the health agency CDC had asked for and received approval to make a comic on the COVID vaccine.

## Limits

This page does not show:

- **What the comics cost.** The order pays for much more, and no page read prints a sum for them.
- **That $15,732,398.66 was obligated.** That is the total with all option periods to 2026.
- **That a lesson was given.** The reports have plans, and one discussion with teachers and administrators.
- **That CDC's comic was paid for or made.**
- **What stands on pages that could not be searched.** Many pages are pictures, and some of them have no transcription.

[All limits, each with its page](LIMITS.md)

## Files

- Data: [the sums with their pages](data/input/steps.tsv) · [the eight reports](data/input/reports.tsv) · [every claim with its page](claims.tsv) · [everything drawn](elements.tsv)
- Rebuild: [how to draw the pictures again](REPRODUCE.md) · [the checks](CHECKS.md)

## Sources

Homeland Security records from the [reading room](https://www.paul.senate.gov/readingroom/) on Senator Rand Paul's Senate site, released December 18, 2026. The pages shown or quoted here are in:

- [DHS_Part_42_pp_18616-19069.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_42_pp_18616-19069.pdf)
- [DHS_Part_43_pp_19070-19523.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_43_pp_19070-19523.pdf)
- [DHS_Part_44_pp_19524-19977.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_44_pp_19524-19977.pdf)

The sha256 of every file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

## Check it

```sh
git clone https://github.com/kevinnbass/dhs-cisa-records-analysis.git
python3 -I -B dhs-cisa-records-analysis/posted/cisa_comics_award_high_school_course_plan_cdc_card_set/check_card.py
```

The last line begins with `0 failures`.

## The other pictures

### From March to October 2022, at least 8 monthly reports in a row from CISA's contractor carry a high school course: a plan in 7 of them, No. 6 to 12; in No. 13, "a discussion with high school teachers and administrators".

![From March to October 2022, at least 8 monthly reports in a row from CISA's contractor carry a high school course: a plan in 7 of them, No. 6 to 12; in No. 13, "a discussion with high school teachers and administrators".](card_2_the_schools.png)

### March 6, 2023, a CISA writer whose name is blanked: "CDC requested and received approval to create a graphic novel focused on the COVID vaccine." Below, the contractor's report for that month.

![March 6, 2023, a CISA writer whose name is blanked: "CDC requested and received approval to create a graphic novel focused on the COVID vaccine." Below, the contractor's report for that month.](card_3_cdc.png)
