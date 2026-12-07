import unittest

from demo_week import demo, load_settings, returning_fixtures
from studio_demo import Refused, Studio, re_enrollment


class StudioTests(unittest.TestCase):
    def test_week_keeps_balances_and_notes_separate(self):
        data = demo()
        before, after = data["before_owner_resolves_change"], data["weekly_view"]
        self.assertEqual(before["credits_remaining"], {"LEARNER-A": 3, "LEARNER-B": 1})
        self.assertEqual(len(before["change_requests"]), 1)
        self.assertEqual(after["credits_remaining"], {"LEARNER-A": 2, "LEARNER-B": 1})
        self.assertEqual(after["payments_due"]["LEARNER-A"],
                         {"amount_php": 1800, "due_date": "2026-12-10"})
        self.assertNotIn("LEARNER-B", after["payments_due"])
        self.assertEqual(len(after["owner_followups"]), 1)
        self.assertEqual(data["next_lesson_context"]["resume"], "check left-hand entry")
        self.assertTrue(data["nothing_sent_or_charged"])
        for draft in data["assigned_slot_drafts"]:
            self.assertEqual(draft["status"], "owner_draft")
            self.assertFalse(draft["sent"])

    def test_late_cancellation_default_and_explicit_exception(self):
        studio = Studio(load_settings(), {"A": {"remaining": 3, "balance_due": 0, "due_date": None}})
        for ref in ("L1", "L2"):
            studio.assign("owner", ref, "A", "2026-12-06T10:00:00+08:00")
        studio.finish("owner", "L1", "late_cancellation")
        self.assertEqual(studio.weekly_view()["credits_remaining"]["A"], 3)
        with self.assertRaises(Refused):
            studio.finish("assistant", "L2", "no_show", exception_reason="owner judgment")
        with self.assertRaises(Refused):
            studio.finish("owner", "L2", "no_show", exception_reason=" ")
        studio.finish("owner", "L2", "no_show", exception_reason="fixture owner exception")
        studio.finish("owner", "L2", "no_show", exception_reason="fixture owner exception")
        self.assertEqual(studio.weekly_view()["credits_remaining"]["A"], 2)
        with self.assertRaises(Refused):
            studio.finish("owner", "L2", "taught")

    def test_late_slot_is_not_a_timely_draft(self):
        studio = Studio(load_settings(), {"A": {"remaining": 1}})
        studio.assign("owner", "L", "A", "2026-12-05T10:00:00+08:00")
        self.assertEqual(studio.draft_slots("2026-12-04T11:00:00+08:00")[0]["status"],
                         "too_late_review")
        self.assertEqual(studio.draft_slots("2026-12-04T10:00:00+08:00")[0]["status"],
                         "owner_draft")


class ReEnrollmentTests(unittest.TestCase):
    def test_capacity_optouts_unknowns_and_guardian_only(self):
        data = demo()["re_enrollment_review"]
        self.assertEqual(data["trigger"], "lean_period")
        self.assertFalse(data["sent"])
        self.assertEqual({r["candidate"] for r in data["shortlist"]}, {"FORMER-A", "FORMER-B"})
        self.assertEqual({r["opening"] for r in data["shortlist"]}, {"OPEN-SAT", "OPEN-TUE"})
        self.assertEqual(next(r for r in data["shortlist"] if r["candidate"] == "FORMER-A")
                         ["contact_route"], "guardian")
        self.assertNotIn("practice", str(data))

    def test_config_only_low_fill_disable_and_offer_cap(self):
        policy = load_settings()["reenrollment"]
        slots, former = returning_fixtures()
        policy.update(lean_months=[], offer={"proposed_discount_pct": 30, "maximum_discount_pct": 8})
        result = re_enrollment(policy, day="2026-12-03", offered_slots=slots, former=former)
        self.assertEqual(result["trigger"], "low_fill")
        self.assertEqual([o["discount_pct"] for o in result["shortlist"][0]["options"]], [0, 8])
        policy["fill_below_percent"] = 20
        self.assertEqual(re_enrollment(policy, day="2026-12-03", offered_slots=slots, former=former)
                         ["shortlist"], [])
        policy["enabled"] = False
        self.assertEqual(re_enrollment(policy, day="2026-12-03", offered_slots=slots, former=former)
                         ["trigger"], "disabled")


if __name__ == "__main__":
    unittest.main()
