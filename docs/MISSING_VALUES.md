# Missing values

A value that is not known is written as `null`. It is never written as `0`, never guessed silently, and never dropped.

## Why

A zero says "none was eaten". A `null` says "nobody knows". Mixing them makes totals look complete when they are not.

## Examples (invented)

| Situation | Stored as |
|---|---|
| A meal was eaten, the amount was not noted | `"amount": null`, status `unconfirmed` |
| The amount was estimated at about 150 g, between 120 and 180 | `"amount": 150`, `"range": [120, 180]`, status `estimate` |
| Nothing was eaten at a slot | No entry at all |

## In totals

- A total with one or more `null` inputs is reported as `null`, with `known_sum` beside it.
- A day with a `null` total does not count as complete. See `docs/DAY_QUALITY_RULE.md`.
- A chart leaves a gap for a `null`. It does not draw a line to zero.

## Filling a gap later

Add a correction line that points at the original entry. Do not edit the old line. See `docs/CORRECTIONS.md`.
