"""Clean and merge messy order and contact files (CSV or Excel).

Usage:
    python cleanup.py sample_data/messy_orders_jan.csv sample_data/messy_orders_feb.xlsx \
        --out output/clean_orders.xlsx --key order_id

What it does:
  * merges any number of CSV / Excel files into one table
  * harmonises column names (e.g. "Order ID", "OrderID" -> order_id)
  * trims spaces, fixes name and city capitalisation
  * normalises Indian phone numbers to +91XXXXXXXXXX
  * lower-cases emails and flags invalid ones
  * converts mixed date formats to YYYY-MM-DD (day first, as used in India)
  * converts amounts like "Rs. 1,299" or "₹850" to numbers
  * removes duplicate rows by a key column
  * writes an Excel file with three sheets: Clean, Needs review, Summary

All data in this repository is fictional.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

COLUMN_ALIASES = {
    "order_id": {"order_id", "orderid", "order_no", "order_number", "order"},
    "customer_name": {"customer_name", "name", "customer", "full_name"},
    "phone": {"phone", "mobile", "phone_number", "contact", "mobile_no"},
    "email": {"email", "email_id", "e_mail", "email_address"},
    "order_date": {"order_date", "date", "ordered_on", "order_dt"},
    "item": {"item", "product", "product_name", "sku"},
    "amount": {"amount", "total", "total_inr", "price", "order_value"},
    "city": {"city", "town", "location"},
}

DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d %b %Y", "%d %B %Y", "%d/%m/%y"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _snake(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")


def harmonise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename columns to the standard names; unknown columns are kept in snake_case."""
    lookup = {alias: std for std, aliases in COLUMN_ALIASES.items() for alias in aliases}
    return df.rename(columns={c: lookup.get(_snake(c), _snake(c)) for c in df.columns})


def clean_text(value) -> str:
    """Trim, collapse inner spaces and apply Title Case."""
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value)).strip().title()


def normalise_phone(value) -> str:
    """Return +91XXXXXXXXXX for valid Indian mobile numbers, else an empty string."""
    if pd.isna(value):
        return ""
    digits = re.sub(r"\D", "", str(value))
    if digits.startswith("0091"):
        digits = digits[4:]
    elif digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]
    elif digits.startswith("0") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) == 10 and digits[0] in "6789":
        return "+91" + digits
    return ""


def normalise_email(value) -> str:
    """Lower-case and validate; invalid emails become an empty string."""
    if pd.isna(value):
        return ""
    email = str(value).strip().lower()
    return email if EMAIL_RE.match(email) else ""


def parse_date(value) -> str:
    """Convert common date formats to YYYY-MM-DD. Day comes first in ambiguous dates."""
    if pd.isna(value) or str(value).strip() == "":
        return ""
    if isinstance(value, (pd.Timestamp,)):
        return value.strftime("%Y-%m-%d")
    text = str(value).strip()
    for fmt in DATE_FORMATS:
        try:
            return pd.to_datetime(text, format=fmt).strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            continue
    return ""


def parse_amount(value):
    """Turn 'Rs. 1,299', '₹850' or '1299.50' into a float; invalid values become None."""
    if pd.isna(value):
        return None
    text = re.sub(r"(?i)\b(rs|inr)\b\.?|₹", "", str(value))  # drop currency labels first
    cleaned = re.sub(r"[^\d.]", "", text)
    if cleaned.count(".") > 1 or cleaned in {"", "."}:
        return None
    return float(cleaned)


def read_file(path: Path) -> pd.DataFrame:
    """Read a CSV or Excel file as text so nothing is changed silently."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])
    elif suffix in {".xlsx", ".xls"}:
        df = pd.read_excel(path, dtype=str)
    else:
        raise ValueError(f"Unsupported file type: {path.name}")
    df = harmonise_columns(df)
    df["source_file"] = path.name
    return df


def clean(paths: list[Path], key: str = "order_id") -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Merge and clean the files. Returns (clean_rows, rows_needing_review, summary)."""
    frames = [read_file(Path(p)) for p in paths]
    merged = pd.concat(frames, ignore_index=True)
    rows_in = len(merged)

    for col in ("customer_name", "city", "item"):
        if col in merged:
            merged[col] = merged[col].map(clean_text)
    if "phone" in merged:
        merged["phone"] = merged["phone"].map(normalise_phone)
    if "email" in merged:
        merged["email"] = merged["email"].map(normalise_email)
    if "order_date" in merged:
        merged["order_date"] = merged["order_date"].map(parse_date)
    if "amount" in merged:
        merged["amount"] = merged["amount"].map(parse_amount)
    if key in merged:
        merged[key] = merged[key].astype("string").str.strip().str.upper()

    before_dedupe = len(merged)
    if key in merged:
        merged = merged.dropna(subset=[key]).drop_duplicates(subset=[key], keep="first")
    duplicates_removed = before_dedupe - len(merged)

    problems = pd.Series("", index=merged.index)
    checks = {"phone": "missing or invalid phone", "email": "missing or invalid email",
              "order_date": "missing or invalid date", "amount": "missing or invalid amount"}
    for col, message in checks.items():
        if col in merged:
            bad = merged[col].isna() | (merged[col] == "")
            problems = problems.where(~bad, problems + message + "; ")

    review = merged[problems != ""].copy()
    review["problems"] = problems[problems != ""].str.rstrip("; ")
    good = merged[problems == ""].copy()

    summary = {
        "files_read": len(frames),
        "rows_in": rows_in,
        "duplicates_removed": duplicates_removed,
        "rows_clean": len(good),
        "rows_needing_review": len(review),
    }
    return good.reset_index(drop=True), review.reset_index(drop=True), summary


def write_excel(good: pd.DataFrame, review: pd.DataFrame, summary: dict, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        good.to_excel(writer, sheet_name="Clean", index=False)
        review.to_excel(writer, sheet_name="Needs review", index=False)
        pd.DataFrame(list(summary.items()), columns=["measure", "value"]).to_excel(
            writer, sheet_name="Summary", index=False)
        for sheet in writer.sheets.values():
            for column_cells in sheet.columns:
                width = max(len(str(c.value)) if c.value is not None else 0 for c in column_cells)
                sheet.column_dimensions[column_cells[0].column_letter].width = min(width + 2, 45)


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean and merge messy CSV / Excel files.")
    parser.add_argument("inputs", nargs="+", type=Path, help="CSV or Excel files to merge")
    parser.add_argument("--out", type=Path, default=Path("output/clean_orders.xlsx"))
    parser.add_argument("--key", default="order_id", help="column used to remove duplicates")
    args = parser.parse_args()

    good, review, summary = clean(args.inputs, key=args.key)
    write_excel(good, review, summary, args.out)
    print(f"Wrote {args.out}")
    for name, value in summary.items():
        print(f"  {name}: {value}")


if __name__ == "__main__":
    main()
