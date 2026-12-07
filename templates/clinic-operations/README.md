# Clinic Operations v0.1 — Starter Kit

One kit, two fictional clinics. It demonstrates an administrative request,
a staff handoff, and a recorded disposition. The multi-site profile adds
stock transfers; neither profile needs a connection, login, or patient record.

## Run locally

```text
python -B clinic_demo.py --profile solo
python -B clinic_demo.py --profile network
python -B -m unittest -v
```

Run from this folder with Python 3.10+. The simulator is in-memory and
non-interactive. It sends nothing, makes no booking, and does not persist or
process real inputs. Roles and grants are fictional examples, not a real
authentication or clinical control system.

## Set up and hand over

1. Create your own private House from the [`zenbanez/zenos`](https://github.com/zenbanez/zenos)
   clean seed (**Use this template** or
   `gh repo create my-house --template zenbanez/zenos --private --clone`) and
   pin the exact commit you adopt.
2. Follow `ONBOARDING.md` with local identities and a bounded delegation.
   Review and copy this kit to the local workspace. Install nothing; the
   runnable sample uses the Python standard library only. Replace the
   `{{STEWARD_ID}}` placeholders in workspace notes and use local record IDs
   if needed. Never copy another House's people or records.
3. Choose the closest profile and review roles, sites, hours, services, enabled
   workflows and queue ownership. Give any adapted config a local review.
   Public hours are reference information, not appointment availability.
4. Use the [staff workflow and demo guide](workflows.md). Run the same code
   with both profiles and then visit the [optional machinery contract](machinery.md).

## License vs. Adoption Boundary

All kit materials are reusable under the repository's **Apache-2.0** license
([LICENSE](../../LICENSE), [NOTICE](../../NOTICE)). No real clinic data or
deployment is included; live connectors, vendor selection, HIPAA/privacy/security
review, and clinical operations each require the adopting steward's separate
approval.
