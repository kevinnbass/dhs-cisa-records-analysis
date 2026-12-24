# Four titles for CISA's third comic were scored for "Believability". The highest, "Train Reaction", became the title

![Bars for four titles in two groups, U.S. adults and essential workers: Big Bad Robot 103 and 96, Loco Motive 102 and 131, Rage Against Machines 88 and 132, Train Reaction 108 and 136.](card_1_the_score.png)

CISA, the Cybersecurity and Infrastructure Security Agency, has a series of comics on disinformation, called "Resilience". An e-mail of May 23, 2022, with three CISA addresses in copy, gives scores for four possible titles. Believability means how likely people are to find a title "believable, credible, and/or trustworthy". "Train Reaction" has 108 for U.S. adults and 136 for essential workers, the highest in both tables. The contractor's report for that month says it "will be the title of the latest graphic novel". The e-mail's own subject already names the script "CISA Train Reaction Script v2".

## Limits

This page does not show:

- **What the numbers are in.** The page prints no unit and no scale.
- **That anybody was asked about these titles.** The e-mail does not say. The contractor's reports describe Believability as predicted by a model built on survey data.
- **Why CISA chose the title.** No page of the agency that was read gives a reason.
- **That the comic was published.**
- **What stands on pages that could not be searched.** Many pages are pictures, and some of them have no transcription.

[All limits, each with its page](LIMITS.md)

## Files

- Data: [the scores as printed](data/input/scores.tsv) · [every claim with its page](claims.tsv) · [everything drawn](elements.tsv)
- Rebuild: [how to draw the pictures again](REPRODUCE.md) · [the checks](CHECKS.md)

## Sources

Homeland Security records from the [reading room](https://www.paul.senate.gov/readingroom/) on Senator Rand Paul's Senate site, released December 18, 2026. The pages shown or quoted here are in:

- [DHS_Part_40_pp_17708-18161.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_40_pp_17708-18161.pdf)
- [DHS_Part_42_pp_18616-19069.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_42_pp_18616-19069.pdf)
- [DHS_Part_44_pp_19524-19977.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_44_pp_19524-19977.pdf)

The sha256 of every file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

## Check it

```sh
git clone https://github.com/kevinnbass/dhs-cisa-records-analysis.git
python3 -I -B dhs-cisa-records-analysis/posted/cisa_comics_title_tests_believability_card_set/check_card.py
```

The last line begins with `0 failures`.

## The other picture

### "As it stands currently, 'Train Reaction,' which obtained the highest Believability with U.S. Adults and Essential Workers, will be the title of the latest graphic novel."

!["As it stands currently, 'Train Reaction,' which obtained the highest Believability with U.S. Adults and Essential Workers, will be the title of the latest graphic novel."](card_2_the_page.png)
