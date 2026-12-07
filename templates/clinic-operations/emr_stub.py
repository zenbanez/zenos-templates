"""Optional offline machinery illustration. Not authentication or an EMR."""

from dataclasses import dataclass
from datetime import datetime, timezone


class Refused(ValueError):
    pass


@dataclass(frozen=True)
class Grant:
    operation: str
    role: str
    site: str
    task_ref: str
    expires: datetime


class SyntheticAdapter:
    # All values are manufactured fixtures. These stores represent the
    # clinic side of the boundary; a production adapter must enforce it.
    def __init__(self):
        self._directory = {"TASK-DEMO-A": ("hub", "Fictional person A")}
        self._grants = {"g-demo": Grant("appointment_status", "scheduler", "hub",
                                      "TASK-DEMO-A", datetime(2026, 12, 1, 9, tzinfo=timezone.utc))}
        self._clinic_output = {}
        self._receipt_number = 0

    def call(self, *, grant_id, operation, role, site, task_ref, now):
        grant = self._grants.get(grant_id)
        if (
            not grant or now.tzinfo is None or now >= grant.expires
            or (operation, role, site, task_ref)
            != (grant.operation, grant.role, grant.site, grant.task_ref)
            or operation != "appointment_status"
        ):
            raise Refused("request outside synthetic scope")
        row = self._directory.get(task_ref)
        if not row or row[0] != site:
            raise Refused("request outside synthetic scope")
        self._receipt_number += 1
        receipt = f"demo-receipt-{self._receipt_number:02d}"
        # Simulates internal reassembly; never returned to the agent or printed.
        self._clinic_output[receipt] = {"local_label": row[1], "status": "staff_review_pending"}
        return {"status": "staff_review_pending", "receipt": receipt}
