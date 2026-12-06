# Stale data

A ledger that has not been updated is easy to mistake for a day of eating nothing. Atlas keeps the two apart.

## The rule

- `freshness.json` records the age of the newest entry in days, measured against the `--as-of` date.
- When that age is more than `--stale-after` days (default 3), `stale` is `true`.
- A missing day inside the span is listed under `days_without_entries`. It is not a zero.

## Reading it

| You see | It means |
|---|---|
| `stale: false` | The newest entry is recent. Recent totals are as complete as the log. |
| `stale: true` | Nobody has logged for a while. Totals for the last days are probably incomplete. |
| A date under `days_without_entries` | No entry that day. It might be a fast, a forgotten log or a day off. The export cannot tell which. |

## What to do

Show the staleness next to any view built on the export, using the wording in `docs/FRESHNESS_BANNER.md`. Do not average over missing days, and do not describe a stale period as low intake.

See `docs/MISSING_VALUES.md` and `docs/RUNNING_THE_EXPORT.md`.
