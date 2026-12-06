# Assumptions: run V1_renamed-20261206-1457

Source file: `data/derived/variants/V1_renamed.csv` (32 columns). Mode: **auto** (no questions asked; every choice is recorded here).

1. **Outcome.** `booking_status` is the outcome (`is_canceled`). Its two values are `Canceled` and `Not_Canceled`; `positive_values` = `["Canceled"]`. The file has no separate no-show value in this column. Whether no-shows are coded as `Canceled` here is **not stated in the file: I am not sure**. I did not cross-check against `reservation_status` (which has a `No-Show` value), because that column records the outcome and is excluded as leakage. If no-shows are coded as `Not_Canceled`, the cancellation rate is understated.
2. **Field mappings that are not exact name matches** (mapped from the name and type in `mapping_suggested.json`):
   - `market_segment` ← `market_segment_type` (text, 7 levels)
   - `is_repeated_guest` ← `repeated_guest` (0/1)
   - `previous_cancellations` ← `no_of_previous_cancellations` (integer count)
   - `previous_bookings_not_canceled` ← `no_of_previous_bookings_not_canceled` (integer count)
   - `meal` ← `type_of_meal_plan` (BB, FB, HB, SC, Undefined; kept as the file's own levels)
   - `special_requests` ← `no_of_special_requests` (integer count)
   - `arrival_month` ← `arrival_month` (exact name; coded 1–12)
   - `adr` ← `avg_price_per_room` (float; read as average daily rate per night)
   - `weekend_nights` ← `no_of_weekend_nights`, `week_nights` ← `no_of_week_nights`
   - `adults` ← `no_of_adults`, `children` ← `no_of_children` (float, values 0–3), `babies` ← `no_of_babies`
   Exact matches: `hotel`, `lead_time`, `deposit_type`, `distribution_channel`, `customer_type`.
3. **Nights.** The file gives weekend and week nights separately, so those are mapped and total nights are derived as their sum. There is no single total-stay column; `nights` is therefore not listed as missing.
4. **Personal data.** The suggester dropped no column, and no column name looks like personal data (no names, emails, phones, guest IDs or free text). `agent` and `company` are numeric IDs of travel agents and companies, not of people; they are left unmapped (item 7), not dropped.
5. **Leakage exclusions** (all kept from the suggestion):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show).
   - `reservation_status_date`: date of the final status, known only after the outcome.
   - `assigned_room_type`: assigned at check-in, so only complete for guests who arrived.
   - `country`: precaution; nationality is often confirmed only at check-in.
   - `required_car_parking_space`: precaution; parking is often recorded or confirmed at arrival.
   No other column name suggests it was recorded at or after arrival or cancellation.
6. **Post-booking exclusions:** `booking_changes` (can be updated up to cancellation or arrival) and `days_in_waiting_list` (may be updated after booking).
7. **Columns left unmapped** (not analysed; listed in the report under "Other columns in your data"):
   - `arrival_date_year`: a time trend, not a characteristic of the booking or customer.
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality.
   - `reserved_room_type`: letter codes whose meaning the file does not state, so a manager could not act on a flag without the key.
   - `agent`, `company`: numeric IDs with many levels; not actionable without the key.
8. **Currency.** Not stated in the file name or any column: `currency` = `null`, so money is labelled "in the file's currency (assumed EUR)". The adr bins and the 5000 data-error cut-off assume prices on roughly a EUR scale.
9. **Decision rules:** the contract defaults (section 6 of `docs/data-contract.md`) are used unchanged.
