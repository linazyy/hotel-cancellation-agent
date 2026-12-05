# Assumptions: run smoke-20261205-2221

Source file: `data/derived/variants/smoke.csv` (read only by the Python tools; never opened directly).

1. **Mode:** auto. No questions were asked; every choice below was made by the analyst from the column names, types and `distinct_values` in `mapping_suggested.json`, and from `docs/data-contract.md`.
2. **Outcome:** column `is_canceled`, values `0` and `1`. `positive_values = [1]` ("cancelled", which per the contract includes no-shows). The file also has `reservation_status` with values Canceled / Check-Out / No-Show, consistent with 1 = cancelled or no-show; that column is not used (see 6).
3. **Field mappings that are not exact name matches:**
   - `special_requests` ← `total_of_special_requests` (count of special requests; listed as a common name in the contract).
   - `arrival_month` ← `arrival_date_month` (month names January–December).
   - `weekend_nights` ← `stays_in_weekend_nights`, `week_nights` ← `stays_in_week_nights` (nights booked, split by weekend / week).
   All other mapped fields (hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, adr, adults, children, babies) match a standard field name exactly.
4. **Nights:** the file gives weekend and week nights separately, so total nights are derived by the tools as weekend + week nights. There is no single total-stay column, so no column is mapped to `nights`. The suggester listed `nights` as a missing field; I removed it from `missing_fields` because it is not missing in effect (it is derived), and listing it would wrongly tell the manager it is absent.
5. **Personal data:** no column name looks like personal data (no names, emails, phones, card numbers, guest IDs or free text). `dropped_pii` is empty. `agent` and `company` are numeric IDs of booking agents and companies, not of individual people; they are not analysed anyway (see 9).
6. **Leakage exclusions** (all kept from the suggestion; none added):
   - `reservation_status`: records the outcome itself (Canceled / Check-Out / No-Show).
   - `reservation_status_date`: date of the final status, known only after the outcome.
   - `assigned_room_type`: assigned at check-in, so only complete for guests who arrived.
   - `country`: precaution; nationality is often only confirmed at check-in.
   - `required_car_parking_spaces`: precaution; parking is often recorded or confirmed at arrival.
   I checked the remaining columns for names suggesting a value recorded at or after arrival or cancellation (status, check-in/out, assigned, actual, no-show, cancellation date, parking) and found none. The `arrival_date_*` columns are the booked arrival date, known at booking.
7. **Post-booking exclusions:** `booking_changes` (can be updated after booking, up to cancellation or arrival) and `days_in_waiting_list` (may be updated after booking).
8. **Currency:** not stated in the file name, any column or by the manager. `currency = null`; money is labelled "in the file's currency (assumed EUR)".
9. **Columns left unmapped (not analysed):**
   - `arrival_date_year`: a time trend, not a characteristic of the booking or customer.
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality.
   - `reserved_room_type`: single-letter codes (A–H) with no key, so a manager could not act on a flag.
   - `agent`, `company`: numeric IDs; without a key they are not actionable, and many levels would mean many small segments.
10. **Outcome-coding check:** `is_canceled` has exactly two values, so no other value is folded into "not cancelled".
