# Known limits

What Atlas does not do today. This page changes when the code changes. Items marked planned are not built.

## Built

- An append-only ledger helper that enforces the four labels, ranges on estimates, `null` for unknown amounts and corrections that point at real ids.
- An export that writes daily totals and a freshness file, keeping missing values missing.
- A reproducible synthetic sample, with tests.

## Not built

| Limit | Status |
|---|---|
| Views or charts of the exported totals | Planned. |
| A 30-day matrix | Planned. |
| Unit conversion between grams, millilitres and items | Not planned. Mismatches stay `null`. |
| Recipes that combine foods | Not planned for v0.1. A recipe is a catalogue entry. |
| Targets and comparison against targets | The config file holds placeholders only. No default targets are shipped. |
| Reading photos or labels | Not part of this repository. Entries are typed in. |
| Any wearable data | Not part of this repository. |

## Things the export will not tell you

- Whether a day with no entries was a fast, a forgotten log or a day off.
- Whether a catalogue value is right. It only says where the value came from.
- Whether the amounts are typical. It does not judge intake.

## Not advice

Atlas is bookkeeping. It makes no recommendation about what to eat. See `DISCLAIMER.md`.

## Changing this page

When a planned item is built and has run on sample data, move it to Built in the same commit that adds the code. The README follows the same rule.
