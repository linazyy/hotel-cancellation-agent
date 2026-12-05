# Assumptions: run smoke-20261205-2304

Source file: `data/derived/variants/smoke.csv` (32 columns). Mode: **auto** (no questions asked; every choice is recorded here).

1. **Outcome.** `is_canceled` is the outcome. Its values are `0` and `1`; `1` means "cancelled" (`positive_values = [1]`). The file also has `reservation_status` with values Canceled / Check-Out / No-Show; I assume no-shows are already coded `is_canceled = 1`, as the contract requires, but I cannot check this without reading the leakage column, so I am not sure.
2. **Field mappings that are not exact name matches.**
   - `special_requests` ← `total_of_special_requests` (count of special requests).
   - `arrival_month` ← `arrival_date_month` (month names, January–December).
   - `weekend_nights` ← `stays_in_weekend_nights`; `week_nights` ← `stays_in_week_nights` (nights booked).
   All other mapped fields (hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, adr, adults, children, babies) are exact name matches.
3. **Nights.** The file gives weekend and week nights separately and has no single total-stay column, so `nights` is derived as weekend + week nights. I removed `nights` from `missing_fields` (the suggester listed it only because no column is called "nights").
4. **Personal data.** No column name looks like personal data (no names, emails, phones, guest IDs or free text). `dropped_pii` is empty. `agent` and `company` are numeric IDs of travel agents and companies, not of people; they are left unmapped (item 8), and no value of theirs is printed.
5. **Leakage exclusions** (kept from the suggester; none added):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show).
   - `reservation_status_date`: date of the final status, known only after the outcome.
   - `assigned_room_type`: assigned at check-in, so only complete for guests who arrived.
   - `country`: precaution; nationality is often confirmed only at check-in.
   - `required_car_parking_spaces`: precaution; parking is often recorded or confirmed at arrival.
   I checked the remaining columns for names suggesting arrival- or cancellation-time recording (status, check-in/out, assigned, actual, no-show, parking): none found.
6. **Post-booking exclusions** (kept from the suggester): `booking_changes` (can be updated up to cancellation or arrival) and `days_in_waiting_list` (measured until confirmation, may be updated after booking).
7. **Currency.** Not stated in the file name or any column, and no manager input in auto mode: `currency = null`, so money is labelled "in the file's currency (assumed EUR)". The adr bins and the 5000 data-error cut-off assume a EUR-like scale.
8. **Columns left unmapped** (listed in the report under "Other columns in your data"):
   - `arrival_date_year`: a time trend, not a characteristic of the booking or customer.
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality.
   - `reserved_room_type`: single-letter codes (A–H) with no key, so a manager could not act on a flag.
   - `agent`, `company`: anonymised numeric IDs, likely with many levels; not actionable without the key.
9. **Mode.** Auto run: the mapping was not confirmed by the manager.
