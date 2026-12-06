# File cleanup toolkit

Turns a pile of messy order and contact files into one clean Excel file, and tells you exactly which rows still need a human look.

**The problem:** the same customer typed three ways, dates in four formats, phone numbers with spaces and country codes, amounts like "Rs. 1,299", duplicate orders across files. Cleaning that by hand takes hours every week.

**What this does:** reads any number of CSV or Excel files, merges them, fixes what can be fixed safely, flags what can't, and writes one Excel file.

All data in this repository is fictional.

## Before and after

14 rows from two files (one CSV, one Excel with different column names) go in:

| Raw value | Becomes |
| --- | --- |
| `  aarav   mehta ` | `Aarav Mehta` |
| `98765 43210`, `+91-91234-56789`, `0091 99887 76655` | `+919876543210`, `+919123456789`, `+919988776655` |
| `Aarav.Mehta@Example.com ` | `aarav.mehta@example.com` |
| `05/01/2026`, `7 Jan 2026`, `15.01.2026` | `2026-01-05`, `2026-01-07`, `2026-01-15` |
| `Rs. 1,299`, `₹2,450`, `Rs 699.50` | `1299`, `2450`, `699.5` |
| `ORD-1001` appearing twice | kept once |

Result for the sample files:

| Measure | Value |
| --- | --- |
| Files read | 2 |
| Rows in | 14 |
| Duplicates removed | 2 |
| Clean rows | 5 |
| Rows needing review | 7 |

The output workbook has three sheets: **Clean**, **Needs review** (with the reason for each row) and **Summary**.

## What it flags instead of guessing

- Phone numbers that are not valid Indian mobile numbers (for example `12345`)
- Emails without a proper address (for example `rohan.verma@example`)
- Missing or impossible dates (`31/02/2026`, `not available`)
- Missing or unreadable amounts

A tool that silently "fixes" a wrong value is worse than no tool, so these rows go to the review sheet with the reason.

## Run it

```bash
pip install -r requirements.txt
python generate_samples.py          # recreates the fictional sample files
python cleanup.py sample_data/messy_orders_jan.csv sample_data/messy_orders_feb.xlsx \
    --out output/clean_orders.xlsx --key order_id
python -m pytest -q                 # 23 tests
```

Use your own files by passing their paths. `--key` is the column used to remove duplicates.

## Assumptions

- Dates are day first (`05/01/2026` means 5 January), as is usual in India.
- Phone validation covers Indian mobile numbers (10 digits starting 6 to 9).
- Column names are matched by common aliases (`Order ID`, `OrderID`, `Order No` all become `order_id`). Unknown columns are kept.
- Files are read as text so no value is changed before cleaning.

## Files

| File | Purpose |
| --- | --- |
| `cleanup.py` | The cleaner and command-line tool |
| `generate_samples.py` | Creates the fictional messy sample files |
| `sample_data/` | Messy example inputs (`generate_samples.py` creates the Excel one) |
| `tests/` | Automated tests for phones, amounts, dates, emails and a full run |

## Licence

MIT
# File cleanup toolkit

Turns a pile of messy order and contact files into one clean Excel file, and tells you exactly which rows still need a human look.

**The problem:** the same customer typed three ways, dates in four formats, phone numbers with spaces and country codes, amounts like "Rs. 1,299", duplicate orders across files. Cleaning that by hand takes hours every week.

**What this does:** reads any number of CSV or Excel files, merges them, fixes what can be fixed safely, flags what can't, and writes one Excel file.

All data in this repository is fictional.

## Before and after

14 rows from two files (one CSV, one Excel with different column names) go in:

| Raw value | Becomes |
| --- | --- |
| `  aarav   mehta ` | `Aarav Mehta` |
| `98765 43210`, `+91-91234-56789`, `0091 99887 76655` | `+919876543210`, `+919123456789`, `+919988776655` |
| `Aarav.Mehta@Example.com ` | `aarav.mehta@example.com` |
| `05/01/2026`, `7 Jan 2026`, `15.01.2026` | `2026-01-05`, `2026-01-07`, `2026-01-15` |
| `Rs. 1,299`, `₹2,450`, `Rs 699.50` | `1299`, `2450`, `699.5` |
| `ORD-1001` appearing twice | kept once |

Result for the sample files:

| Measure | Value |
| --- | --- |
| Files read | 2 |
| Rows in | 14 |
| Duplicates removed | 2 |
| Clean rows | 5 |
| Rows needing review | 7 |

The output workbook (`output/clean_orders.xlsx`) has three sheets: **Clean**, **Needs review** (with the reason for each row) and **Summary**.

## What it flags instead of guessing

- Phone numbers that are not valid Indian mobile numbers (for example `12345`)
- Emails without a proper address (for example `rohan.verma@example`)
- Missing or impossible dates (`31/02/2026`, `not available`)
- Missing or unreadable amounts

A tool that silently "fixes" a wrong value is worse than no tool, so these rows go to the review sheet with the reason.

## Run it

```bash
pip install -r requirements.txt
python generate_samples.py          # recreates the fictional sample files
python cleanup.py sample_data/messy_orders_jan.csv sample_data/messy_orders_feb.xlsx \
    --out output/clean_orders.xlsx --key order_id
python -m pytest -q                 # 23 tests
```

Use your own files by passing their paths. `--key` is the column used to remove duplicates.

## Assumptions

- Dates are day first (`05/01/2026` means 5 January), as is usual in India.
- Phone validation covers Indian mobile numbers (10 digits starting 6 to 9).
- Column names are matched by common aliases (`Order ID`, `OrderID`, `Order No` all become `order_id`). Unknown columns are kept.
- Files are read as text so no value is changed before cleaning.

## Files

| File | Purpose |
| --- | --- |
| `cleanup.py` | The cleaner and command-line tool |
| `generate_samples.py` | Creates the fictional messy sample files |
| `sample_data/` | Messy example inputs |
| `output/clean_orders.xlsx` | Example result |
| `tests/` | Automated tests for phones, amounts, dates, emails and a full run |

## Licence

MIT
