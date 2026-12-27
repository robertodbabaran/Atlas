# Known limits

What Atlas does not do today. This page changes when the code changes.

## Built

- A ledger helper that only adds lines. It enforces the four labels, ranges on estimates, `null` for unknown amounts, real calendar dates, unique ids, and one correction per entry (`scripts/ledger.py`).
- An export that writes daily totals and a freshness file, keeping missing values missing (`scripts/export.py`).
- A comparison of daily totals with a targets file (`scripts/compare.py`), and a static page showing one day and the seven days up to it (`scripts/view.py`).
- A reproducible synthetic sample, with tests.

## Limits of what is built

| Limit | Effect |
|---|---|
| The day label ignores the catalogue's `source_status` | A weighed portion of a food whose nutrients are estimated still reads `weighed`. |
| No lock on the ledger file | Two programs that append at the same moment can write the same id. The next read reports it. Use one writer. |
| `append` re-reads the whole file | Fine for thousands of entries. Slow for very large files. |
| No command line for adding an entry | Entries are added by calling `ledger.append` from Python, or by hand. |
| No backup and no dry run in `ledger.py` | See `docs/DATA_BACKUP_GUIDE.md`. |
| The view does not show `freshness.json` | Check that file yourself before you rely on a page. |

## Not built

| Item | Status |
|---|---|
| A 30-day matrix | Planned. |
| Unit conversion between grams, millilitres and items | Not planned. Mismatches stay `null`. |
| Recipes that combine foods | Not planned for v0.1. A recipe is a catalogue entry. |
| Default targets | Not planned. You supply your own. |
| Reading photos or labels | Not part of this repository. Entries are typed in. |
| Any wearable data | Planned (v0.3). Only a schema proposal exists, in `docs/SOURCE_SCHEMA.md`. |

## Things the export will not tell you

- Whether a day with no entries was a fast, a forgotten log or a day off.
- Whether a catalogue value is right. It only says where the value came from.
- Whether the amounts are typical. It does not judge intake.

## Not advice

Atlas is bookkeeping. It makes no recommendation about what to eat. See `DISCLAIMER.md`.
