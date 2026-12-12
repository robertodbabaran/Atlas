# Unit mismatch

A catalogue entry states its basis in `per`, for example `100 g`, `100 ml` or `1 item`. A ledger entry states an amount and a unit. The export only combines them when the unit matches the basis.

## What counts as a match

| Catalogue `per` | Ledger unit that works | Does not work |
|---|---|---|
| `100 g` | `g` | `ml`, `item` |
| `100 ml` | `ml` | `g`, `item` |
| `1 item` | `item` | `g`, `ml` |

Any other `per` string is also treated as a mismatch.

## What happens on a mismatch

The line cannot contribute to any nutrient that day. Each nutrient total becomes `null`, `missing_inputs` goes up by one, and the line adds nothing to `known_sum`. The export does not convert grams to millilitres or items to grams, because that needs a density or a unit weight that Atlas does not guess.

## How to fix it

1. Add a second catalogue entry with the basis you actually log in. A food eaten both by weight and by piece can have two entries.
2. Write a correction line that restates the amount in the matching unit. See `docs/CORRECTIONS.md`.
3. Run the export again. `missing_inputs` should drop.

## Why Atlas does not guess

A silent conversion would produce a plausible total that nobody checked. A `null` with a count is visible and fixable. See `docs/MISSING_VALUES.md`.
