# The disclaimer supplied for CISA's second comic names a foreign government or a nation-state four times. The disclaimer page of its third comic does not

![The two disclaimers side by side: four places marked in the text for the second comic, none in the text of the third.](card_1_the_count.png)

CISA, the Cybersecurity and Infrastructure Security Agency, has a series of comics on disinformation, called "Resilience". On July 4, 2022, its contractor sent it the disclaimer of "Bug Bytes", the second comic, and asked for approval or edits for the third. The [published "Bug Bytes"](https://www.cisa.gov/sites/default/files/publications/bug_bytes_graphic_novel_508_v2.pdf) prints that text word for word. It has "foreign government" three times and "nation-state" once. The copy of the third comic in the records, "Train Reaction", has neither on its disclaimer page.

## Limits

This page does not show:

- **Who changed the words, or why.** No page read says it.
- **When the second text was written.** Its page has no date.
- **That the third comic names no opponent at all.** The word "adversary" stands in both texts.
- **What stands on pages that could not be searched.** Many pages are pictures, and some of them have no transcription.

[All limits, each with its page](LIMITS.md)

## Files

- Data: [the four places](data/input/places.tsv) · [both texts, line by line](data/input/lines.tsv) · [every claim with its page](claims.tsv) · [everything drawn](elements.tsv)
- Rebuild: [how to draw the pictures again](REPRODUCE.md) · [the checks](CHECKS.md)

## Sources

Homeland Security records from the [reading room](https://www.paul.senate.gov/readingroom/) on Senator Rand Paul's Senate site, released December 18, 2026. The pages shown or quoted here are in:

- [DHS_Part_40_pp_17708-18161.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_40_pp_17708-18161.pdf)
- [DHS_Part_42_pp_18616-19069.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_42_pp_18616-19069.pdf)
- [DHS_Part_43_pp_19070-19523.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_43_pp_19070-19523.pdf)
- [DHS_Part_44_pp_19524-19977.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_44_pp_19524-19977.pdf)

The sha256 of every file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

## Check it

```sh
git clone https://github.com/kevinnbass/dhs-cisa-records-analysis.git
python3 -I -B dhs-cisa-records-analysis/posted/cisa_comics_disclaimer_foreign_government_card_set/check_card.py
```

The last line begins with `0 failures`.

## The other picture

### Both texts whole, cut from the pages. Numbered: the 4 places of card 1. Marked: the words that differ.

![Both texts whole, cut from the pages. Numbered: the 4 places of card 1. Marked: the words that differ.](card_2_the_pages.png)
