# Assumptions: run V2_no_deposit-20261206-1508

Source file: `data/derived/variants/V2_no_deposit.csv` (31 columns). Written before any analysis tool ran.

1. **Mode: auto.** No questions were asked; every choice below was made by the analyst from the column names, types and `distinct_values` in `mapping_suggested.json`.
2. **Outcome:** column `is_canceled`, which takes the values `0` and `1`. `positive_values = [1]` ("cancelled"). The file has no separate no-show flag in the outcome column; I assume no-shows are already coded as 1 (the excluded `reservation_status` column lists "No-Show" as a status, but it is not read row by row). I am not sure that every no-show is coded 1.
3. **Field mappings that are not exact name matches:**
   - `special_requests` ← `total_of_special_requests` (count of special requests);
   - `arrival_month` ← `arrival_date_month` (month names January–December);
   - `weekend_nights` ← `stays_in_weekend_nights`, `week_nights` ← `stays_in_week_nights`. Nights booked are given separately, so the total stay is derived as their sum; no single total-stay column is mapped.
   All other mapped fields (`hotel`, `lead_time`, `market_segment`, `distribution_channel`, `customer_type`, `is_repeated_guest`, `previous_cancellations`, `previous_bookings_not_canceled`, `meal`, `adr`, `adults`, `children`, `babies`) are exact name matches.
4. **Personal data:** no column name looks like personal data (no names, emails, phone numbers, card numbers, guest IDs or free text). `dropped_pii` is empty. `agent` and `company` are numeric IDs of travel agents / companies, not of people; they are left unmapped (item 7) and no value of theirs is printed.
5. **Excluded as leakage** (recorded at or after arrival or cancellation):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show);
   - `reservation_status_date`: date of the final status, known only after the outcome;
   - `assigned_room_type`: assigned at check-in, so only complete for guests who arrived;
   - `country`: precaution; nationality is often confirmed only at check-in;
   - `required_car_parking_spaces`: precaution; parking is often recorded at arrival.
   No other column name suggests it is recorded at or after arrival.
6. **Excluded as post-booking** (can change after booking):
   - `booking_changes`: can be updated up to cancellation or arrival;
   - `days_in_waiting_list`: measured until confirmation, may be updated after booking.
7. **Unmapped columns (not analysed):**
   - `arrival_date_year`: a time trend, not a characteristic of the booking or customer;
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality;
   - `reserved_room_type`: single-letter codes (A–P) with no key, so a flag could not be acted on;
   - `agent`, `company`: anonymised numeric IDs with many levels (many small segments, more multiple comparisons, not actionable without the key).
8. **Missing standard fields:** `deposit_type` (the file has no deposit / prepayment column), so the deposit analysis is skipped. `nights` is not missing in substance: it is derived from weekend + week nights.
9. **Currency:** not stated in the file name or any column. `currency = null`: money is labelled "in the file's currency (assumed EUR)". The adr bins and the 5000 data-error cut-off assume prices on roughly a EUR scale; I am not sure this holds.
10. **`children`** is stored as a decimal (0.0–3.0); it is read as a whole count of children.
