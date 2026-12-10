# Reading daily_totals.json

`scripts/export.py` writes `daily_totals.json` into the `--out` folder. It is a list with one object per day that has at least one entry.

## One day

```
{
  "date": "2099-02-03",
  "entries": 3,
  "label": "unconfirmed",
  "nutrients": {
    "energy_kcal": {"value": null, "low": null, "high": null, "known_sum": 300.0, "missing_inputs": 2}
  }
}
```

| Field | Meaning |
|---|---|
| `date` | The day, YYYY-MM-DD. |
| `entries` | How many entries are still in force that day. Lines replaced by a correction are not counted. |
| `label` | The weakest label among the day's entries (`docs/WEAKEST_LABEL_RULE.md`). |
| `nutrients` | One object per nutrient that appears anywhere in the catalogue. |

## One nutrient

| Field | Meaning |
|---|---|
| `value` | The total, or `null` when any input is missing. |
| `low`, `high` | The total if every estimate sat at the bottom or top of its range. They equal `value` when there are no estimates. `null` when `value` is `null`. |
| `known_sum` | Present only when `value` is `null`. The sum of the inputs that were known. |
| `missing_inputs` | How many entries could not contribute. Zero means `value` is complete. |

## Rules for readers

1. Test `missing_inputs` before using `value`. A `null` is not a zero.
2. Never present `known_sum` as the day's total. It is a floor.
3. A day that does not appear in the list has no entries. Check `freshness.json` before reading that as anything.
4. Keep the `label` with the figure when you display it.

See `docs/WORKED_EXAMPLE_TWO_DAYS.md` for a run with real output, and `docs/FILE_FORMATS.md` for the formats of every file.
