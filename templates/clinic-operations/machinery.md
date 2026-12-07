---
id: tpl-clinic-operations-machinery
type: workspace-note
status: draft
version: 1
steward: "{{STEWARD_ID}}"
created: 2026-12-01
updated: 2026-12-01
supersedes: null
---

# Optional clinic-controlled machinery boundary

The base simulator never calls this adapter. The optional offline test
illustrates one allowlisted administrative operation, `appointment_status`.
The agent-side envelope carries an opaque task reference and a grant locator.
The real clinic service, if commissioned, must derive the caller and trusted
time independently, bind authority to the clinic, role, operation, site,
request and expiry, and reject missing or out-of-scope requests before lookup.
Caller-supplied role and time in the stub are controlled test inputs, not an
authentication recipe.

The clinic-controlled side resolves identity and reassembles the local result
inside its authorized system. The agent-side projection gets only the
allowlisted generic status and an opaque receipt. Identity, patient detail,
task-to-patient mapping and reassembled output never go back to the agent or
into Git. A receipt is not permission to read anything. Production scope,
audience, approvals, audit/retention and denial behavior must be verified
before any connection; generic statuses are still subject to access control.

The fixture deliberately refuses wrong scope, site, role, task reference,
unknown grant and expired grant, without generating a local output. It is
an interface example using manufactured values, not a compliance claim,
record-storage implementation, vendor selection, or deployment design.
