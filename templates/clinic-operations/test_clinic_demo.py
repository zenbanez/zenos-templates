from datetime import datetime, timezone
import unittest

from clinic_demo import Desk, Refused, demo, load_profile
from emr_stub import Refused as AdapterRefused, SyntheticAdapter


class OperationsTests(unittest.TestCase):
    def test_same_entry_point_two_profiles(self):
        solo, network = demo("solo"), demo("network")
        for result in (solo, network):
            appointments = [r for r in result["queue"] if r["flow"] == "appointments"]
            self.assertEqual(len(appointments), 2)
            self.assertEqual(appointments[0]["owner"], "scheduler")
            self.assertEqual(appointments[0]["state"], "pending_staff_confirmation")
            self.assertEqual(appointments[1]["state"], "staff_reviewed_demo_only")
        self.assertEqual(solo["on_hand"], {})
        self.assertEqual(network["on_hand"], {"hub": 78, "satellite": 32})
        self.assertEqual(network["in_transit_or_held"], 10)
        self.assertEqual(network["queue"][-2]["state"], "reconciled")
        self.assertEqual(network["queue"][-1]["state"], "held_discrepancy")
        self.assertEqual(network["queue"][-1]["owner"], "pharmacist")
        self.assertEqual(network["queue"][-1]["observed_quantity"], 8)

    def test_disabled_transfer_and_non_reviewer_refused(self):
        desk = Desk(load_profile("solo"))
        with self.assertRaises(Refused):
            desk.propose("X", "stock_sender", "office", "other", 3)
        desk.request("A", "front_desk", "office", "consultation-request")
        with self.assertRaises(Refused):
            desk.review("A", "front_desk")
        self.assertEqual(desk.snapshot()["queue"][0]["state"], "pending_staff_confirmation")

    def test_mismatch_is_held_and_staff_recount_is_single_posting(self):
        desk = Desk(load_profile("network"))
        desk.propose("X", "stock_sender", "hub", "satellite", 10)
        desk.dispatch("X", "stock_sender")
        with self.assertRaises(Refused):
            desk.dispatch("X", "stock_sender")
        desk.receive("X", "stock_receiver", 8)
        with self.assertRaises(Refused):
            desk.resolve_by_recount("X", "stock_receiver", 10)
        with self.assertRaises(Refused):
            desk.resolve_by_recount("X", "pharmacist", 8)
        self.assertEqual(desk.snapshot()["on_hand"], {"hub": 90, "satellite": 20})
        desk.resolve_by_recount("X", "pharmacist", 10)
        with self.assertRaises(Refused):
            desk.resolve_by_recount("X", "pharmacist", 10)
        self.assertEqual(desk.snapshot()["on_hand"], {"hub": 90, "satellite": 30})

    def test_conflicting_replay_does_not_mutate_queue(self):
        desk = Desk(load_profile("network"))
        desk.request("A", "front_desk", "hub", "consultation-request")
        prior = desk.snapshot()
        with self.assertRaises(Refused):
            desk.request("A", "front_desk", "satellite", "consultation-request")
        self.assertEqual(desk.snapshot(), prior)


class MachineryTests(unittest.TestCase):
    def setUp(self):
        self.adapter = SyntheticAdapter()
        self.request = dict(grant_id="g-demo", operation="appointment_status",
                            role="scheduler", site="hub", task_ref="TASK-DEMO-A",
                            now=datetime(2026, 12, 1, 8, tzinfo=timezone.utc))

    def test_projection_omits_identity_and_task_reference(self):
        answer = self.adapter.call(**self.request)
        self.assertEqual(answer, {"status": "staff_review_pending", "receipt": "demo-receipt-01"})
        self.assertEqual(self.adapter._clinic_output[answer["receipt"]]["local_label"],
                         "Fictional person A")

    def test_out_of_scope_does_not_generate_output(self):
        for change in (
            {"operation": "export_record"}, {"role": "front_desk"},
            {"site": "satellite"}, {"task_ref": "TASK-DEMO-B"},
            {"grant_id": "unknown"}, {"now": datetime(2026, 12, 1, 9, tzinfo=timezone.utc)},
        ):
            with self.subTest(change=change), self.assertRaises(AdapterRefused):
                self.adapter.call(**(self.request | change))
        self.assertEqual(self.adapter._clinic_output, {})


if __name__ == "__main__":
    unittest.main()
