# At least 25 calls with platform companies were set on Homeland Security calendars, from February 2020 to November 2022

![A mark for each of the 25 calls by date and company: Facebook or Meta on 19, Twitter on 7, Google on 5, Microsoft on 2, five others on 1.](card_1_the_calls.png)

One call is one invitation or calendar entry with its own date and title, and copies are counted once. A Facebook or Meta address sent 13 of the invitations, Twitter 2, Homeland Security or its agency CISA 5. Ten of the 25 belong to one series between the U.S. government and the companies, the "USG | Industry Call" and the calls to prepare it. Two of the ten are counted there by their titles alone.

## Limits

This page does not show:

- **That a call took place.** An invitation is a plan, and the one for October 26, 2022, was canceled the day before.
- **What was said.** The records have agendas, and no page read has the words of a call.
- **Every call.** Invitations on pages that could not be searched are missing.

[All limits, each with its page](LIMITS.md)

## Files

- Data: [every call with its page](data/input/calls.tsv) · [what was not counted, and why](data/input/not_counted.tsv) · [every claim with its page](claims.tsv) · [everything drawn](elements.tsv)
- Rebuild: [how to draw the pictures again](REPRODUCE.md) · [the checks](CHECKS.md)

## Sources

Homeland Security records from the [reading room](https://www.paul.senate.gov/readingroom/) on Senator Rand Paul's Senate site, released December 18, 2026. The pages shown or quoted here are in:

- [DHS_Part_03_pp_00910-01363.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_03_pp_00910-01363.pdf)
- [DHS_Part_04_pp_01364-01817.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_04_pp_01364-01817.pdf)
- [DHS_Part_09_pp_03634-04087.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_09_pp_03634-04087.pdf)
- [DHS_Part_19_pp_08174-08627.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_19_pp_08174-08627.pdf)
- [DHS_Part_21_pp_09082-09535.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_21_pp_09082-09535.pdf)
- [DHS_Part_22_pp_09536-09989.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_22_pp_09536-09989.pdf)
- [DHS_Part_25_pp_10898-11351.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_25_pp_10898-11351.pdf)
- [DHS_Part_28_pp_12260-12713.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_28_pp_12260-12713.pdf)
- [DHS_Part_29_pp_12714-13167.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/DHS_Part_29_pp_12714-13167.pdf)

The sha256 of every file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

## Check it

```sh
git clone https://github.com/kevinnbass/dhs-cisa-records-analysis.git
python3 -I -B dhs-cisa-records-analysis/posted/cisa_platform_calls_2020_2022_card_set/check_card.py
```

The last line begins with `0 failures`.

## The other pictures

### Set by a Facebook address: "Prep Mtg – occurs the second Wednesday of every 2 months".

![Set by a Facebook address: "Prep Mtg – occurs the second Wednesday of every 2 months".](card_2_the_standing_call.png)

### Jan. 30, 2020: a Facebook address sends CISA's Snell, Scully, Masterson and Hale a call for Feb. 7, 2020.

![Jan. 30, 2020: a Facebook address sends CISA's Snell, Scully, Masterson and Hale a call for Feb. 7, 2020.](card_3_february_2020.png)

### For Sept. 21, 2022, a Facebook address invited eight other platforms to the standing call.

![For Sept. 21, 2022, a Facebook address invited eight other platforms to the standing call.](card_4_september_2022.png)
