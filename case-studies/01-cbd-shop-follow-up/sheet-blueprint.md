# Sheet blueprint: master customer list

How the Google Sheet behind case study 01 is laid out. It's written so you could rebuild it from scratch. Column names and rules are general; nothing here comes from real customer data.

## The one rule everything follows

**Automations write to one tab. People work in other tabs.** The intake tab is append-only and nobody edits it. Every tab staff use is built from it with formulas, so sorting, filtering or typing a note can never break the feed.

```mermaid
flowchart TB
    Z[Zapier: new register sale] --> I[Webhook_Intake<br/>append-only]
    L[Old spreadsheets<br/>one-time import] --> H[Legacy_Import<br/>read-only]
    I --> M[Master_Customers<br/>formulas only]
    H --> M
    I -->|placeholder codes| N[Non_Contact_Transactions]
    M --> C[Daily_Call_List]
    M --> W[Win_Back]
    M --> B[Birthdays]
    M --> D[Dashboard]
    C -.staff notes.-> S[Call_Notes<br/>staff-owned]
```

## Tabs

| Tab | Who writes to it | What it holds |
| :--- | :--- | :--- |
| `Webhook_Intake` | Zapier only | One row per sale, headers named exactly like the register's fields. Never sorted, edited or deleted from |
| `Legacy_Import` | One-time import, then locked | Old spreadsheet rows, cleaned once |
| `Non_Contact_Transactions` | Zapier (filter branch) | Walk-ins, delivery apps, cash sales, tests. Kept for sales totals and never used for outreach |
| `Master_Customers` | Formulas only | One row per real customer (see columns below) |
| `Daily_Call_List` | Formulas only | Today's calls, highest value first, with a short opener |
| `Win_Back` | Formulas only | Reachable customers with no purchase in 365+ days |
| `Birthdays` | Formulas only | Customers with a birthday this month |
| `Dashboard` | Formulas only | Counts for VIPs, win-backs, birthdays and follow-ups due. Sized for a phone screen |
| `Call_Notes` | Staff | Outcome of each call, keyed by Customer ID, so staff notes never sit inside a formula range |

## `Webhook_Intake` columns

Mapped in Zapier left to right. **New fields only ever get added on the far right.** Zapier maps by column position, so inserting or reordering a column silently breaks the feed.

`Received_At` · `Sale ID` · `Sale Date` · `Store` · `Customer Code` · `First Name` · `Last Name` · `Phone` · `Email` · `Total` · `SMS Consent` · `SMS Consent Date`

## `Master_Customers` columns

| Column | How it's filled |
| :--- | :--- |
| Customer ID | Stable ID, assigned once |
| Name, Email, Store | Latest register sale wins. Old spreadsheets only fill gaps |
| Phone (E.164) | Normalized, e.g. `(480) 555-0101` → `+14805550101`. The main match key |
| Last visit | Latest date across register and old spreadsheets |
| Days since | `TODAY() - Last visit` |
| Visits, Total spend | Register sales (deduplicated on Sale ID) plus old spreadsheet history |
| Segment | See rules below |
| Text consent | `Yes` only if the register shows `OPTED_IN` **with** a consent timestamp |
| Birthday | From old spreadsheets or the register profile |
| Next action | See rules below |

Formula columns (`ARRAYFORMULA`, `QUERY`, `UNIQUE`) are locked and never mapped in Zapier. Writing even a blank value into one breaks the whole column.

## Follow-up rules

**Segment** (first match wins):

1. No purchase in 365+ days → **Win-back**
2. Top 20% by total spend → **VIP**
3. One visit, under 45 days ago → **First-time**
4. 45+ days since last visit → **Lapsed**
5. Everything else → **Active**

**Next action:**

| Segment | Opted in to texts | Not opted in |
| :--- | :--- | :--- |
| VIP | Personal thank-you from staff | Personal thank-you from staff |
| First-time (day 7+) | Automatic check-in text | Staff call |
| Lapsed / Win-back | Automatic check-in text | Staff call |
| No usable phone | n/a | Email or in-store consent ask |
| Active | Nothing due | Nothing due |

Caller ID is separate from all of this. Loading names into the phone system so staff see who's calling is operational, and it never counts as permission to text.

## Try the logic

[`scripts/clean_customers.py`](scripts/clean_customers.py) runs the same cleaning and rules on the fake files in [`sample-data/`](sample-data/), and writes the results to [`sample-data/output/`](sample-data/output/).

[← Back to the case study](README.md)
