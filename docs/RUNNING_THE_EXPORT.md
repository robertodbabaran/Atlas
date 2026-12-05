# Running the export

`scripts/export.py` turns a ledger and a catalogue into daily totals. It reads two files and writes two files.

```
python scripts/export.py --ledger data/sample/ledger.synthetic.jsonl \
    --catalogue data/sample/catalogue.synthetic.json --out out/ --as-of 2099-01-31
```

| Option | Meaning |
|---|---|
| `--ledger` | The ledger, one JSON entry per line. |
| `--catalogue` | The food catalogue. |
| `--out` | Output folder. Created if it does not exist. |
| `--as-of` | The date the export is run for, `YYYY-MM-DD`. Staleness is measured against it. |
| `--stale-after` | Days without a new entry before the data counts as stale. Default 3. |

## Outputs

- `daily_totals.json`: one record per day that has entries, with the entry count, the weakest confidence label of the day, and each nutrient as `value`, `low` and `high`.
- `freshness.json`: the newest entry date, how many days old it is, whether it is stale, the days in the span with no entries, and a sha256 of each input file.

## What the export does not do

- It does not write a zero for a day with no entries. That day is absent from `daily_totals.json` and listed in `freshness.json`.
- It does not fill a missing input. A total with a missing input is `null`, and `known_sum` carries the part that is known.
- It counts only entries still in force: a corrected line is replaced by its correction. See `docs/CORRECTIONS.md`.

See `docs/TOTALS_ONLY_EXPORT.md` for what an export leaves out on purpose.
