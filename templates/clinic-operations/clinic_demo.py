"""Offline administrative demonstration; fictional inputs only, no external I/O."""

import argparse
from copy import deepcopy
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


class Refused(ValueError):
    pass


def load_profile(name):
    if name not in {"solo", "network"}:
        raise Refused("unknown profile")
    return json.loads((ROOT / "profiles" / (name + ".json")).read_text(encoding="utf-8"))


class Desk:
    def __init__(self, profile):
        self.profile = profile
        self.queue = {}
        self.stock = dict(profile["opening_stock"])
        self.receipts = []

    def permit(self, flow, role, action):
        if flow not in self.profile["enabled"]:
            raise Refused("workflow disabled")
        if action not in self.profile["roles"].get(role, []):
            raise Refused("staff role not authorized for this step")

    def record(self, row, state, action):
        row["state"] = state
        self.receipts.append({"reference": row["reference"], "state": state, "action": action})

    def insert(self, reference, flow, fields):
        old = self.queue.get(reference)
        if old:
            if old["flow"] != flow or any(old.get(k) != v for k, v in fields.items()):
                raise Refused("reference conflicts with an existing intake")
            return old, False
        row = {"reference": reference, "flow": flow, "owner": self.profile["owners"][flow], **fields}
        self.queue[reference] = row
        return row, True

    def row_in(self, reference, flow, state):
        row = self.queue.get(reference)
        if not row or (row["flow"], row["state"]) != (flow, state):
            raise Refused("invalid workflow transition")
        return row

    def request(self, reference, role, site, service):
        self.permit("appointments", role, "appointment.intake")
        site_config = self.profile["sites"].get(site, {})
        if service not in site_config.get("services", []):
            raise Refused("site or service not configured")
        row, new = self.insert(reference, "appointments", {
            "site": site, "service": service, "posted_hours": site_config["hours"],
        })
        if new:
            self.record(row, "pending_staff_confirmation", "request_recorded")

    def review(self, reference, role):
        self.permit("appointments", role, "appointment.review")
        row = self.row_in(reference, "appointments", "pending_staff_confirmation")
        self.record(row, "staff_reviewed_demo_only", "simulated_review_no_booking")

    def propose(self, reference, role, source, destination, quantity):
        self.permit("transfers", role, "transfer.propose")
        if source == destination or source not in self.stock or destination not in self.stock:
            raise Refused("transfer sites not configured")
        if type(quantity) is not int or quantity <= 0:
            raise Refused("invalid stock quantity")
        row, new = self.insert(reference, "transfers", {
            "source": source, "destination": destination, "quantity": quantity,
        })
        if new:
            self.record(row, "pending_dispatch", "transfer_proposed")

    def dispatch(self, reference, role):
        self.permit("transfers", role, "transfer.dispatch")
        row = self.row_in(reference, "transfers", "pending_dispatch")
        if self.stock[row["source"]] < row["quantity"]:
            raise Refused("insufficient stock at source")
        self.stock[row["source"]] -= row["quantity"]
        self.record(row, "in_transit", "staff_confirmed_dispatch")

    def receive(self, reference, role, quantity):
        self.permit("transfers", role, "transfer.receive")
        row = self.row_in(reference, "transfers", "in_transit")
        if type(quantity) is not int or quantity < 0:
            raise Refused("invalid observed count")
        row["observed_quantity"] = quantity
        if quantity != row["quantity"]:
            self.record(row, "held_discrepancy", "count_mismatch_not_posted")
            return
        self.stock[row["destination"]] += quantity
        self.record(row, "reconciled", "staff_confirmed_receipt")

    def resolve_by_recount(self, reference, role, quantity):
        self.permit("transfers", role, "transfer.resolve")
        row = self.row_in(reference, "transfers", "held_discrepancy")
        if type(quantity) is not int or quantity != row["quantity"]:
            raise Refused("unresolved difference; retain in hold for staff")
        self.stock[row["destination"]] += quantity
        self.record(row, "reconciled", "pharmacist_recount_confirmed")

    def snapshot(self):
        return deepcopy({
            "clinic": self.profile["clinic"],
            "queue": list(self.queue.values()),
            "on_hand": self.stock,
            "in_transit_or_held": sum(r["quantity"] for r in self.queue.values()
                                      if r["state"] in {"in_transit", "held_discrepancy"}),
            "receipts": self.receipts,
        })


def demo(name):
    profile = load_profile(name)
    desk = Desk(profile)
    home = profile["home_site"]
    desk.request("REQ-DEMO-1", "front_desk", home, "consultation-request")
    desk.request("REQ-DEMO-1", "front_desk", home, "consultation-request")
    desk.request("REQ-DEMO-2", "front_desk", home, "consultation-request")
    desk.review("REQ-DEMO-2", "scheduler")
    if "transfers" in profile["enabled"]:
        satellite = profile["satellite_site"]
        for key, dispatched, observed in (("XFER-DEMO-1", 12, 12), ("XFER-DEMO-2", 10, 8)):
            desk.propose(key, "stock_sender", home, satellite, dispatched)
            desk.dispatch(key, "stock_sender")
            desk.receive(key, "stock_receiver", observed)
    return desk.snapshot()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("solo", "network"), required=True)
    args = parser.parse_args()
    print(json.dumps(demo(args.profile), indent=2))
