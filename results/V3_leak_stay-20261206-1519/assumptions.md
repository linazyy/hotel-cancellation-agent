# Assumptions: run V3_leak_stay-20261206-1519

Source file: `data/derived/variants/V3_leak_stay.csv` (33 columns). Mode: **auto** (no questions asked; every choice is recorded here).

1. **Outcome.** `is_canceled` is the outcome. Its distinct values are `0` and `1`; `1` is taken to mean "cancelled" (including no-shows), so `positive_values = [1]`. Reason: the column name says "is canceled", and 1/0 is the usual yes/no coding. The file gives no codebook, so this is an assumption.
2. **Field mappings that are not exact name matches** (matched by the contract's common column names, section 2):
   - `special_requests` ← `total_of_special_requests` (count of special requests);
   - `arrival_month` ← `arrival_date_month` (month names January–December);
   - `weekend_nights` ← `stays_in_weekend_nights`; `week_nights` ← `stays_in_week_nights` (nights booked).
   All other mapped fields (hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, adr, adults, children, babies) are exact name matches.
3. **Total stay column `length_of_stay` NOT mapped to `nights`; excluded as possible leakage.** The suggester proposed `nights` ← `length_of_stay`. I rejected that: the file gives booked weekend and week nights separately, so `nights` is derived from them (contract section 3). A separate single total-stay column may be the *actual* stay recorded at check-out (zero or shorter for guests who cancel), so it may be known only after the outcome. I put it in `excluded_leakage` rather than "unmapped" so it is never suggested for later use without the manager confirming when it is recorded. I am not sure whether it is the booked or the actual stay.
4. **Personal data.** The suggester found no personal-data columns, and none of the 33 column names looks like a name, email, phone, card, address or guest ID. `agent` and `company` are numeric IDs of travel agents and companies, not of people; they are left unmapped (item 7), and no value of them is printed. `dropped_pii = []`.
5. **Leakage exclusions** (kept from the suggester, per contract section 5):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show);
   - `reservation_status_date`: date of the final status, known only after the outcome;
   - `assigned_room_type`: assigned at check-in;
   - `country`: precaution, nationality is often confirmed at check-in;
   - `required_car_parking_spaces`: precaution, parking is often recorded at arrival;
   - `length_of_stay`: added by me, see item 3.
6. **Post-booking exclusions** (kept from the suggester): `booking_changes` (can be updated after booking) and `days_in_waiting_list` (measured until confirmation, may be updated after booking).
7. **Columns left unmapped** (listed in the report under "Other columns in your data"):
   - `arrival_date_year`: a time trend, not a characteristic of the booking;
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality;
   - `reserved_room_type`: single-letter codes (A–P) with no key, so a manager could not act on a flag without knowing what they mean;
   - `agent`, `company`: numeric IDs with no key and (probably) many levels.
8. **Currency.** Not stated in the file name or any column, and there is no manager input: `currency = null`, so money is labelled "in the file's currency (assumed EUR)". The adr bins and the 5000 data-error cut-off assume prices on roughly a EUR scale.
9. **Outcome coding check.** `distinct_values` shows exactly two outcome values (0, 1), so no other value is silently counted as "not cancelled".
10. **Unusual values seen in `distinct_values`** (handled by the cleaning rules in contract section 4, not by me): `adults` includes 0 and 26, `babies` includes 10; rows with party size 0 are dropped by `clean.py`; I did not recode any value.
