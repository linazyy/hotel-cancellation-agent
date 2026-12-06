# Assumptions: run hotels-20261206-1201

Written before any analysis tool ran. Source: `mapping_suggested.json` (column names, types and distinct values only; the CSV itself was not opened).

1. **Mode:** auto. No questions were asked; every choice is recorded here.
2. **Outcome:** column `is_canceled` (int, values 0 and 1). Cancelled = `1` (`positive_values: [1]`). The column has exactly two values; the contract treats no-shows as cancelled, and I assume they are already coded 1 here, since the file has no separate no-show value in this column. I am not sure of that coding beyond the column name; `reservation_status` (which has a No-Show level) is leakage and was not used to check it.
3. **Field mappings that are not exact name matches:**
   - `special_requests` ← `total_of_special_requests` (count of special requests).
   - `arrival_month` ← `arrival_date_month` (month name, 12 levels).
   - `weekend_nights` ← `stays_in_weekend_nights`; `week_nights` ← `stays_in_week_nights`.
   All other mapped fields (hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, adr, adults, children, babies) are exact name matches.
4. **Nights:** the file gives weekend and week nights separately, so those are mapped and `nights` is derived from them (contract section 3). No single total-stay column exists. I removed `nights` from `missing_fields` (the suggester listed it) because it is derived, not missing; leaving it would tell the reader a field is missing when it is not.
5. **Personal data:** none found. No column name suggests names, emails, phones, documents or guest IDs. `agent` and `company` are numeric IDs of travel agents and companies, not of people; they are left unmapped (item 8), and no value of theirs is printed.
6. **Excluded as leakage** (kept from the suggestion, none added):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show).
   - `reservation_status_date`: date of the final status, known only after the outcome.
   - `assigned_room_type`: assigned at check-in, so only complete for guests who arrived.
   - `country`: precaution; nationality is often confirmed only at check-in.
   - `required_car_parking_spaces`: precaution; parking is often recorded at arrival.
   I checked the remaining column names for anything recorded at or after arrival or cancellation (status, check-in/out, assigned, actual, no-show, parking): none other.
7. **Excluded as post-booking:** `booking_changes` (can be updated after booking up to cancellation or arrival); `days_in_waiting_list` (may be updated after booking).
8. **Left unmapped** (listed in the report under "Other columns in your data"):
   - `reserved_room_type`: anonymised letter codes; a manager could not act on a flag without the key.
   - `agent`, `company`: anonymised IDs with many levels; not actionable without the key and would add many small segments.
   - `arrival_date_year`: a time trend, not a characteristic of the booking or customer.
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality.
9. **Currency:** not stated in the file name, any column, or by the manager → `null`. Money is labelled "in the file's currency (assumed EUR)". The adr bins and the 5000 data-error cut-off assume a roughly EUR scale.
10. **Source file:** `data/raw/hotels.csv`, kept as given; not modified.
11. **Data-quality note from distinct values:** `children` has an `NA` value; `adults` includes 0 and very large values (up to 55); `babies` includes 9 and 10. The cleaning rules (party size ≥ 1, no missing party counts) handle rows with missing or zero party size; I did not add extra rules for large parties, which stay in the "4+" party-size bin.
12. **Levels named "Undefined"** in `meal`, `market_segment` and `distribution_channel` are kept as the file's own levels (the tools do not recode them); rare levels (< 100 bookings) are pooled into "Other" by the tools.
