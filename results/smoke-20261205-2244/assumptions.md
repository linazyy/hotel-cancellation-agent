# Assumptions: run smoke-20261205-2244

Source file: `data/derived/variants/smoke.csv` (32 columns). Mapping written to `mapping.json` before any analysis tool ran.

1. **Mode: auto.** No questions were asked; every choice below was made by the analyst from the column names, types and `distinct_values` in `mapping_suggested.json`.
2. **Outcome:** column `is_canceled`, which has exactly two values, `0` and `1`. `positive_values = [1]` ("cancelled"). The outcome column is not listed as leakage. No-shows: the file also has a `reservation_status` column with the value `No-Show`; I assume, without being able to check it, that `is_canceled = 1` already includes no-shows (as the contract defines the outcome). `reservation_status` itself is not used (see 6). I am not sure whether no-shows are coded 1 in this file.
3. **Field mappings that are not exact name matches:**
   - `special_requests` ← `total_of_special_requests` (count of special requests);
   - `arrival_month` ← `arrival_date_month` (month name);
   - `weekend_nights` ← `stays_in_weekend_nights`, `week_nights` ← `stays_in_week_nights` (nights booked).
   All other mapped fields (`hotel`, `lead_time`, `deposit_type`, `market_segment`, `distribution_channel`, `customer_type`, `is_repeated_guest`, `previous_cancellations`, `previous_bookings_not_canceled`, `meal`, `adr`, `adults`, `children`, `babies`) are exact name matches.
4. **Nights:** the file gives weekend and week nights separately, so those are mapped and `nights` is derived from them (`missing_fields: ["nights"]` only means there is no separate total column). No single total-stay column exists in the file.
5. **Personal data:** no column name looks like personal data (no names, emails, phones, card, passport or guest IDs). `agent` and `company` are numeric IDs of travel agents and companies, not of people; they are not mapped (see 8) and no value from them is read. `dropped_pii` is empty.
6. **Excluded as leakage** (kept from the suggestion; none added):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show);
   - `reservation_status_date`: date of the final status, known only after the outcome;
   - `assigned_room_type`: assigned at check-in, so only complete for guests who arrived;
   - `country`: precaution, nationality is often confirmed only at check-in;
   - `required_car_parking_spaces`: precaution, parking is often recorded or confirmed at arrival.
   I checked the remaining columns for names suggesting arrival or cancellation timing (status, check-in/out, assigned, actual, no-show, parking): none besides the above.
7. **Excluded as post-booking:** `booking_changes` (can be updated up to cancellation or arrival) and `days_in_waiting_list` (measured until confirmation, may be updated after booking).
8. **Columns left unmapped (not analysed):**
   - `arrival_date_year`: a time trend, not a characteristic of the booking or customer;
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality;
   - `reserved_room_type`: single-letter codes with no key, so a flag could not be acted on;
   - `agent`, `company`: numeric IDs with no key (not actionable without it).
9. **Currency:** not stated in the file name, any column or by the manager: `currency = null`, so money is labelled "in the file's currency (assumed EUR)". The adr bins and the 5000 cut-off assume a EUR-like scale.
10. **Coding of other fields:** `is_repeated_guest` is 0/1 (1 = repeat guest, assumed from the name); `children` is stored as decimals (0.0–3.0) and read as counts; `meal` value `Undefined` is kept as the file's own level (not recoded).
