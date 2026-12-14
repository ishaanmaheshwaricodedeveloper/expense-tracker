import math
import re
from datetime import datetime, date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "expenses_raw.csv"
OUT = ROOT / "data" / "processed"

REPORT_START, REPORT_END = date(2025, 1, 1), date(2025, 12, 31)
DATE_FORMATS = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d-%b-%Y", "%d/%m/%Y"]   # d/m/Y = Indian day-first convention

CATEGORIES = [  # (id, name, is_essential)
    (1, "Rent & Housing", "Y"), (2, "Food & Dining", "N"), (3, "Groceries", "Y"), (4, "Utilities", "Y"),
    (5, "Transport", "Y"), (6, "Shopping", "N"), (7, "Entertainment", "N"), (8, "Health", "Y"),
    (9, "Education", "Y"), (10, "Travel", "N"), (11, "Subscriptions", "N"), (12, "Uncategorised", "N"),
]
CATEGORY_ID = {n: i for i, n, _ in CATEGORIES}

# raw spelling -> canonical (lower-cased keys)
SYNONYMS = {
    "food": "Food & Dining", "food & dining": "Food & Dining", "food and dining": "Food & Dining",
    "grocery": "Groceries", "groceries": "Groceries",
    "transport": "Transport", "travel - local": "Transport",
    "shopping": "Shopping", "entertainment": "Entertainment", "fun": "Entertainment",
    "subscription": "Subscriptions", "subscriptions": "Subscriptions",
    "rent": "Rent & Housing", "rent & housing": "Rent & Housing",
    "utility": "Utilities", "utilities": "Utilities", "bills": "Utilities",
    "health": "Health", "education": "Education", "travel": "Travel", "uncategorised": "Uncategorised",
}
BLANK_TOKENS = {"", "na", "n/a", "none", "null", "nan", "-"}

# keyword rules, first match wins (order matters)
RULES = [
    ("Food & Dining", ["zomato", "swiggy", "dominos", "pizza", "cafe", "canteen", "restaurant"]),
    ("Groceries", ["bigbasket", "kirana", "grocer", "vegetable", "fruits", "supermarket"]),
    ("Transport", ["uber", "ola ", "ola auto", "metro", "petrol", "fuel", "auto ride", "cab"]),
    ("Subscriptions", ["netflix", "spotify", "prime video", "youtube premium"]),
    ("Shopping", ["amazon", "myntra", "flipkart", "ajio"]),
    ("Health", ["pharmacy", "medicine", "doctor", "clinic", "hospital"]),
    ("Travel", ["irctc", "train ticket", "bus ticket", "flight", "redbus"]),
    ("Education", ["udemy", "course", "stationery", "books", "coursera"]),
    ("Entertainment", ["movie", "pvr", "steam", "bowling", "concert"]),
    ("Utilities", ["electricity", "water", "gas bill", "recharge", "broadband"]),
    ("Rent & Housing", ["rent", "pg ", "hostel"]),
]


def clean_text(x):
    return re.sub(r"\s+", " ", str(x)).strip() if pd.notna(x) else ""


def parse_date(s):
    s = clean_text(s)
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date()      # drops the time part -> month-end safe
        except ValueError:
            continue
    return None


def parse_amount(s):
    s = clean_text(s)
    s = re.sub(r"(₹|rs\.?|inr)", "", s, flags=re.I).replace(",", "").strip()
    try:
        value = float(s)
        return value if math.isfinite(value) else None
    except ValueError:
        return None


def categorise(raw_cat, description):
    """Return (category, source) where source in GIVEN / RULE / DEFAULT."""
    key = clean_text(raw_cat).lower()
    if key not in BLANK_TOKENS:
        if key in SYNONYMS:
            return SYNONYMS[key], "GIVEN"
    desc = clean_text(description).lower() + " "
    for cat, words in RULES:
        if any(w in desc for w in words):
            return cat, "RULE"
    return "Uncategorised", "DEFAULT"


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(RAW, dtype=str, keep_default_na=False, encoding="utf-8")
    rejected = []

    df = raw.copy()
    for c in df.columns:
        df[c] = df[c].map(clean_text)

    df["txn_date"] = df["txn_date"].map(parse_date)
    df["amount_num"] = df["amount"].map(parse_amount)

    def reject(mask, reason):
        nonlocal df
        bad = raw.loc[df.index[mask]].copy()
        bad["reject_reason"] = reason
        rejected.append(bad)
        df = df[~mask].copy()

    reject(df["txn_id"].eq(""), "missing_id")
    reject(df["txn_date"].isna(), "invalid_date")
    reject(df["amount_num"].isna(), "invalid_amount")
    reject(df["txn_date"].map(lambda d: not (REPORT_START <= d <= REPORT_END) if d else True), "outside_reporting_window")
    reject(df["amount_num"].round(2) == 0, "zero_amount")

    def resolve_type(row):
        t = row["txn_type"].upper()
        if t in ("EXPENSE", "REFUND"):
            return t
        return "REFUND" if row["amount_num"] < 0 else "EXPENSE"
    df["txn_type"] = df.apply(resolve_type, axis=1)
    df["amount"] = df["amount_num"].abs().round(2)

    dup = df.duplicated(subset=["txn_id"], keep="first")
    reject(dup, "duplicate_txn_id")


    res = df.apply(lambda r: categorise(r["category"], r["description"]), axis=1)
    df["category_name"] = res.map(lambda x: x[0])
    df["category_source"] = res.map(lambda x: x[1])
    df["category_id"] = df["category_name"].map(CATEGORY_ID)
    df["txn_date"] = pd.to_datetime(df["txn_date"])
    df["date_key"] = df["txn_date"].dt.strftime("%Y%m%d").astype(int)
    df["signed_amount"] = df["amount"].where(df["txn_type"] == "EXPENSE", -df["amount"])
    fact = df.sort_values(["txn_date", "txn_id"])[
        ["txn_id", "date_key", "txn_date", "category_id", "category_name", "description", "amount",
         "txn_type", "signed_amount", "payment_mode", "category_source"]].reset_index(drop=True)
    fact.insert(0, "expense_id", range(1, len(fact) + 1))
    fact["txn_date"] = fact["txn_date"].dt.strftime("%Y-%m-%d")

    fact["month"] = fact["txn_date"].str[:7]
    fact.to_csv(OUT / "expenses.csv", index=False, float_format="%.2f")
    pd.concat(rejected).to_csv(OUT / "rejected.csv", index=False)

    totals = fact.groupby("month")["signed_amount"].sum().round(2)
    source = pd.read_csv(RAW.with_name("ground_truth_monthly.csv"), index_col="month")
    report = source.join(totals.rename("net_spend"), how="outer")
    report["difference"] = (report.net_spend - report.expected_net_spend).round(2)
    report.to_csv(OUT / "monthly.csv", float_format="%.2f")
    print(f"Accepted {len(fact)} of {len(raw)} transactions")
    print(report.to_string())
    if len(report) != 12 or not report.difference.eq(0).all():
        raise ValueError("Monthly totals do not match the sample")
    print(f"Annual net spend: INR {totals.sum():,.2f}")


if __name__ == "__main__":
    run()
