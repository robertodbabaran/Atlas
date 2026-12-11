# Reading freshness.json

The export writes `freshness.json` next to `daily_totals.json`. It says how current the data is and which inputs produced it. Read it before reading any total.

```
{
  "as_of": "2099-02-07",
  "latest_entry_date": "2099-02-03",
  "days_since_latest_entry": 4,
  "stale_after_days": 3,
  "stale": true,
  "days_with_entries": 2,
  "days_without_entries": ["2099-02-02"],
  "inputs": {"ledger": "<sha256>", "catalogue": "<sha256>"}
}
```

| Field | Meaning |
|---|---|
| `as_of` | The date given with `--as-of`. Age is measured against it, not against the clock. |
| `latest_entry_date` | The newest date with an entry. `null` for an empty ledger. |
| `days_since_latest_entry` | `as_of` minus `latest_entry_date`. `null` for an empty ledger. |
| `stale_after_days` | The threshold, from `--stale-after` (default 3). |
| `stale` | `true` when the age is more than the threshold. Also `true` for an empty ledger. |
| `days_with_entries` | Count of days that have at least one entry. |
| `days_without_entries` | Dates between the first and last entry that have no entry. Not zeros. |
| `inputs` | SHA-256 of the ledger and catalogue files used. |

## Using the hashes

If the hash of your ledger no longer matches the one in a saved export, the export is out of date. Run it again. The hashes make a stale export detectable without comparing the files.

## Why `as_of` is an argument

An export of an old ledger should say it is old, whenever it is read. Using the run date would make the same data look fresh or stale depending on when you happened to run it. With `--as-of` the same inputs give the same output.

See `docs/STALE_DATA_NOTE.md` for what to do when `stale` is `true`, and `docs/FRESHNESS_BANNER.md` for the wording to show.
