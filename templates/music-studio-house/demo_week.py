"""Drive the same offline studio routines with fictional events only."""

import json
from studio_demo import ROOT, Studio, re_enrollment


def load_settings():
    return json.loads((ROOT / "studio.json").read_text(encoding="utf-8"))


def returning_fixtures():
    slots = [
        {"ref": "OPEN-SAT", "date": "2026-12-05", "window": "Saturday AM",
         "owner_offered": True, "filled": False},
        {"ref": "OPEN-TUE", "date": "2026-12-08", "window": "Tuesday PM",
         "owner_offered": True, "filled": False},
        {"ref": "BUSY-A", "date": "2026-12-05", "window": "Saturday AM",
         "owner_offered": True, "filled": True},
        {"ref": "NOT-OFFERED", "date": "2026-12-05", "window": "Saturday AM",
         "owner_offered": False, "filled": False},
    ]
    defaults = dict(opted_out=False, contact_eligible=True, is_minor=True,
                    route="guardian", reconnect_on="2026-12-01")
    former = [defaults | row for row in [
        {"ref": "FORMER-A", "preferred_window": "Saturday AM"},
        {"ref": "FORMER-B", "preferred_window": "Tuesday PM", "is_minor": False, "route": "adult"},
        {"ref": "FORMER-OPTOUT", "preferred_window": "Saturday AM", "opted_out": True},
        {"ref": "FORMER-NOGUARDIAN", "preferred_window": "Tuesday PM", "route": "adult"},
        {"ref": "FORMER-UNKNOWN", "preferred_window": None},
        {"ref": "FORMER-FUTURE", "preferred_window": "Tuesday PM", "reconnect_on": "2027-01-01"},
    ]]
    return slots, former


def demo():
    settings = load_settings()
    studio = Studio(settings, {
        "LEARNER-A": {"remaining": 3, "balance_due": 2800, "due_date": "2026-12-10"},
        "LEARNER-B": {"remaining": 1, "balance_due": 0, "due_date": None},
    })
    studio.assign("owner", "LESSON-1", "LEARNER-A", "2026-12-03T16:00:00+08:00")
    studio.assign("owner", "LESSON-2", "LEARNER-B", "2026-12-03T17:00:00+08:00")
    drafts = studio.draft_slots("2026-12-02T15:00:00+08:00")
    studio.request_change("LESSON-1", "2026-12-04T16:00:00+08:00")
    pending = studio.weekly_view()
    studio.approve_change("owner", "LESSON-1")
    studio.payment("owner", "PAY-DEMO-1", "LEARNER-A", 1000)
    studio.payment("owner", "PAY-DEMO-1", "LEARNER-A", 1000)
    studio.finish("owner", "LESSON-1", "taught")
    studio.finish("owner", "LESSON-1", "taught")
    studio.finish("owner", "LESSON-2", "no_show")
    studio.record_note("owner", "LESSON-1", covered="steady pulse",
                       practice="four bars slowly", resume="check left-hand entry")
    studio.flag_followup("owner", "LEARNER-B", "ask whether another time would help")
    slots, former = returning_fixtures()
    return {
        "studio": settings["studio"], "assigned_slot_drafts": drafts,
        "before_owner_resolves_change": pending, "weekly_view": studio.weekly_view(),
        "next_lesson_context": studio.last_note("LEARNER-A"),
        "re_enrollment_review": re_enrollment(settings["reenrollment"], day="2026-12-03",
                                             offered_slots=slots, former=former),
        "nothing_sent_or_charged": True,
    }


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
