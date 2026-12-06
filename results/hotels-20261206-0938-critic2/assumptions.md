# Assumptions: run hotels-20261206-0938

Mode: **auto** (no questions asked; every choice is recorded here). Source file: `data/raw/hotels.csv`, read only through the tools in `src/cancel_agent/`.

1. **Outcome.** `is_canceled` is the outcome column (exact name match). Its distinct values are `0` and `1`; `positive_values = [1]` ("cancelled"). The data contract says this field includes no-shows. I am not sure the file codes no-shows as 1: the column `reservation_status` has a `No-Show` level, but it is excluded as leakage, so I did not use it to check. The manager should confirm that no-shows are coded `is_canceled = 1`.
2. **Field mappings that are not exact name matches:**
   - `special_requests` ← `total_of_special_requests` (count of special requests);
   - `arrival_month` ← `arrival_date_month` (month name, January–December);
   - `weekend_nights` ← `stays_in_weekend_nights`, `week_nights` ← `stays_in_week_nights` (nights booked).
   All other mapped fields (`hotel`, `lead_time`, `deposit_type`, `market_segment`, `distribution_channel`, `customer_type`, `is_repeated_guest`, `previous_cancellations`, `previous_bookings_not_canceled`, `meal`, `adr`, `adults`, `children`, `babies`) are exact name matches.
3. **Nights.** The file gives weekend and week nights separately, so `nights` is derived as their sum (data contract section 3). No total-stay column is present. The suggester listed `nights` under `missing_fields`; I removed it, because the field is derived, not missing.
4. **Personal data.** No column name matches the contract's personal-data patterns; `dropped_pii` is empty. `agent` and `company` are anonymised numeric IDs of travel agents and companies, not of people; they are left unmapped (point 8), and no value from them is printed.
5. **Excluded as leakage** (all kept from the suggestion):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show);
   - `reservation_status_date`: date of the final status, known only after the outcome;
   - `assigned_room_type`: assigned at check-in, so only complete for guests who arrived;
   - `country`: precaution; nationality is often confirmed only at check-in;
   - `required_car_parking_spaces`: precaution; parking is often recorded or confirmed at arrival.
   I checked the remaining column names for anything recorded at or after arrival or cancellation and found none to add.
6. **Excluded as post-booking:** `booking_changes` (can be updated after booking, up to cancellation or arrival) and `days_in_waiting_list` (measured until confirmation, may be updated after booking).
7. **Currency.** Not stated in the file name, any column, or by the manager: `currency = null`. Money (adr, revenue at risk) is labelled "in the file's currency (assumed EUR)". The adr bins and the 5000 data-error cut-off assume prices on roughly a EUR scale.
8. **Columns left unmapped (not analysed):**
   - `reserved_room_type`: anonymised letter codes, so a manager could not act on a flag;
   - `agent`, `company`: anonymised IDs with many levels (many small segments, more multiple comparisons, not actionable without the key);
   - `arrival_date_year`: a time trend, not a characteristic of the booking or customer;
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality.
9. **Data values noted from `distinct_values`:** `children` contains `NA` values, and `adults` has values 0 and up to 55. Rows breaking the contract's rules (party size < 1 or missing party counts, adr missing / < 0 / > 5000, lead time missing or < 0) are dropped by `clean.py`, which prints the count and reason. `meal`, `market_segment` and `distribution_channel` contain an `Undefined` level; it is kept as the file's own level (pooled into "Other" by the tools if under 100 bookings), not recoded.
