# Limits of this card set (the days of mail between Homeland Security and four platforms, January 2020 to October 2022)

Every sentence below names its page, its table or its search. The tables are in data/input/ (record E's tables, copied with
their sha256 in data/input/SOURCE_SHA256.txt); the rule they were made by is data/input/rule.txt.

## What a day says, and what it does not
THE FIRST LIMIT: a day count says nothing about what a day's mail was about. A day says that the release prints mail between the
two sides that day; it says nothing of what was asked or done. The texts and cards say "the release prints mail between" and "on N
different days" (a single message "writes"), and name a message only by its own subject line as printed, or by its own first
sentence and signature. The
subject lines read on the images for this pack (tools/READ_ON_THE_IMAGE.tsv) are of three kinds:
- forwarded reports, "Case #CIS-MIS..." (DHS_Part_01 file page 63, Nov. 3, 2020; file page 119, Oct. 31, 2020; DHS_Part_01 file
  page 361, Oct. 9, 2020, Microsoft);
- scheduling and standing calls ("Industry/Gov Meeting at Twitter", DHS_Part_03 file page 376; "CALL: DHS/FB", Part-6.1 file page
  33; "RE: Comms Check", DHS_Part_27 file page 428; "Meeting Request: Industry and Sector Risk Management Partners", DHS_Part_24
  file page 353);
- the platforms' own notices ("CIB Takedown", DHS_Part_21 file page 302; "April CIB Monthly Report", DHS_Part_03 file page 358;
  "Google/YouTube Coordinated Influence Operations Bulletin", DHS_Part_03 file page 354).
The threads of forwarded reports carry CISA's standing notice; they are the records owner's to read and table. This pack shows
their headers and subject lines only, never the reports.

The Feb. 18, 2022 header (DHS_Part_24 file page 353, printed Page 003569; card 4), read on the page image at 300 dpi: the subject
line "Meeting Request: Industry and Sector Risk Management Partners"; the message's first sentences, "As Russian-Ukrainian
geopolitical tensions escalate, CISA is looking to convene our industry partners and our critical infrastructure Sector Risk
Management Agencies (IT, telecommunications, finance, energy, etc.) to discuss potential risks, response postures, and opportunities
for coordination. The intent of the forum would be to share the current threat landscape and information across the two groups,
along with our interagency partners, similar to what we do in the election security space."; its signature, under a blanked name,
"Mis, Dis, and Mal-information (MDM) Team / Election Security Initiative / National Risk Management Center / Cybersecurity and
Infrastructure Security Agency". So that mail is a meeting request as Russian-Ukrainian tensions escalate, signed by the MDM Team.
The whole message stands on file page 353 (file page 354 is another message). Card 4's caption says so.

## The unit, in one sentence a reader can apply
A day counts when the release prints at least one e-mail header dated that day with a sender at one side's printed address and a
recipient (To or Cc) at the other's; a day counts once, both directions together, however many copies, header blocks or pages
print mail for it. So copies of a message in reply chains cannot raise a count (data/input/rule.txt, "THE UNIT"; build/days.py).

- The sides come from the printed address domain only (rule.txt, "SIDES"). Homeland Security is cisa.dhs.gov and every other
  dhs.gov address (hq.dhs.gov among them). Twitter: twitter.com. Facebook or Meta: fb.com, facebook, meta.com, instagram.
  Microsoft or LinkedIn. Google or YouTube (not googlegroups.com, a list host). Other federal agencies are kept apart and are in
  no count of the cards.
- The day is the date the Sent or Date line prints, with no change of time zone (rule.txt, "DATES"). A message sent late at night
  can print one date in one copy and the next in another: the copies of the Nov. 14, 2020 message print "11/14/2020 4:25:52 PM"
  and "1.1/14/2020 11:25:52 AM" (data/input/blocks.tsv, Twitter rows of 2020-11-14 and 2020-01-14).

## Calendar items count as mail
Every card's foot says: "Calendar invitations and cancellations between the addresses count as mail." A calendar invitation,
update or cancellation is a header block like any other under the rule (data/input/rule.txt, "THE UNIT"). Nine days rest only on
such items (the records owner's recount, point 4b; none falls in Oct. or Nov. 2020); the file and page of each are from
data/input/blocks.tsv (printed page in brackets):
- Twitter 2020-04-15: DHS_Part_19 file page 58 (001004) and DHS_Part_28 file page 211 (001278), "Invitation with note".
- Twitter 2020-05-28: DHS_Part_19 file page 55 (001001) and DHS_Part_28 file page 208 (001275), "Updated invitation with note".
- Twitter 2021-04-21: DHS_Part_21 file page 196 (002050), DHS_Part_30 file page 349 (002324) and Part-6.1 file page 6, "Twitter + DHS".
- Facebook or Meta 2020-04-15: Part-6.1 file page 33 (002628), "CALL: DHS/FB".
- Facebook or Meta 2020-12-15: DHS_Part_22 file page 40 (002348), DHS_Part_31 file page 193 (002622) and Part-6.1 file page 27,
  "CALL: USG/Industry".
- Facebook or Meta 2022-10-17: DHS_Part_28 file pages 78, 80 and 82 (001146, 001148, 001150), "[Prep] USG | Industry Call (Monthly)"
  (as the text layer prints it: "[Prep] USG 1 Industry Ca II (Monthly)").
- Facebook or Meta 2022-10-25: DHS_Part_28 file pages 74 and 76 (001142, 001144). File page 74, read on the image at 300 dpi
  (pages/DHS_Part_28_p-074.png): from a meta.com address, Sent 10/25/2022 4:57:24 PM, subject "Canceled: [Prep] USG | Industry Call
  (Monthly)", a cancellation (Start 10/26/2022 6:00:00 PM). This is Facebook's last day.
- Microsoft or LinkedIn 2020-05-29: DHS_Part_19 file page 223 (001169) and DHS_Part_28 file page 376 (001443).
- Microsoft or LinkedIn 2020-06-15: DHS_Part_19 file page 219 (001165) and DHS_Part_28 file page 372 (001439).
Without these days Facebook or Meta would count 147 by this table and end on June 8, 2022 (the owner's recount gives 149 by its own
count), Twitter 89, Microsoft or LinkedIn 38; Google or YouTube has none.

## One message on two clocks: one day removed
The release prints some messages in two copies whose times differ by four to five hours with the same minutes and seconds (one copy
on another clock), so the copies can fall on two dates. The records owner's recount found six such messages: Twitter Oct. 21 and 22,
2020 (Part-5.1 file page 154 prints the Oct. 22 copy); Twitter Nov. 19 and 20, 2020; Facebook Nov. 3 and 4, 2020; Facebook Sept. 9
and 10, 2021; Google Nov. 10 and 11, 2020; Facebook July 13 and 14, 2021 (the finding and the pages are the owner's; its recount,
point 4c). Only one day rests on such a copy alone, and it is removed: Facebook or Meta Sept. 10, 2021, whose one message ("Re: Sync
tomorrow") prints "9/10/2021 12:27:44 AM" on DHS_Part_21 file page 208 (and Part-6.1 file page 18) and "9/9/2021 8:27:44 PM" on
DHS_Part_21 file page 168. The removal is listed with its reason in data/input/days_excluded.tsv and made by build/days.py:
Facebook or Meta 152 to 151 days (2021: 27 to 26). By the owner's recount the other five fall on days that count for other mail as well.

## One set of numbers: without the agency's list mailings
The cards and texts print ONE set: days with at least one header that is not a list mailing (a header whose To and Cc print 10 or
more address domains, CISA's Election Infrastructure lists to election vendors; rule.txt, "LIST MAILINGS"; data/input/days.tsv
column blocks_not_list_mailing). What leaving them out does, by record E's counts (data/input/counts.tsv, sections "1 total" and
"1b total"): Facebook or Meta 153 to 152 (151 after the day removed above), Twitter 96 to 95, Microsoft or LinkedIn 56 to 40, Google or YouTube 33 to 31. Amazon is
not drawn: 19 of its 22 days come only from list mailings (record E, result.md point 3).

## This round's correction of record E (read on the page images)
Record E read seven header blocks whose Sent line prints the month as a digit, a sign and a digit ("1.1/6/2020", "1'1/11/2020",
"1.2/2/2020", "1.1/14/2020") as January. On the image the two named as first days print November:
- DHS_Part_19 file page 96 (printed Page 001042): "11/6/2020 12:15:08 PM" (record E's first Twitter day, Jan. 6, 2020);
- DHS_Part_04 file page 153 (printed Page 001859): "11/11/2020 3:41:32 AM" (record E's first Google day, Jan. 11, 2020).
build/days.py (DAMAGED) leaves out all seven blocks; four cells go (Twitter Jan. 6, Jan. 14 and Feb. 2, 2020; Google Jan. 11,
2020): Twitter 95 to 92, Google 31 to 30. The pages of the other two dates (DHS_Part_19 file page 88 and DHS_Part_28 file page 241,
"1.1/14/2020"; DHS_Part_17 file page 189 and DHS_Part_26 file page 210, "1.2/2/2020") were NOT read on the image: they go on the
pattern, and on the text layer the same messages print under 2020-11-14 and 2020-12-02 with the same minutes and seconds in
other copies (blocks.tsv). The search for more of the kind (tools/same_message_two_days.py in the round's folder, output kept
beside it): the same sender, minute and subject printed on two different days. It ran over record E's header blocks, which come
from the text layers only; the records owner's transcriptions of picture pages were not searched by it. Over those blocks it finds
the known Google case (its control) and one other key: CISA to Facebook or Meta at 2:04 on Jan. 12 and Jan. 19, 2022, a week
apart, kept as two days (not read on the image).

## Floors: what is not counted
- An independent recount by the records' owner (its own parser over the 47 text layers, each difference read on the page image)
  found further days this table misses: by its count the release shows Twitter 95, Facebook 154, Google 31 and Microsoft 41 days.
  The cards print the floors of this table (Twitter 92, Facebook or Meta 151, Google or YouTube 30, Microsoft or LinkedIn 40); the
  further days are not taken into this round's counts.
- Names printed without an address count for no side (rule.txt, "LEFT OUT"). Header blocks so left out
  (data/input/no_address_blocks.tsv): Twitter 512 with a sender printed by name only, 91 with the sender empty or blanked, 62
  with no recipient at a federal address; Facebook or Meta 510, 141 and 94; Microsoft or LinkedIn 94, 57 and 10; Google or
  YouTube 98, 33 and 2. Most such senders are CISA staff in the Exchange form (record E, PLAN.md, "Names without an address").
  So the agency-to-platform side of every count is low.
- 233 header blocks with a damaged or unreadable date are left out and listed (data/input/dates_left_out.tsv).
- Pages whose text layer is empty count for nothing: record E reports 7,538 of the 19,955 pages with under 200 characters of
  text (record B). The records owner reports that all 454 pages of DHS_Part_44 are pictures, and that it has transcribed the
  picture pages of DHS_Part_41 to 43 except nine: DHS_Part_43 file pages 446 to 454 are not transcribed. No transcription of a
  picture page is in any count here: record E's earlier pass over transcriptions found at least 38 further (platform, side, day)
  cells as leads (record E, picture_page_new_days.tsv), and the owner's newer transcriptions of DHS_Part_41 to 43 were not
  searched for days by this round. Every count is "at least".
- A very long To list is read to its 25th line only (record B's parser): a platform address past it is not counted (record E,
  result.md, "Floors only").

## Private persons
No private person's name, account or post address is typed in a table, text or card of this pack. The subject lines shown (Q03,
Q04 of claims.tsv) name no account. The names on the cards are officials and staff as the pages print them (Brian Scully,
Matthew Masterson; in the texts also Yoel Roth of Twitter, DHS_Part_01 file page 9).

## Earlier productions
Each page used carries the label of an earlier production (DHS_Part_03 file page 376 "Tranche 7"; DHS_Part_24 file page 353
"Tranche 13", data/pages.tsv). No card or text calls a page new.
