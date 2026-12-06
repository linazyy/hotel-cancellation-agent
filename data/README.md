# Data: `data/raw/hotels.csv`

The development dataset. **Never modified** (`CLAUDE.md`; `.claude/settings.json` blocks edits; every run checks its SHA-256).

- **Source:** Antonio, N., de Almeida, A. & Nunes, L. (2019). *Hotel booking demand datasets*. Data in Brief, 22, 41–49. https://doi.org/10.1016/j.dib.2018.11.126. Open access: Europe PMC PMC6297060. Column meanings below are paraphrased from the article's Table 1 ("Variables description"), read in full on 2026-12-05; quotes are marked.
- **What it is:** 119,390 bookings (rows) × 32 columns, for two hotels in Portugal (a city hotel and a resort hotel) with arrivals from July 2015 to August 2017. The article's two datasets (H1 resort, H2 city) are combined here, with the `hotel` column added.
- **One row = one booking.** There is no booking ID. 31,994 rows are exact copies of another row (`tests/reference.py`, row `duplicate_rows_raw`; `plan.md`, method item 7).
- **Timing.** The article says the values come from the booking change log "with a timestamp relative to the day prior to arrival date". So a column can hold information recorded after the booking was made. This is why some columns are excluded as leakage or post-booking (see the last column).
- **Known at booking?** "yes" = set when the booking is made. "yes*" = set at booking, but the value is the one recorded the day before arrival, so it may have been changed after booking (`booking_changes` counts such changes). "no" = recorded after the booking or with the outcome. "I am not sure" = the article does not settle it; the reason is given. These are judgements from the article's Table 1 and the timing note above, not tested facts.
- **Missing values.** The article says the source system has no missing data. In `agent` and `company`, `NULL` means "not applicable", not missing. In this file, `children` has 4 rows coded `NA`, and `country` has 488 rows coded `NULL`.
- **Currency.** The article does not state the currency of `adr`. EUR is likely because both hotels are in Portugal, but **I am not sure**. So `mapping.json` leaves `currency` empty and reports say "in the file's currency (assumed EUR)".

Observed values (type, range, levels) come from `tests/reference.py` → [results/reference/hotels_columns.csv](../results/reference/hotels_columns.csv). The outcome coding comes from the same script → `results/reference/hotels_reference.csv`.

## Columns

"Agent use" says how the cancellation agent treats each column, with the reason for every column it does not analyse (see [docs/data-contract.md](../docs/data-contract.md) and `plan.md`, method items 1 and 8).

| # | Column | Meaning (Table 1) | Unit / coding | Known at booking? | Observed in this file | Agent use |
|---|---|---|---|---|---|---|
| 1 | `hotel` | Which hotel | City Hotel / Resort Hotel (added when the two datasets were combined; not in Table 1) | yes | 2 levels | characteristic `hotel` |
| 2 | `is_canceled` | Whether the booking was cancelled | 1 = cancelled, 0 = not | no: the outcome | 0/1. 1 for every `reservation_status` Canceled (43,017) **and** No-Show (1,207); 0 for every Check-Out (75,166) | **outcome** |
| 3 | `lead_time` | Days between the booking entering the system and the arrival date | days | yes* | 0 to 737, median 69 | characteristic, binned 0–7 / 8–30 / 31–90 / 91–180 / 181–365 / >365 |
| 4 | `arrival_date_year` | Year of arrival | year | yes* | 2015 to 2017 | not analysed: a time trend, not a booking characteristic |
| 5 | `arrival_date_month` | Month of arrival | "January" … "December" | yes* | 12 levels | characteristic `arrival_month` |
| 6 | `arrival_date_week_number` | Week number of the arrival date | week of year | yes* | 1 to 53 | not analysed: arrival month covers seasonality |
| 7 | `arrival_date_day_of_month` | Day of the month of arrival | day | yes* | 1 to 31 | not analysed: arrival month covers seasonality |
| 8 | `stays_in_weekend_nights` | Saturday or Sunday nights stayed or booked | nights | yes*; "stayed or booked", so for a completed stay it may be the nights actually stayed: I am not sure | 0 to 19 | stay: `nights` = weekend + week nights |
| 9 | `stays_in_week_nights` | Monday to Friday nights stayed or booked | nights | yes*; same caveat as weekend nights | 0 to 50 | stay: `nights` = weekend + week nights |
| 10 | `adults` | Number of adults | persons | yes* | 0 to 55 | party size |
| 11 | `children` | Number of children (payable and non-payable) | persons | yes* | 0 to 10; `NA` in 4 rows | party size; `NA` rows dropped |
| 12 | `babies` | Number of babies | persons | yes* | 0 to 10 | party size |
| 13 | `meal` | Meal package booked | BB = bed & breakfast; HB = half board; FB = full board; "Undefined/SC – no meal package" (quote) | yes* | BB, HB, SC, Undefined (1,169), FB | characteristic (exploratory); Undefined and SC kept as separate levels |
| 14 | `country` | Country of origin | ISO 3-letter code ("ISO 3155–3:2013" as printed in the article) | I am not sure: the article does not say when it is recorded; excluded as a precaution because of the PRT pattern in this file (`plan.md` method item 8, M4) | 178 levels; PRT 48,590; `NULL` 488 | **excluded as possible leakage** (precaution; `plan.md` method item 8) |
| 15 | `market_segment` | Market segment ("TA" = travel agents, "TO" = tour operators) | category | yes | 8 levels, incl. Undefined (2) | characteristic |
| 16 | `distribution_channel` | Booking distribution channel ("TA" / "TO" as above) | category | yes | 5 levels, incl. Undefined (5) | characteristic |
| 17 | `is_repeated_guest` | Whether the booking name had stayed before (a prior customer profile exists) | 1 = yes, 0 = no | yes (the customer's history when the booking is made) | 0/1 | characteristic (Yes / No) |
| 18 | `previous_cancellations` | The customer's bookings cancelled before this one (0 if no profile) | count | yes (history before this booking) | 0 to 26 | characteristic, binned 0 / 1 / 2+ (hypothesis H3a) |
| 19 | `previous_bookings_not_canceled` | The customer's earlier bookings not cancelled (0 if no profile) | count | yes (history before this booking) | 0 to 72 | characteristic, binned 0 / 1 / 2+ (hypothesis H3b) |
| 20 | `reserved_room_type` | Room type reserved | anonymised code | yes* | 10 levels | not analysed: anonymised codes, not actionable |
| 21 | `assigned_room_type` | Room type assigned; can differ from the reserved type | anonymised code | no: set at check-in | 12 levels | **excluded as leakage** (set at check-in) |
| 22 | `booking_changes` | Changes made to the booking from entry until check-in or cancellation | count | no: counts changes made after booking | 0 to 21 | **excluded: post-booking** |
| 23 | `deposit_type` | Deposit made: No Deposit / Non Refund / Refundable, based on payments before arrival or cancellation | category | I am not sure: Table 1 says it is based on payments made before arrival or cancellation, so it may be set or changed after the booking | No Deposit 104,641; Non Refund 14,587; Refundable 162 | characteristic (also the "deposit trap", `plan.md` item 6) |
| 24 | `agent` | ID of the travel agency that made the booking | anonymised ID; `NULL` = not applicable | yes | 334 levels; `NULL` 16,340 | not analysed: anonymised IDs, hundreds of levels |
| 25 | `company` | ID of the company that made or paid for the booking | anonymised ID; `NULL` = not applicable | yes | 353 levels; `NULL` 112,593 | not analysed: anonymised IDs, hundreds of levels |
| 26 | `days_in_waiting_list` | Days on the waiting list before the booking was confirmed | days | no: counted until the booking is confirmed | 0 to 391 | **excluded: post-booking** |
| 27 | `customer_type` | Contract / Group / Transient / Transient-Party | category | yes* | 4 levels | characteristic |
| 28 | `adr` | Average daily rate: lodging transactions ÷ staying nights | money per night; currency not stated (`currency` left empty, so reports say "in the file's currency (assumed EUR)") | I am not sure: Table 1 defines it from lodging transactions, which may be recorded after booking | −6.38 to 5,400, median 94.575 | money: revenue at risk = adr × nights; rows with adr < 0 or > 5,000 dropped |
| 29 | `required_car_parking_spaces` | Car parking spaces required (spelled "RequiredCardParkingSpaces" in Table 1) | count | I am not sure: 0 of 7,409 bookings with a space were cancelled, so it may be recorded at arrival (`plan.md` method item 8, M8) | 0 to 8 | **excluded as possible leakage** (post-hoc; `plan.md` item 8, `mistakes.md` M8) |
| 30 | `total_of_special_requests` | Special requests made, e.g. twin bed, high floor | count | yes* (requests can be added later) | 0 to 5 | characteristic, binned 0 / 1 / 2+ |
| 31 | `reservation_status` | Last status: Canceled / Check-Out / No-Show | category | no: the outcome | Check-Out 75,166; Canceled 43,017; No-Show 1,207 | **excluded as leakage** (it is the outcome) |
| 32 | `reservation_status_date` | Date the last status was set | date (YYYY-MM-DD) | no: set with the outcome | 926 dates | **excluded as leakage** (known only after the outcome) |

## Derived data
`data/derived/` is not in git: everything in it can be rebuilt from scripts with fixed seeds.
- `data/derived/<run>/clean[_dedup].csv`: written by `src/cancel_agent/clean.py`.
- `data/derived/variants/`: the reuse-test files, written by `tests/make_variants.py` (seed 20595).
