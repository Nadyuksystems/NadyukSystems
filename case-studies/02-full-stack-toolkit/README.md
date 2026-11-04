# Case study 02: The toolkit behind a full-stack build

**What:** an in-house software project I've been building since June 2026
**Status:** private and still in development. It isn't a client project and it hasn't launched, so I'm not naming it or showing it.
**What I can show:** the tools, the safety practices and the how-tos. They're the same ones I use to solve problems for businesses.

> **Read this first.** This page is not a product announcement and it's not a pitch for software I sell. Nadyuk Systems solves problems for businesses with whatever tool fits. This build is where I learned, tested and hardened a bigger toolkit, on my own time and my own risk, before using any of it on a client's business.

---

## By the numbers (June 23 to November 4, 2026)

| | |
| :--- | :--- |
| Changes committed | **1,233** |
| Reviewed and merged pull requests | **365** |
| Tracked database changes (migrations) | **33** |
| Automated test files | **222**, including **25** end-to-end tests that click through the app in a real browser |
| Companion public website | **95** commits, live forms, payments wiring, privacy pages |

## The toolkit

| Area | Tools | What it's for in a business |
| :--- | :--- | :--- |
| Web apps and sites | Next.js, React, TypeScript, Tailwind CSS | Customer portals, booking pages, internal dashboards, fast mobile-friendly sites |
| Database and logins | Supabase (Postgres), row-level security, server-side auth | Customer records, member areas, staff logins where each person sees only what they should |
| Payments | Stripe Checkout and webhooks | Deposits, invoices, online orders, confirmed on the server before anything is marked paid |
| Hosting and deploys | Vercel, Cloudflare | Sites and apps that go live from a reviewed change, with instant rollback |
| Monitoring | Sentry | Get told when something breaks, before a customer calls about it |
| Testing | Node test runner, Testing Library, Playwright | Every change is checked automatically before it can go live |
| Spam and abuse protection | Cloudflare Turnstile, rate limiting, same-origin checks | Contact and sign-up forms that don't fill up with bots |
| Privacy | Consent records, deletion requests, encryption for sensitive fields, opt-out analytics | Respecting customers' data and staying ready for privacy questions |
| Documents | Python, PyMuPDF | Turning long PDFs (manuals, price lists, policies) into clean, searchable text |
| AI features | AI SDK gateway, evaluation scripts | AI-powered features checked against a test set before they ship |
| Mobile | Swift, SwiftUI | Native iPhone app prototypes |
| Automation (from case study 01) | Zapier, n8n, Google Sheets and Apps Script, Quo, Twilio | Connecting the tools a business already has |

---

## How-tos

These are the practices behind the numbers. Each one maps to a problem a business actually has.

### 1. Keep a website form from filling up with spam

- A bot check (Cloudflare Turnstile) runs on every submission, and the live site refuses posts if the check isn't configured.
- Rate limits stop one visitor from submitting the same form over and over.
- The form only accepts posts from the site itself, not from scripts elsewhere.
- The website gets a public, insert-only key. It can add a new entry but can't read, change or delete anything.

**Business version:** a contact, quote or booking request form that lands in a spreadsheet or database, without the junk.

### 2. Make sure each customer sees only their own records

- The database itself enforces who can see which rows (row-level security). It doesn't rely on the website remembering to filter.
- Powerful server keys never get sent to the browser. A check runs with the tests and fails if any browser-side code tries to import one.
- Database permissions are tightened in tracked changes, and access that isn't needed gets revoked.

**Business version:** a client portal, a member area or staff logins where nobody can peek at someone else's information.

### 3. Never break what's already live

- The live version can only change through a reviewed pull request. A check on my own machine blocks anyone, including me, from pushing straight to it.
- Every pull request runs the automated tests before it can be merged.
- End-to-end tests open the app in a real browser and click through the important paths the way a person would.
- Deploys happen automatically from the reviewed version, and a bad deploy rolls back in one click.

**Business version:** updates to your site or system that don't take it down on a Saturday morning.

### 4. Change the database with a paper trail

- Every change to the database structure is a numbered, saved script (33 so far), so it can be reviewed, repeated and traced back.
- Records that fail a check are set aside for review instead of being lost.
- Before a cleanup, the problem is measured on the real data first, and the cleanup keeps a record of what it removed.

**Business version:** your customer list or order history never gets quietly scrambled by an update.

### 5. Know when something breaks

- Error monitoring (Sentry) reports crashes and failed requests with enough detail to fix them.
- Pages handle errors gracefully instead of showing a blank screen.

**Business version:** I hear about the broken booking link before your customers do.

### 6. Treat customer data like it matters

- Consent is recorded with a date, not assumed.
- People can ask for their data to be erased, and the system is built to handle it.
- Sensitive fields can be encrypted so they're unreadable even to someone browsing the database.
- Website analytics respect an opt-out, and no advertising pixels are added unless the owner deliberately turns them on.

**Business version:** the same opt-in-first approach as case study 01, carried into websites and apps.

### 7. Take payments without trusting the browser

- Checkout runs through Stripe, and the order is only marked paid when Stripe confirms it directly to the server (a webhook), not because a page said "thank you."

**Business version:** deposits and online orders that can't be faked by someone editing a web page.

### 8. Turn big PDFs into something usable

- A small pipeline converts PDFs to clean text, splits them into sections and builds a short index, so the right page can be found fast.

**Business version:** making a 200-page manual, a supplier price list or an employee handbook searchable.

### 9. Use AI with checks, not on faith

- AI-powered features run through one gateway, so the model behind them can be swapped or limited in one place.
- An evaluation script tests the AI's output against a fixed set of examples before changes ship.

**Business version:** if a business wants AI in the mix (sorting inquiries, drafting replies for staff to approve), it gets tested like any other feature. It backs up the team and doesn't replace anyone.

### 10. Build with AI tools, with a paper trail

I build with AI-assisted coding tools, and I run them under rules:

- One written rulebook that every tool must follow.
- A task has to be claimed before any work starts, so two tools never edit the same area at once.
- Code can't be pushed without a new work log entry saying what was done, so the next session never starts blind.
- Every change goes through review and tests like anyone else's.

**Business version:** faster builds without "it just appeared and nobody knows why." You get the speed of modern tools with the accountability of a person who signs the agreement.

---

## What this means for your business

Most businesses I work with need a quick win first: missed calls answered, bookings and reminders, follow-ups that happen on their own. That's still where I start. When a problem needs more, like a customer portal, a custom dashboard, a secure intake form, online payments, a mobile prototype or a website that holds up, this is the toolkit behind it, already tested on a real build.

See [how I price and work](../../PRICING.md), or [get in touch](../../README.md#contact).

---

*No product name, screenshots, code or data from the private project are published here.*

[← Back to Nadyuk Systems](../../README.md)
