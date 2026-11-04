"""Run with:  python -m unittest test_clean_customers.py   (from this folder)"""

import unittest
from datetime import date

from clean_customers import (Customer, is_placeholder, normalize_email, normalize_phone,
                             segment_and_action)


class PhoneAndEmail(unittest.TestCase):
    def test_formats_collapse_to_one_number(self):
        for raw in ["(480) 555-0101", "480.555.0101", "+1 480 555 0101", "4805550101", "1-480-555-0101"]:
            self.assertEqual(normalize_phone(raw), "+14805550101", raw)

    def test_unfixable_phones_are_flagged(self):
        for raw in ["555-0115", "", "123", "(080) 555-0101"]:
            self.assertIsNone(normalize_phone(raw), raw)

    def test_email_lowercased_and_checked(self):
        self.assertEqual(normalize_email(" Sample.A@Example.com "), "sample.a@example.com")
        self.assertIsNone(normalize_email("not-an-email"))


class Placeholders(unittest.TestCase):
    def test_fake_customers_are_caught(self):
        for code in ["WALKIN", "DoorDash", "UberEats", "Cash Sale", "TEST"]:
            self.assertTrue(is_placeholder({"Customer Code": code}), code)
        self.assertFalse(is_placeholder({"Customer Code": "C-0001"}))


class FollowUpRules(unittest.TestCase):
    AS_OF = date(2026, 8, 11)

    def action_for(self, **kw):
        filler = [Customer(name=f"filler {i}", phone=f"+1480555{i:04d}", spend=1000 + i,
                           visits=5, last_visit=self.AS_OF) for i in range(4)]
        target = Customer(name="target", **kw)
        rows = segment_and_action(filler + [target], self.AS_OF)
        return next(r for r in rows if r["name"] == "target")

    def test_no_consent_means_no_text(self):
        r = self.action_for(phone="+14805550199", visits=4, spend=50, last_visit=date(2026, 6, 1))
        self.assertEqual(r["segment"], "Lapsed")
        self.assertEqual(r["next_action"], "Staff call")

    def test_one_time_buyer_past_day_45_is_lapsed(self):
        r = self.action_for(phone="+14805550199", visits=1, spend=20, last_visit=date(2026, 6, 18))
        self.assertEqual(r["segment"], "Lapsed")

    def test_recorded_opt_in_gets_auto_text(self):
        r = self.action_for(phone="+14805550199", visits=4, spend=50, last_visit=date(2026, 6, 1),
                            text_consent=True, consent_date="2026-05-01T10:00:00")
        self.assertEqual(r["next_action"], "Auto check-in text")

    def test_first_timer_waits_until_day_7(self):
        r = self.action_for(phone="+14805550199", visits=1, spend=20, last_visit=date(2026, 8, 8))
        self.assertEqual(r["segment"], "First-time")
        self.assertTrue(r["next_action"].startswith("Wait"))

    def test_no_phone_goes_to_consent_ask(self):
        r = self.action_for(email="x@example.com", visits=3, spend=40, last_visit=date(2025, 1, 1))
        self.assertEqual(r["segment"], "Win-back")
        self.assertEqual(r["next_action"], "Email / in-store consent ask")


if __name__ == "__main__":
    unittest.main()
