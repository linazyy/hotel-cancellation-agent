# Assumptions: run smoke-20261206-1152

Source file: `data/derived/variants/smoke.csv` (32 columns). Written before any analysis tool ran.

1. **Mode:** auto. No questions were asked; every choice below is the analyst's.
2. **Outcome:** column `is_canceled`, values `0` and `1`. `positive_values = [1]` (1 = cancelled, following the data contract's coding; no-shows are assumed to be included in 1, as the contract states). I am not sure the file uses the same coding: the only evidence is the column name and its two values.
3. **Field mappings that are not exact name matches:**
   - `special_requests` ← `total_of_special_requests` (count of special requests);
   - `arrival_month` ← `arrival_date_month` (month name);
   - `weekend_nights` ← `stays_in_weekend_nights`, `week_nights` ← `stays_in_week_nights` (nights booked).
   All other mapped fields (hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, adr, adults, children, babies, is_canceled) match a standard field name exactly.
4. **Nights:** the file gives weekend and week nights separately, so these are mapped and `nights` is derived as their sum. No single total-stay column exists; `nights` is listed under `missing_fields` only because it is not a raw column.
5. **Personal data:** none of the 32 column names suggests personal data (no names, emails, phones, card numbers, guest IDs). `dropped_pii` is empty. `agent` and `company` are IDs of booking agents and companies, not of people; they stay unmapped (see 9).
6. **Excluded as leakage** (recorded at or after arrival or cancellation):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show);
   - `reservation_status_date`: date of the final status, known only after the outcome;
   - `assigned_room_type`: assigned at check-in, so only complete for guests who arrived;
   - `country`: precaution; nationality is often confirmed only at check-in;
   - `required_car_parking_spaces`: precaution; parking is often recorded at arrival.
7. **Excluded as post-booking** (can change after the booking is made):
   - `booking_changes`: can be updated up to cancellation or arrival;
   - `days_in_waiting_list`: measured until confirmation, may be updated after booking.
8. **Currency:** not stated in the file name, any column, or by a manager: `currency = null`, so money is labelled "in the file's currency (assumed EUR)".
9. **Columns left unmapped** (not analysed; listed in the report under "Other columns in your data"):
   - `arrival_date_year`: a time trend, not a characteristic of the booking or customer;
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality;
   - `reserved_room_type`: anonymised codes (A–H), so a manager could not act on a flag;
   - `agent`, `company`: anonymised IDs with many levels, not actionable without the key.
