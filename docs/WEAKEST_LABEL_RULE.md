# The weakest-label rule

A day's total is built from many entries, and the entries do not all have the same label. The export gives each day a single label: the weakest label among that day's entries.

## The order

From strongest to weakest: `label`, `weighed`, `estimate`, `unconfirmed`. This is the order in `docs/CONFIDENCE_LABELS.md`.

## Examples

| Entries that day | Day label |
|---|---|
| label, label, weighed | weighed |
| weighed, estimate, label | estimate |
| weighed, unconfirmed | unconfirmed |
| a single label entry | label |

## Why the weakest and not an average

A label is a statement about how a figure was obtained. There is no honest way to average "read from a package" with "could not say how much". One unconfirmed entry means part of the day's total is unknown, and a day label that hid that would overstate what is known.

## What it does not do

- It does not change any value. Totals come from the amounts and the catalogue, not from the label.
- It does not drop weak entries. They are counted in the total, with their ranges.
- It does not rank a day as good or bad. Day quality is a separate rule, in `docs/DAY_QUALITY_RULE.md`.

## For view builders

Show the day label next to any figure taken from that day. If a view shows several days, show each day's own label. Do not show the strongest label for a period.
