# Atlas

A food ledger that works like a set of books. Entries are never edited, every figure says how it was obtained, and a missing number is never turned into a zero.

It answers one question a spreadsheet hides: *how much of today's total do I actually know?*

**Status:** early. The ledger, export, comparison and one-day view work and are tested. The 30-day matrix and the wearable link are not built. No version has been tagged. All data in this repository is invented.

![Targets versus actual, on synthetic data](docs/assets/view_sample.png)

## Try it

Python 3.13, standard library only, nothing to install. From the repository root:

```
python scripts/export.py --ledger data/sample/ledger.synthetic.jsonl --catalogue data/sample/catalogue.extended.synthetic.json --out out/ --as-of 2099-01-31
python scripts/compare.py --totals out/daily_totals.json --targets config/targets.synthetic.json --out out/
python scripts/view.py --compare out/compare.json --out out/view.html --date 2099-01-28
python -m unittest discover -s tests
```

Open `out/view.html`. The second command prints `25 days x 11 targets compared; missing 71, over 13, under 111, within 80`. The 71 missing are the point: a tracker that fills gaps would print a confident number in each of them.

## The problem

I come from finance, where a total built on a guess has to say so. Food logs do not work that way. People forget to weigh things, estimate restaurant meals and leave gaps, and the app adds it all up to one confident number.

Atlas borrows three controls from bookkeeping:

| Control | What it does here | Where |
|---|---|---|
| Correcting entries | A mistake is fixed by a new line that names the old one. The old line stays. An entry can be corrected once, so a fix can never count twice. | `scripts/ledger.py` |
| Evidence grade | Every entry is `label`, `weighed`, `estimate` (with a range) or `unconfirmed`. A day takes the weakest grade it contains. | `scripts/ledger.py`, `scripts/export.py` |
| Incomplete is not zero | If one input is missing, the day's total is `null`, and the part that is known is shown beside it as `known_sum`. | `scripts/export.py` |

## How it fits together

```
ledger.jsonl + catalogue.json --> export.py --> daily_totals.json, freshness.json
daily_totals.json + targets    --> compare.py --> compare.json   (under, within, over, missing)
compare.json                   --> view.py --> one static HTML page
```

Each step reads files and writes files, and the same inputs give the same bytes. Outputs record the SHA-256 of their inputs, so a figure can be traced to the exact ledger it came from.

## Decisions and what they cost

- **A file, not a database.** Every change is a readable diff. The cost: `append` re-reads the whole ledger, and there is no lock, so it suits one writer and thousands of entries, not many writers or millions.
- **A strict `null`.** One blank fibre value makes the whole day's fibre unknown. That is honest and it is annoying: 71 of the 275 sample cells are missing. `known_sum` is the compromise.
- **No unit conversion.** Grams against a per-item food gives `null`, not a guess.
- **No default targets.** You supply them. The sample targets are invented.

## Known gaps

- Catalogue values carry their own `source_status`, but the day's label looks only at the entries. A weighed portion of a food with estimated nutrients still reads `weighed`.
- Entries are added by calling `ledger.append` from Python. There is no command line for logging yet.
- `freshness.json` is written, but the view does not show it.

More in [docs/KNOWN_LIMITS.md](docs/KNOWN_LIMITS.md). Design notes: [data model](docs/DATA_MODEL.md), [corrections](docs/CORRECTIONS.md), [missing values](docs/MISSING_VALUES.md), [a worked two-day example](docs/WORKED_EXAMPLE_TWO_DAYS.md).

## How this was made

I designed and directed Atlas; the code was written with AI agents. Work is built and tested privately first and then published here one file at a time by a scheduled script, so commit dates are publication dates.

## Privacy, advice and licence

Only synthetic data is, or will be, committed. If you use your own data, keep it outside the repository. Atlas is a bookkeeping tool and gives no medical or dietary advice ([DISCLAIMER.md](DISCLAIMER.md)). It is not affiliated with any device maker. No licence has been chosen yet, so all rights are reserved for now.

Roberto Babaran, Toronto
