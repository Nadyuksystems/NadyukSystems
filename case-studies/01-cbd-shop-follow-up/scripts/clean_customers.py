"""
clean_customers.py: turn messy register exports + old spreadsheets into one
clean master customer list, with a next action for every customer.

A rebuild of the logic from case study 01, written from scratch for this repo
and run only on made-up sample data. Python 3.9+, standard library only.

    python clean_customers.py                     # uses ../sample-data
    python clean_customers.py --as-of 2026-08-11  # fix "today" for repeatable output

What it does, in order (each step maps to a lesson in the case study):
  1. Drops double-fired sales (same Sale ID twice).          -> lesson 7
  2. Filters placeholder "customers" (walk-ins, delivery
     apps, cash sales, tests) into their own file.           -> lesson 4
  3. Normalizes phones to E.164 and emails to lowercase,
     and flags phones that can't be fixed.                   -> lesson 5
  4. Merges everything into one row per person: phone first,
     email second. Live register contact info wins; visits
     and spend from the old spreadsheets add up.             -> lesson 5
  5. Segments customers and picks a next action. Only a
     recorded, timestamped opt-in gets an automatic text.
     Everyone else goes to a staff call list.                -> lesson 6
"""

from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

PLACEHOLDER_CODES = {"walkin", "walk-in", "doordash", "ubereats", "grubhub", "cash sale", "test"}

FIRST_TIME_CHECK_IN_DAY = 7   # first-time buyers get a check-in around day 7
LAPSED_DAY = 45               # repeat customers come up for follow-up around day 45
WIN_BACK_DAY = 365            # no purchase in a year
VIP_SHARE = 0.20              # top 20% of spenders


# ---------------------------------------------------------------- cleaning

def normalize_phone(raw: str) -> str | None:
    """'(480) 555-0101', '480.555.0101', '+1 480 555 0101' -> '+14805550101'.
    Returns None if it can't be made into a valid US number."""
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10 or digits[0] in "01":
        return None
    return "+1" + digits


def normalize_email(raw: str) -> str | None:
    email = (raw or "").strip().lower()
    return email if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) else None


def is_placeholder(row: dict) -> bool:
    return row["Customer Code"].strip().lower() in PLACEHOLDER_CODES


def parse_date(raw: str) -> date | None:
    return datetime.strptime(raw, "%Y-%m-%d").date() if raw else None


# ---------------------------------------------------------------- model

@dataclass
class Customer:
    name: str = ""
    phone: str | None = None
    email: str | None = None
    store: str = ""
    visits: int = 0
    spend: float = 0.0
    last_visit: date | None = None
    birthday: str = ""
    text_consent: bool = False
    consent_date: str = ""
    sources: set = field(default_factory=set)
    live_contact_date: date | None = None   # when the live register last set contact info

    def add_visit(self, when: date | None, amount: float) -> None:
        self.visits += 1
        self.spend += amount
        if when and (self.last_visit is None or when > self.last_visit):
            self.last_visit = when


class CustomerBook:
    """One row per person. Matches on normalized phone first, email second."""

    def __init__(self) -> None:
        self.customers: list[Customer] = []
        self.by_phone: dict[str, Customer] = {}
        self.by_email: dict[str, Customer] = {}

    def find_or_create(self, phone: str | None, email: str | None) -> Customer:
        cust = (phone and self.by_phone.get(phone)) or (email and self.by_email.get(email))
        if cust is None:
            cust = Customer()
            self.customers.append(cust)
        return cust

    def index(self, cust: Customer) -> None:
        if cust.phone:
            self.by_phone[cust.phone] = cust
        if cust.email:
            self.by_email[cust.email] = cust


# ---------------------------------------------------------------- loading

def load_register(path: Path, book: CustomerBook, non_contact: list, review: list) -> dict:
    stats = {"raw_rows": 0, "double_fired": 0, "placeholders": 0}
    seen_sales: set[str] = set()
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            stats["raw_rows"] += 1
            if row["Sale ID"] in seen_sales:            # lesson 7: same event twice
                stats["double_fired"] += 1
                continue
            seen_sales.add(row["Sale ID"])

            if is_placeholder(row):                      # lesson 4: not a real customer
                stats["placeholders"] += 1
                non_contact.append(row)
                continue

            phone = normalize_phone(row["Phone"])
            email = normalize_email(row["Email"])
            if row["Phone"] and not phone:
                review.append({"source": "register", "name": f'{row["First Name"]} {row["Last Name"]}',
                               "raw_phone": row["Phone"], "issue": "phone could not be normalized"})

            cust = book.find_or_create(phone, email)
            sale_date = parse_date(row["Sale Date"])
            cust.add_visit(sale_date, float(row["Total"] or 0))
            cust.sources.add("register")

            # Live register contact info wins, newest sale first.
            if cust.live_contact_date is None or (sale_date and sale_date >= cust.live_contact_date):
                cust.live_contact_date = sale_date
                cust.name = f'{row["First Name"]} {row["Last Name"]}'.strip()
                cust.phone = phone or cust.phone
                cust.email = email or cust.email
                cust.store = row["Store"]

            # Consent only counts with a timestamp (lesson 6).
            if row["SMS Consent"].strip().upper() == "OPTED_IN" and row["SMS Consent Date"]:
                cust.text_consent = True
                cust.consent_date = row["SMS Consent Date"]

            book.index(cust)
    return stats


def load_legacy(path: Path, book: CustomerBook, review: list) -> dict:
    stats = {"legacy_rows": 0, "legacy_matched": 0}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            stats["legacy_rows"] += 1
            phone = normalize_phone(row["Phone"])
            email = normalize_email(row["Email"])
            if row["Phone"] and not phone:
                review.append({"source": "legacy", "name": row["Name"],
                               "raw_phone": row["Phone"], "issue": "phone could not be normalized"})

            cust = book.find_or_create(phone, email)
            if cust.sources:
                stats["legacy_matched"] += 1
            cust.sources.add("legacy")

            # History adds up.
            cust.visits += int(row["Visits"] or 0)
            cust.spend += float(row["Total Spent"] or 0)
            last = parse_date(row["Last Visit"])
            if last and (cust.last_visit is None or last > cust.last_visit):
                cust.last_visit = last
            cust.birthday = cust.birthday or row["Birthday"]

            # Contact info only fills gaps. It never overwrites the live register.
            cust.name = cust.name or row["Name"]
            cust.phone = cust.phone or phone
            cust.email = cust.email or email
            cust.store = cust.store or row["Store"]
            book.index(cust)
    return stats


# ---------------------------------------------------------------- follow-up rules

def segment_and_action(customers: list[Customer], as_of: date) -> list[dict]:
    ranked = sorted(customers, key=lambda c: c.spend, reverse=True)
    vip_count = max(1, round(len(ranked) * VIP_SHARE))
    vips = {id(c) for c in ranked[:vip_count]}

    rows = []
    for c in customers:
        days = (as_of - c.last_visit).days if c.last_visit else None

        if days is not None and days >= WIN_BACK_DAY:
            segment = "Win-back"
        elif id(c) in vips:
            segment = "VIP"
        elif c.visits == 1 and (days is None or days < LAPSED_DAY):
            segment = "First-time"
        elif days is not None and days >= LAPSED_DAY:
            segment = "Lapsed"
        else:
            segment = "Active"

        if segment == "VIP":
            action = "Personal thank-you"
        elif segment == "Active":
            action = "None"
        elif segment == "First-time" and (days or 0) < FIRST_TIME_CHECK_IN_DAY:
            action = f"Wait (check-in at day {FIRST_TIME_CHECK_IN_DAY})"
        elif c.text_consent and c.phone:
            action = "Auto check-in text"
        elif c.phone:
            action = "Staff call"
        else:
            action = "Email / in-store consent ask"

        rows.append({
            "name": c.name,
            "phone_e164": c.phone or "",
            "email": c.email or "",
            "store": c.store,
            "last_visit": c.last_visit.isoformat() if c.last_visit else "",
            "days_since": "" if days is None else days,
            "visits": c.visits,
            "total_spend": f"{c.spend:.2f}",
            "segment": segment,
            "text_consent": "Yes" if c.text_consent else "No",
            "consent_date": c.consent_date,
            "birthday": c.birthday,
            "next_action": action,
            "sources": "+".join(sorted(c.sources)),
        })

    rows.sort(key=lambda r: float(r["total_spend"]), reverse=True)
    for i, r in enumerate(rows, 1):
        r["customer_id"] = f"SAMPLE-{i:03d}"
    return rows


# ---------------------------------------------------------------- output

def write_csv(path: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = fields or (list(rows[0].keys()) if rows else [])
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", type=Path, default=here.parent / "sample-data")
    ap.add_argument("--out", type=Path, default=here.parent / "sample-data" / "output")
    ap.add_argument("--as-of", default="2026-08-11", help="treat this date as today (YYYY-MM-DD)")
    args = ap.parse_args()
    as_of = parse_date(args.as_of)

    book, non_contact, review = CustomerBook(), [], []
    reg = load_register(args.data / "register-export-sample.csv", book, non_contact, review)
    leg = load_legacy(args.data / "legacy-spreadsheet-sample.csv", book, review)
    master = segment_and_action(book.customers, as_of)

    order = ["customer_id", "name", "phone_e164", "email", "store", "last_visit", "days_since",
             "visits", "total_spend", "segment", "text_consent", "consent_date", "birthday",
             "next_action", "sources"]
    write_csv(args.out / "master_customers.csv", master, order)
    write_csv(args.out / "non_contact_transactions.csv", non_contact)
    write_csv(args.out / "needs_review.csv", review, ["source", "name", "raw_phone", "issue"])

    actions: dict[str, int] = {}
    for r in master:
        actions[r["next_action"]] = actions.get(r["next_action"], 0) + 1

    print(f"As of {as_of}")
    print(f"  register rows in ........ {reg['raw_rows']}")
    print(f"  double-fired sales ...... {reg['double_fired']} dropped")
    print(f"  placeholder rows ........ {reg['placeholders']} moved to non_contact_transactions.csv")
    print(f"  legacy rows in .......... {leg['legacy_rows']} ({leg['legacy_matched']} matched an existing customer)")
    print(f"  phones needing review ... {len(review)}")
    print(f"  clean customers out ..... {len(master)}")
    print("  next actions:")
    for action, n in sorted(actions.items(), key=lambda kv: -kv[1]):
        print(f"    {n:>3}  {action}")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
