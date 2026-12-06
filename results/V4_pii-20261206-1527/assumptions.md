# Assumptions: run V4_pii-20261206-1527

Source file: `data/derived/variants/V4_pii.csv` (34 columns). Written before any analysis tool ran.

1. **Mode:** auto. No questions were asked; every choice below is the analyst's own.
2. **Outcome:** column `is_canceled`, which has exactly two values (`0`, `1`). `positive_values = [1]`
   (1 = cancelled). The file's `reservation_status` shows No-Show as a separate status; I assume
   no-shows are coded `is_canceled = 1`, as the contract requires, but I cannot check this without
   reading `reservation_status`, which is excluded as leakage. I am not sure no-shows are included.
3. **Field mappings that are not exact name matches:**
   - `special_requests` ← `total_of_special_requests` (count of special requests);
   - `arrival_month` ← `arrival_date_month` (month name);
   - `weekend_nights` ← `stays_in_weekend_nights`, `week_nights` ← `stays_in_week_nights`
     (nights booked, given separately, so `nights` is derived as their sum; there is no single
     total-stay column, so `nights` is listed as missing only in the sense that no column maps to it).
   All other mapped fields (hotel, lead_time, deposit_type, market_segment, distribution_channel,
   customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal,
   adr, adults, children, babies) are exact name matches.
4. **Personal data dropped:** `guest_name` (a person's name) and `guest_email` (an email address).
   No value of either column was read or printed. No other column name looks like personal data:
   `agent` and `company` are numeric IDs of travel agents and companies, not of people (left unmapped, see 8).
5. **Excluded as leakage** (may be recorded at or after arrival or cancellation):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show);
   - `reservation_status_date`: date of the final status, known only after the outcome;
   - `assigned_room_type`: assigned at check-in, so only complete for guests who arrived;
   - `country`: precaution; nationality is often confirmed only at check-in;
   - `required_car_parking_spaces`: precaution; parking is often recorded at arrival.
   No other column name suggests it was recorded at or after arrival.
6. **Excluded as post-booking** (can change after booking):
   - `booking_changes`: can be updated up to cancellation or arrival;
   - `days_in_waiting_list`: measured until confirmation, may be updated after booking.
7. **Currency:** not stated in the file name or any column, so `currency = null`; money is labelled
   "in the file's currency (assumed EUR)".
8. **Columns left unmapped (not analysed):**
   - `arrival_date_year`: a time trend, not a characteristic of the booking;
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality;
   - `reserved_room_type`: single-letter codes (A–P) with no key, so a flag would not be actionable;
   - `agent`, `company`: numeric IDs with no key, likely many levels.
9. **Coding:** `children` is stored as a decimal (0.0–3.0) and is used as a count. Values such as
   26 adults or 10 babies are kept unless the cleaning rules (section 4 of the contract) drop the row.
