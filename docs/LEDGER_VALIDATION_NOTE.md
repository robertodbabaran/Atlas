# Ledger validation: what is checked and why

`scripts/ledger.py` checks every entry before it is added. This note lists each rule and the reason for it. All examples use invented values.

| Rule | Reason |
|---|---|
| Required fields: `id`, `date`, `slot`, `food_id`, `amount`, `unit`, `status` | An entry with a gap cannot be totalled or traced |
| `status` is one of `label`, `weighed`, `estimate`, `unconfirmed` | Every figure says how it was obtained. See `docs/CONFIDENCE_LABELS.md` |
| `unit` is `g`, `ml` or `item` | Totals need a known unit |
| `amount` is a number of zero or more, or `null` | Negative amounts are always a typing error. `null` means not known |
| An `estimate` carries `range` as `[low, high]` and the amount sits inside it | A guess shows its width. See `docs/ESTIMATE_MIDPOINT_RULE.md` |
| `id` is unique | A correction has to point at exactly one entry |
| `corrects` names another entry that exists | The old line stays; the new line says which one it replaces. See `docs/CORRECTIONS.md` |

## What is not checked

- Whether the amount is realistic. A person decides that.
- Whether the food exists in a catalogue. That is a separate, optional check.
- Whether a date is in the future. Planned entries are allowed to be added early.

## A failed check

A failed check adds nothing. The error names the rule, and the ledger file is unchanged. Fix the entry and add it again.

## Missing is not zero

A `null` amount stays `null` through every step. A day total with a `null` input is reported as unknown, with the sum of the known parts beside it. See `docs/TOTALS_ONLY_EXPORT.md`.
