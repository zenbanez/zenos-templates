# Quote Desk v0.2 — Starter Kit

Manual RFQ intake through estimator review. No connectors, background
automation, or send path.

**Target seed:** [`zenbanez/zenos`](https://github.com/zenbanez/zenos)
(`main` clean seed; pin the exact commit hash you adopt, or use **Use this
template** / `gh repo create my-house --template zenbanez/zenos --private --clone`).
Do not copy identities, warrants, or operational records from another House.

1. From a clean House seeded from [`zenbanez/zenos`](https://github.com/zenbanez/zenos),
   follow [ONBOARDING.md](https://github.com/zenbanez/zenos/blob/main/ONBOARDING.md).
   The local steward establishes local intent, workspace, participants,
   authors, and bounded delegation.
2. Review and copy this kit into the local workspace. Establish who can
   register RFQs, confirm drawing matches, and approve quotations. Use one
   intake writer initially. Replace `{{STEWARD_ID}}` with the local
   steward's ID, and assign locally unique record IDs if needed. Verify the
   private repo and merge controls.
3. Start an empty [register](rfq-register.md). Confirm restricted storage for
   drawings, messages, contact details, rates, and quotes. Only safe locators
   go in Git. Approving an intake item does not broaden access.
4. Run the [workflow](workflow.md), [synthetic exercise](practice/inputs.md),
   and [steward handover](handover.md) before considering real records.

Optional later: a steward can manually bring an authorized Pulse receipt or
mailbox receipt into step 1. An unattended connector needs its own scope,
persistent replay tracking, permission checks, and failure recovery.

## License vs. Adoption Boundary

All kit materials are reusable under the repository's **Apache-2.0** license
([LICENSE](../../LICENSE), [NOTICE](../../NOTICE)). All included fixtures are
synthetic and offline-only; deploying with real customer RFQs, pricing, or live
messaging requires the adopting steward's separate operational, privacy, and
security approval.
