# Meal slots

A slot says when in the day an entry happened. Slots are labels only: they group entries for a view and carry no targets.

## Default slots

`config/meal_slots.json` lists six slots: `breakfast`, `lunch`, `dinner`, `snack`, `pre_activity` and `post_activity`. Each has an `id` (used in the ledger) and a `label` (shown to a reader).

## Rules

- Every ledger entry names exactly one slot `id`.
- Edit the file freely to match your day. Add a slot by adding one object with a new `id`.
- Never reuse an `id` for a different meaning. Old entries keep the meaning they were written with.
- To retire a slot, leave it in the file. Old entries still refer to it.

## Example (invented)

```
{"id": "e-000031", "date": "2099-03-04", "slot": "snack", "food_id": "sample-apple", "amount": 150, "unit": "g", "status": "weighed"}
```

See `docs/DATA_MODEL.md` for the full entry fields and `docs/FILE_FORMATS.md` for the file layout.
