# Troubleshooting

Problems met when running the scripts on a ledger. Every command is run from the repository root.

## The export says a line is not valid JSON

`ledger.py` reports the line number. Open that line. Common causes: a trailing comma, single quotes, or two entries on one line. Each entry is one JSON object on its own line.

## The ledger reports a missing field

An entry needs `id`, `date`, `slot`, `food_id`, `amount`, `unit` and `status`. `amount` may be `null`, but the key must be there.

## The ledger rejects an estimate

An estimate with an amount needs `range` as `[low, high]`, and the amount must sit inside it. An estimate with `amount: null` needs no range.

## A correction is rejected

`corrects` must name an id that exists in the file, and it cannot name the entry itself. Check for a typo in the id.

## Totals are `null` for a nutrient

Look at `missing_inputs`. Each missing input is one of: no amount, a food not in the catalogue, a blank nutrient value, or a unit that does not match the catalogue basis. See `docs/UNIT_MISMATCH_NOTE.md` and `docs/MISSING_VALUES.md`.

## A day is missing from daily_totals.json

No entry exists for that day. Check `days_without_entries` in `freshness.json`.

## `stale` is true and the ledger is current

`stale` is measured against `--as-of`. If you left it at an old date, or gave a date far from the newest entry, the age will be large. Rerun with the date you mean.

## The tests fail after an edit

Run the tests before and after every change to a script. If a test that passed before now fails, the change is the cause. See `docs/TESTING.md`.

## Still stuck

Open an issue with the bug report template. Include the command, the error text and a few invented lines that reproduce it. Do not paste real logs.
