# Reading a ledger line

A ledger is a JSON Lines file: one entry per line. This page walks through one line, field by field.

```
{"id": "e-000040", "date": "2099-03-05", "slot": "lunch", "food_id": "sample-rice", "amount": 250, "unit": "g", "status": "estimate", "range": [200, 300]}
```

| Field | Meaning |
|---|---|
| `id` | Unique, never reused. See `docs/LEDGER_ID_RULES.md`. |
| `date` | Local calendar date, `YYYY-MM-DD`. |
| `slot` | One of the ids in `config/meal_slots.json`. |
| `food_id` | A food in the catalogue. |
| `amount`, `unit` | How much. `amount` is `null` when it is unknown; it is never guessed. |
| `status` | One of `label`, `weighed`, `estimate`, `unconfirmed`. |
| `range` | Optional. Present on estimates; `amount` is its midpoint. |
| `corrects` | Optional. The id of the line this one replaces. |

## What to trust

Read `status` before `amount`. A `weighed` or `label` amount is a measurement. An `estimate` is a midpoint with a range beside it. An `unconfirmed` entry is a note that something was eaten, not a number to add up.

See `docs/CONFIDENCE_LABELS.md` and `docs/ESTIMATE_MIDPOINT_RULE.md`.
