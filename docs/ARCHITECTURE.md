# Architecture

Status: the ledger, export, comparison and one-day view are built. The 30-day matrix and the biometrics link are planned.

    ledger.jsonl ----\
    catalogue.json --+--> export.py --> daily_totals.json --\
                                                            +--> compare.py --> view.py --> one HTML page
    targets.json -------------------------------------------/

    planned: a 30-day matrix from the daily totals, and an optional biometrics table shown beside them

## Parts

- **Ledger:** an append-only log, one line per entry. Corrections are new entries that point at the one they replace.
- **Catalogue:** foods and their nutrient values, each with a source.
- **Standing day (targets file):** the daily budget: energy, macronutrients and a short list of micronutrients, with floors, ceilings and ranges.
- **Export:** a script that reads the ledger and the catalogue and writes daily totals, carrying the weakest confidence label among that day's entries.
- **Compare:** a script that sets the daily totals against the targets file: under, within, over or missing.
- **View:** a static page generated from the comparison. They are never edited by hand.
- **Biometrics link (planned):** adapters map a device's export into a device-neutral daily table, which feeds views that show intake next to sleep and recovery.

## Design choices

- Plain files, so every change is a readable diff.
- One direction of data flow. Views are outputs.
- No real data in the repository.
- Every number carries a confidence label. Missing stays missing.
