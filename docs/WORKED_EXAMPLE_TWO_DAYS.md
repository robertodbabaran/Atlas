# Worked example: two days through the export

All values are invented, dated in 2099, and come from running `scripts/export.py` on a three-food catalogue and a six-line ledger. The point is to show what the export does when inputs are complete and when they are not.

## The inputs

Catalogue, per basis: `sample-bean-stew` is 110 kcal and 6.0 g fibre per 100 g. `sample-fruit` is 80 kcal and 3.0 g fibre per 1 item. `sample-mystery` is 200 kcal per 100 g, with fibre left blank.

Ledger:

| id | date | slot | food | amount | label |
|---|---|---|---|---|---|
| e-000001 | 2099-02-01 | breakfast | bean stew | 200 g | weighed |
| e-000002 | 2099-02-01 | lunch | fruit | 1 item | label |
| e-000003 | 2099-02-01 | dinner | bean stew | 300 g, range 240 to 360 | estimate |
| e-000004 | 2099-02-03 | lunch | mystery | 150 g, range 100 to 200 | estimate |
| e-000005 | 2099-02-03 | dinner | bean stew | not recorded | unconfirmed |
| e-000006 | 2099-02-03 | snack | fruit | 100 g | weighed |

## 1 February: complete

Every amount is known and every catalogue value exists. Energy is 200 g x 110 / 100 + 1 x 80 + 300 g x 110 / 100 = 630 kcal. The estimate line widens the range: low 564, high 696. The day label is `estimate`, the weakest of its three entries.

## 3 February: incomplete

- The mystery food has no fibre value, so fibre is missing for that line.
- The bean stew line has no amount, so both nutrients are missing for that line.
- The fruit is logged in grams but the catalogue basis is per item, so the units do not match and both nutrients are missing for that line.

Energy `value` is `null`, `known_sum` is 300 (the mystery line, 150 g x 200 / 100) and `missing_inputs` is 2. Fibre `value` is `null`, `known_sum` is 0 and `missing_inputs` is 3. The day label is `unconfirmed`.

## 2 February: absent

No entry exists for that day. It is not written as zero. `freshness.json` lists it under `days_without_entries`.

## What to take from it

A total is either complete or `null`. `known_sum` is a floor, never a total. A missing day is a gap, not a fast. See `docs/MISSING_VALUES.md` and `docs/STALE_DATA_NOTE.md`.
