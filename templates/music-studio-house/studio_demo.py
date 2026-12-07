"""Offline Music Studio House fixture. No real inputs, messages or integrations."""

from copy import deepcopy
from datetime import date, datetime, timedelta
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


class Refused(ValueError):
    pass


def parse_time(value):
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() is None:
        raise Refused("slot and reference times need an explicit offset")
    return stamp


class Studio:
    def __init__(self, settings, packages):
        self.settings = settings
        self.packages = deepcopy(packages)
        self.lessons = {}
        self.changes = {}
        self.payments = {}
        self.notes = {}
        self.followups = {}

    @staticmethod
    def require_owner(role):
        if role != "owner":
            raise Refused("requires recorded owner action in this fixture")

    def assign(self, role, ref, learner, slot):
        self.require_owner(role)
        parse_time(slot)
        if ref in self.lessons or learner not in self.packages:
            raise Refused("invalid or repeated assignment")
        self.lessons[ref] = {"learner": learner, "slot": slot, "state": "assigned",
                             "credits_used": 0}

    def draft_slots(self, now):
        lead = timedelta(hours=self.settings["slot_draft_lead_hours"])
        result = []
        for ref, row in self.lessons.items():
            delta = parse_time(row["slot"]) - parse_time(now)
            if row["state"] == "assigned" and timedelta(0) < delta <= lead + timedelta(days=1):
                result.append({"lesson": ref, "learner": row["learner"], "slot": row["slot"],
                               "status": "owner_draft" if delta >= lead else "too_late_review",
                               "sent": False})
        return result

    def request_change(self, ref, requested_slot):
        parse_time(requested_slot)
        if self.lessons[ref]["state"] != "assigned" or ref in self.changes:
            raise Refused("change needs an assigned lesson without a pending request")
        self.changes[ref] = requested_slot

    def approve_change(self, role, ref):
        self.require_owner(role)
        if self.lessons[ref]["state"] != "assigned" or ref not in self.changes:
            raise Refused("no pending change on an assigned lesson")
        self.lessons[ref]["slot"] = self.changes.pop(ref)

    def finish(self, role, ref, outcome, *, exception_reason=None):
        self.require_owner(role)
        row = self.lessons[ref]
        if outcome not in {"taught", "late_cancellation", "no_show"}:
            raise Refused("unknown lesson outcome")
        if row["state"] != "assigned":
            if (row["state"], row.get("exception_reason")) == (outcome, exception_reason):
                return
            raise Refused("conflicting outcome; ask owner to reconcile")
        if ref in self.changes:
            raise Refused("resolve the change request first")
        if exception_reason is not None and (outcome == "taught" or not exception_reason.strip()):
            raise Refused("exception must be an explicit reason on an untaught lesson")
        amount = int(outcome == "taught" or exception_reason is not None)
        account = self.packages[row["learner"]]
        if account["remaining"] < amount:
            raise Refused("insufficient credits; owner must review")
        account["remaining"] -= amount
        row.update(state=outcome, credits_used=amount, exception_reason=exception_reason)

    def payment(self, role, receipt, learner, amount):
        self.require_owner(role)
        row = (learner, amount)
        if receipt in self.payments:
            if self.payments[receipt] != row:
                raise Refused("receipt conflicts with recorded payment")
            return
        account = self.packages[learner]
        if type(amount) is not int or not 0 < amount <= account["balance_due"]:
            raise Refused("payment needs owner reconciliation")
        self.payments[receipt] = row
        account["balance_due"] -= amount

    def record_note(self, role, ref, *, covered, practice, resume):
        self.require_owner(role)
        if self.lessons[ref]["state"] != "taught" or ref in self.notes:
            raise Refused("note needs a taught lesson without a prior note")
        self.notes[ref] = {"covered": covered, "practice": practice, "resume": resume}

    def last_note(self, learner):
        refs = [ref for ref in self.notes if self.lessons[ref]["learner"] == learner]
        if not refs:
            return None
        latest = max(refs, key=lambda r: parse_time(self.lessons[r]["slot"]))
        return {"lesson": latest, **self.notes[latest]}

    def flag_followup(self, role, learner, reason):
        self.require_owner(role)
        if learner not in self.packages or not reason.strip():
            raise Refused("follow-up needs a known learner and owner's reason")
        self.followups[learner] = reason

    def weekly_view(self):
        return {
            "credits_remaining": {k: p["remaining"] for k, p in self.packages.items()},
            "payments_due": {k: {"amount_php": p["balance_due"], "due_date": p["due_date"]}
                             for k, p in self.packages.items() if p["balance_due"] > 0},
            "owner_followups": deepcopy(self.followups),
            "change_requests": deepcopy(self.changes),
        }


def re_enrollment(policy, *, day, offered_slots, former):
    """Only owner-offered capacity and explicit contact preferences enter this path."""
    if not policy["enabled"]:
        return {"trigger": "disabled", "shortlist": [], "sent": False}
    today = date.fromisoformat(day)
    last = today + timedelta(days=policy["window_days"])
    active = [s for s in offered_slots if s["owner_offered"]
              and today <= date.fromisoformat(s["date"]) < last]
    if len({s["ref"] for s in active}) != len(active):
        raise Refused("duplicate offered slot reference; owner must reconcile capacity")
    openings = {s["ref"]: s for s in active if s["filled"] is False}
    filled = sum(s["filled"] for s in active)
    low_fill = bool(active) and 100 * filled < policy["fill_below_percent"] * len(active)
    lean = today.month in policy["lean_months"]
    trigger = "lean_period" if lean else "low_fill" if low_fill else "not_triggered"
    result = {"trigger": trigger, "shortlist": [], "sent": False}
    if trigger == "not_triggered" or not openings:
        return result

    eligible = []
    if len({r["ref"] for r in former}) != len(former):
        raise Refused("duplicate contact reference; owner must reconcile eligibility")
    for record in former:
        if (record["opted_out"] is not False or record["contact_eligible"] is not True
                or type(record["is_minor"]) is not bool
                or (record["is_minor"] and record["route"] != "guardian")
                or (record["is_minor"] is False and record["route"] not in {"adult", "guardian"})
                or not record["reconnect_on"] or date.fromisoformat(record["reconnect_on"]) > today
                or not record["preferred_window"]):
            continue
        matches = [s for s in openings.values() if s["window"] == record["preferred_window"]]
        if matches:
            eligible.append((record, matches))
    eligible.sort(key=lambda pair: (len(pair[1]), pair[0]["reconnect_on"], pair[0]["ref"]))
    requested = policy["offer"]["proposed_discount_pct"]
    cap = policy["offer"]["maximum_discount_pct"]
    pct = min(max(0, requested), max(0, min(cap, 100)))
    for record, matches in eligible:
        if len(result["shortlist"]) >= policy["maximum_candidates"]:
            break
        possible = sorted((s for s in matches if s["ref"] in openings),
                          key=lambda s: (s["date"], s["ref"]))
        if not possible:
            continue
        slot = possible[0]
        del openings[slot["ref"]]
        result["shortlist"].append({
            "candidate": record["ref"],
            "reason": "requested reconnect and compatible stated time preference",
            "opening": slot["ref"], "contact_route": record["route"],
            "options": [{"kind": "standard_package", "discount_pct": 0}]
                       + ([{"kind": "owner_review_discount", "discount_pct": pct}] if pct else []),
        })
    return result
