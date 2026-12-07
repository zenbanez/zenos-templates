---
id: tpl-clinic-operations-workflows
type: workspace-note
status: draft
version: 1
steward: "{{STEWARD_ID}}"
created: 2026-12-01
updated: 2026-12-01
supersedes: null
---

# Staff workflows and demo guide

## Appointment request and handoff

The front desk records a fictional reference, configured site and service.
Replaying an identical reference does not add another item. A conflicting
replay is held for a person rather than overwritten. The scheduler owns
`pending_staff_confirmation`. A simulated scheduler review changes the
status to `staff_reviewed_demo_only`; no appointment or notification is made.
In a later real system, only authorized staff would confirm availability
in the approved scheduling system, outside this kit.

## Transfer and reconciliation

| Step | Staff role | What changes |
|---|---|---|
| Propose | Designated stock sender | A referenced transfer appears as pending. No stock changes yet. |
| Confirm dispatch | Authorized hub sender | Confirmed quantity leaves source on-hand and becomes in transit. |
| Confirm receipt | Authorized satellite receiver | A matching count posts to destination once. |
| Resolve difference | Pharmacist or locally designated equivalent | A mismatch stays held and does not post to destination. An authorized matching recount can resolve it; other corrections remain manual and documented. |

The demo starts with 100 units at the hub and 20 at the satellite. The
first shipment reconciles at 12. The second sends 10 but reports 8;
it stays held, with the pharmacist as owner. The dashboard shows 78 and 32
on hand and 10 dispatched units still unreconciled. The observed count is
not silently made the ledger count. True loss, partial acceptance, returns
and stock adjustments are deliberately outside this fixture.

## Steward walkthrough

- Run the solo profile: show the pending request and staff-reviewed example.
  Try to start a transfer in the test suite; the disabled workflow refuses.
- Run the network profile without changing code: show the same appointment
  queue then the reconciled transfer and the held exception.
- Have the steward explain who owns each next step and where an unresolved
  entry goes. Confirm that no detail from a clinical conversation, patient
  record, test result, prescription, or dispensing instruction enters Git.
  The sample has no medical advice, triage, or dispensing workflow.
- Run the tests for wrong role, duplicate, mismatched count, and optional
  machinery refusals. Record the exact seed and kit revision; collect
  independent steward observations before considering live data.
