# Ledger id rules

Every ledger entry has an `id`. The id is how a correction points at the line it replaces, so it must stay stable.

## Rules

- An id is a non-empty string, for example `e-000031`.
- Ids are unique in a ledger. `scripts/ledger.py` refuses a new line whose id is already used.
- Ids are never reused, even after a correction replaces the original line.
- An id carries no meaning. Do not encode a date, a food or an amount in it.
- Use a counter with a fixed prefix so ids sort in the order they were added.

## Corrections

A correction is a new line with a new id and a `corrects` field holding the id of the line it replaces. The original line stays in the file. `corrects` must name an id that exists, and cannot name the entry's own id.

## Example (invented)

```
{"id": "e-000031", "date": "2099-03-04", "slot": "snack", "food_id": "sample-apple", "amount": 150, "unit": "g", "status": "estimate", "range": [120, 180]}
{"id": "e-000032", "date": "2099-03-04", "slot": "snack", "food_id": "sample-apple", "amount": 142, "unit": "g", "status": "weighed", "corrects": "e-000031"}
```

See `docs/CORRECTIONS.md` for why lines are never edited in place.
