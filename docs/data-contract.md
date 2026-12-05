# Data contract: booking-cancellation analysis

This is the agent's map of what a bookings export means. Every run maps the manager's columns onto the **standard fields** below and keeps to the **rules** and **never-use lists**. Its code twin is [src/cancel_agent/contract.py](../src/cancel_agent/contract.py); the two must stay in step.

## 1. Things and relations
- A **Booking** is one row: one reservation of one room. There is no booking ID, so exact duplicate rows can be real separate rooms in a group booking.
- A Booking **belongs to** a Hotel, **comes through** a channel and market segment, is **made** some days before arrival (lead time), **is for** a party of guests, **for** a number of nights, **at** an average daily rate (adr).
- A Booking **ends as** either cancelled (`is_canceled = 1`) or not cancelled (`is_canceled = 0`).

## 2. Standard fields
Only `is_canceled` is required. Any other field the data lacks is listed as missing, and the analyses that need it are skipped and named in the report.

| Field | Role | Meaning and unit | Common column names |
|---|---|---|---|
| `is_canceled` | outcome | 1 = cancelled (incl. no-show), 0 = not cancelled. The mapping must state which raw value(s) mean "cancelled" (`positive_values`). | is_canceled, is_cancelled, canceled, cancelled, booking_status, cancellation, cancel_flag, status |
| `hotel` | characteristic | property or property type | hotel, hotel_type, property, property_type |
| `lead_time` | characteristic | days between booking and arrival (≥ 0) | lead_time, leadtime, days_in_advance, booking_window, lead_days |
| `deposit_type` | characteristic | deposit / prepayment condition | deposit_type, deposit, payment_type, prepayment, rate_condition |
| `market_segment` | characteristic | market segment | market_segment, market_segment_type, segment |
| `distribution_channel` | characteristic | booking channel | distribution_channel, channel, booking_channel, source |
| `customer_type` | characteristic | contract / customer type | customer_type, guest_type |
| `is_repeated_guest` | characteristic | guest has stayed before (yes / no) | is_repeated_guest, repeated_guest, repeat_guest, returning_guest |
| `previous_cancellations` | characteristic | count of the guest's earlier cancelled bookings | previous_cancellations, no_of_previous_cancellations, prev_cancellations |
| `special_requests` | characteristic | count of special requests | total_of_special_requests, no_of_special_requests, special_requests, requests |
| `parking` | characteristic | car parking spaces requested | required_car_parking_spaces, required_car_parking_space, parking, car_parking |
| `arrival_month` | characteristic | month of arrival (name or 1–12) | arrival_date_month, arrival_month, month |
| `adr` | money | average daily rate, EUR per night (≥ 0) | adr, avg_price_per_room, average_daily_rate, price_per_night, rate |
| `weekend_nights`, `week_nights` | stay | nights booked (≥ 0) | stays_in_weekend_nights / stays_in_week_nights, no_of_weekend_nights / no_of_week_nights |
| `nights` | stay | total nights, used if weekend and week nights are not given separately | nights, length_of_stay, los, total_nights |
| `adults`, `children`, `babies` | party | guests in the booking (≥ 0) | adults / no_of_adults, children / no_of_children, babies / no_of_babies, infants |

## 3. Derived fields and segment bins
- `nights` = `weekend_nights` + `week_nights`; `party_size` = adults + children + babies.
- Lead time: 0–7, 8–30, 31–90, 91–180, 181–365, >365 days.
- adr: 0–50, 51–100, 101–150, 151–200, >200 EUR. Nights: 0–2, 3–4, 5–7, >7. Party size: 1, 2, 3, 4+.
- Previous cancellations: 0, 1, 2+. Special requests: 0, 1, 2+. Parking: 0, 1+.
- Categorical levels with fewer than 100 bookings are pooled into "Other"; missing categories become "Unknown".

## 4. Rules that must hold (checked by `validate.py`, enforced by `clean.py`)
| Rule | If broken |
|---|---|
| The outcome exists and `positive_values` matches at least one row | **stop** |
| Every mapped column exists in the file | **stop** |
| No mapped column is personal data, leakage or post-booking | **stop** |
| Every personal-data column in the file is listed in `dropped_pii` | **stop** |
| The outcome has exactly two values | warning: every value not in `positive_values` counts as "not cancelled" |
| Party size ≥ 1, with no missing adults / children / babies | row dropped (count and reason printed) |
| adr is present and 0 ≤ adr ≤ 5000 EUR | row dropped (count and reason printed) |
| lead time is present and ≥ 0 | row dropped (count and reason printed) |
| The source file has the same SHA-256 at the start and end of a run | **stop**: the raw data was changed |

## 5. Never use
**Leakage.** These are known only after, or because of, the outcome. They are never used as characteristics:
- `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show).
- `reservation_status_date`: the date of the final status, known only after the outcome.
- `assigned_room_type`: assigned at check-in, so only complete for guests who arrived.
- `country`: excluded as a precaution. In `hotels.csv`, PRT makes up 62% of cancelled bookings but only 28% of kept ones (PRT cancel rate 56.6% vs 23.6% for the rest). That is consistent with country being recorded differently for guests who never arrived, but the file cannot prove it.
- Any other column whose name suggests it was recorded at or after arrival or cancellation, for example names containing *status*, *check-in*, *check-out*, *assigned*, *actual*, *no-show*, *cancellation date*. These are excluded unless the manager confirms otherwise.

**Post-booking.** These can change after the booking is made, so they are kept out of segments and the model:
- `booking_changes`;
- `days_in_waiting_list`.

**Personal data.** Dropped before any value is read:
- column names containing *email, mail, phone, mobile, telephone, card, credit, passport, iban, address, ssn, birth, dob, surname, firstname, lastname*;
- *name* (unless it is a hotel, room, agent or company name);
- guest / customer IDs.

## 6. Decision-rule defaults (in `CONFIG` in `contract.py`)
| Setting | Default |
|---|---|
| High-risk flag | rate ≥ overall + 10 pp **and** Wilson 95% CI lower bound > overall |
| Low-risk | rate ≤ overall − 10 pp **and** CI upper bound < overall |
| Too small to judge | n < 400 |
| Data-error cut-off for adr | > 5000 EUR |
| Pool rare categories | n < 100 → "Other" |

## 7. `mapping.json` (written by the analyst for each run, in `results/<run>/`)
```json
{
  "source_file": "data/raw/hotels.csv",
  "fields": {
    "is_canceled": {"column": "is_canceled", "positive_values": [1]},
    "lead_time":   {"column": "lead_time"}
  },
  "dropped_pii": [],
  "excluded_leakage": {"reservation_status": "records the outcome itself"},
  "excluded_post_booking": {"booking_changes": "can be updated after booking"},
  "unmapped": ["agent", "company"],
  "missing_fields": []
}
```
`contract.py suggest <csv> <run_dir>` writes a first guess (`mapping_suggested.json`) from the column names alone. The analyst checks it, sets `positive_values`, and saves it as `mapping.json`.

## 8. Example: `data/raw/hotels.csv`
Source: Antonio, Almeida & Nunes (2019), *Hotel booking demand datasets*, Data in Brief 22. The file has 119,390 bookings at a resort hotel and a city hotel in Portugal, with arrivals from July 2015 to August 2017.

| Columns | Treatment |
|---|---|
| hotel, is_canceled, lead_time, arrival_date_month, stays_in_weekend_nights, stays_in_week_nights, adults, children, babies, market_segment, distribution_channel, is_repeated_guest, previous_cancellations, deposit_type, customer_type, adr, required_car_parking_spaces, total_of_special_requests | standard fields |
| reservation_status, reservation_status_date, assigned_room_type, country | excluded as leakage |
| booking_changes, days_in_waiting_list | excluded as post-booking |
| arrival_date_year, arrival_date_week_number, arrival_date_day_of_month, meal, previous_bookings_not_canceled, reserved_room_type, agent, company | not used (not in the contract) |
