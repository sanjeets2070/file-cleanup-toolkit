import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cleanup  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = [ROOT / "sample_data" / "messy_orders_jan.csv", ROOT / "sample_data" / "messy_orders_feb.xlsx"]


@pytest.mark.parametrize("raw,expected", [
    ("98765 43210", "+919876543210"),
    ("+91-91234-56789", "+919123456789"),
    ("09876501234", "+919876501234"),
    ("0091 99887 76655", "+919988776655"),
    ("12345", ""),
    ("5123456789", ""),      # Indian mobile numbers start with 6, 7, 8 or 9
    (None, ""),
])
def test_phone(raw, expected):
    assert cleanup.normalise_phone(raw) == expected


@pytest.mark.parametrize("raw,expected", [
    ("Rs. 1,299", 1299.0),
    ("₹2,450", 2450.0),
    ("Rs 699.50", 699.5),
    ("1,299.00", 1299.0),
    ("850", 850.0),
    ("", None),
    ("n/a", None),
])
def test_amount(raw, expected):
    assert cleanup.parse_amount(raw) == expected


@pytest.mark.parametrize("raw,expected", [
    ("05/01/2026", "2026-01-05"),      # day first
    ("2026-01-07", "2026-01-07"),
    ("7 Jan 2026", "2026-01-07"),
    ("15.01.2026", "2026-01-15"),
    ("31/02/2026", ""),                # impossible date is flagged, not guessed
    ("not available", ""),
])
def test_date(raw, expected):
    assert cleanup.parse_date(raw) == expected


def test_email():
    assert cleanup.normalise_email(" NEHA.GUPTA@EXAMPLE.COM ") == "neha.gupta@example.com"
    assert cleanup.normalise_email("rohan.verma@example") == ""


def test_full_run_counts():
    good, review, summary = cleanup.clean(SAMPLES, key="order_id")
    assert summary["rows_in"] == 14
    assert summary["duplicates_removed"] == 2
    assert summary["rows_clean"] + summary["rows_needing_review"] == 12
    assert good["order_id"].is_unique
    assert set(good["order_id"]) == {"ORD-1001", "ORD-1002", "ORD-1008", "ORD-1009", "ORD-1010"} | set()
    assert (good["amount"] > 100).all()          # catches the "Rs." parsing bug


def test_excel_output(tmp_path):
    good, review, summary = cleanup.clean(SAMPLES)
    out = tmp_path / "clean.xlsx"
    cleanup.write_excel(good, review, summary, out)
    sheets = pd.read_excel(out, sheet_name=None, dtype=str)
    assert set(sheets) == {"Clean", "Needs review", "Summary"}
    assert sheets["Clean"]["phone"].str.startswith("+91").all()
