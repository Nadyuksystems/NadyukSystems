# Case study 01: Customer follow-up at a local CBD shop

**Business:** two-location CBD shop, Phoenix area (kept anonymous; now closing)
**When:** summer 2026
**Type:** connected workflow (register → spreadsheet → texts and call lists)
**Tools:** Lightspeed POS · Zapier · Google Sheets · Quo (business phone and texting)

> **Read this first.** I did this work for my employer, not as a paying client of Nadyuk Systems. The system ran for about two and a half months while the shop was operating. Then the brand withdrew from Arizona and the owner began closing the store, before there was enough run time to measure sales uplift, retention or return on investment. The numbers below describe historical data preparation and analysis, not revenue recovered by the automation. What I can share is what the owner told me, below.

---

## The problem

The shop was watching repeat business slip. By the owner's estimate, the share of customers coming back had dropped from about 65% to about 43%. Follow-up was inconsistent. Customer info was spread across the register, years of old spreadsheets and staff memory, so nobody knew who to call or when.

## What I built

```mermaid
flowchart LR
    A[Lightspeed POS<br/>both stores] -->|every sale| B[Zapier]
    B --> C[(Google Sheet<br/>master customer list)]
    D[Old spreadsheets<br/>and exports] -->|one-time merge| C
    C --> E[Check-in texts via Quo<br/>opted-in customers only]
    C --> F[Daily call list<br/>for staff]
    C --> G[Owner dashboard<br/>on a phone]
    C -->|names and numbers| H[Caller ID in Quo<br/>for staff]
```

![Master customer list, sample data only](images/master-customer-list-sample.png)
*The master customer list, shown with fake sample customers. No real customer information.*

- **One master customer list** the owner owns, with both stores and the old history merged, de-duplicated and cleaned up.
- **An automatic feed** from the register through Zapier, so new sales update the list without anyone typing.
- **A daily call list** for staff, highest-value customers first, with a short opener.
- **Caller ID in Quo**: customer names loaded into the shop's phone system, so staff see who's calling before they pick up.
- **Automatic check-in texts via Quo**, sent only to customers who opted in.
- **An owner dashboard** showing VIPs, win-back targets, birthdays and follow-ups due, viewable from a phone.

## Historical data preparation and analysis

- **9,604** clean customer records built from 9,707 raw register rows across 10 exports.
- **8,450** past customers recovered from old manual spreadsheets, with 400 bad phone numbers flagged.
- The **top 20%** of buyers drove **59%** of sales in the analysis period, which gave the shop a clear VIP list to protect.
- **5,323** reachable customers had not bought in that analysis year, which became a ready-made win-back list.
- **2,138** birthdays on file for a birthday offer. Military and first-responder customers spent about 2x the average customer.
- Follow-up timing the staff already trusted: first-time buyers get a check-in around day 7, and lapsed customers come up around day 45.
- **Consent first.** Almost no customers had opted in to texts. The workflow restricts texts to recorded opt-ins and gives staff a call list for everyone else. This case study does not claim an independent carrier-compliance audit.

## What I learned (and now build into every job)

These came from things breaking during the build. They're now standard on every register + spreadsheet + automation job I do:

1. **Keep raw intake and staff views in separate tabs.** The automation writes to an append-only tab nobody touches. Staff work from tabs built off it. Sorting or editing a tab that an automation writes to is how data quietly gets corrupted.
2. **Never map automation fields into formula columns.** Writing even an empty value into an `ARRAYFORMULA` column breaks the whole column with no error. Formula columns stay unmapped and locked.
3. **Never reorder or delete columns once an automation is live.** Zapier and n8n map columns by position. New fields go on the far right only.
4. **Filter fake customers at the gate.** Registers create thousands of placeholder rows (walk-ins, delivery apps, cash sales, tests). They get stopped at step one so they never reach the list or trigger outreach.
5. **Deduplicate on phone first, email second,** both normalized before matching (`(602) 555-0199` → `+16025550199`). When old spreadsheets meet live register data, live contact details win and historical visits and spend add up.
6. **Caller ID is not marketing consent.** Showing staff who's calling is operational. Marketing texts need a documented, timestamped opt-in. For a CBD or hemp business that line matters even more: care and account notices only, no health claims.
7. **Debug from the raw payload, not the spreadsheet.** When a row doubles up, read the automation's execution log for two runs in a row and check for a double event or a retry, instead of guessing from the sheet.

## What the owner said

The owner's feedback wasn't about a sales number. It was about peace of mind. With the system running, he knew his stores were being tracked and followed up on even when he wasn't there, including the time he spent out with his son. Just knowing something was covering for him mattered.

He has since referred me to other businesses and brands, in his neighborhood, across the Valley and remotely.

## See how it works

You don't have to take my word for any of the above. This folder has a working rebuild of the logic, run only on made-up data:

| File | What it shows |
| :--- | :--- |
| [`sheet-blueprint.md`](sheet-blueprint.md) | Every tab, column and follow-up rule in the sheet, and which ones automations are allowed to touch |
| [`sample-data/`](sample-data/) | A fake register export and a fake old spreadsheet, messy on purpose: walk-ins, delivery orders, a test sale, a double-fired sale, five phone formats, a bad number, and a "consent" with no timestamp |
| [`scripts/clean_customers.py`](scripts/clean_customers.py) | Cleans, merges and segments those files into one list with a next action for every customer. Python standard library only |
| [`sample-data/output/`](sample-data/output/) | What the script produces, so you can see the result without running it |

```bash
cd scripts
python clean_customers.py
python -m unittest test_clean_customers.py
```

```
As of 2026-08-11
  register rows in ........ 26
  double-fired sales ...... 1 dropped
  placeholder rows ........ 5 moved to non_contact_transactions.csv
  legacy rows in .......... 8 (4 matched an existing customer)
  phones needing review ... 1
  clean customers out ..... 16
```

## What happened next

The system ran for about two and a half months. Then the brand withdrew from Arizona and the owner began closing the store. The cleaned customer list stayed in an account he controls, but automation couldn't prevent the closure, and the system didn't run long enough to measure sales, retention or profit changes.

**The demonstrated result: a working customer-management and follow-up process on an owner-controlled list, an owner who trusted it enough to step away from the store, and referrals across the Valley.**

## What I changed because of it

Running out of time to measure was the one gap in this job, so I closed it. Every project now starts with a baseline (missed calls, bookings, no-shows, repeat visits) and runs as a 4 to 6 week pilot with tracked results before any ongoing care plan. That's how I'm measuring on the projects I'm doing now.

## Why I'm sharing it

This job is why Nadyuk Systems exists. I solved a real problem for a real local business, saw what it meant to the owner, and turned it into a service. I'm not selling a course or a template. This is the actual work, limits included, so you can judge it for yourself.

## What this means for your business

I build systems that help staff keep up with customer follow-up, on accounts the business owns, so you can step away and know things are still handled. Scope and timing depend on your existing tools, access, customer consent and approvals. [Get in touch](../../README.md#contact) to talk through what's slipping through the cracks.

---

*No customer data, store name or screenshots of real records are published here.*

[← Back to Nadyuk Systems](../../README.md)
