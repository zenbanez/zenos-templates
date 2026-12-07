# Music Studio House v0.1 — Starter Kit

One fictional teaching week answers three separate questions: how many
lessons are left, what payments are due, and who needs the owner's follow-up.
It then brings back the previous lesson's practice note. An optional
re-enrollment review looks only at owner-offered openings and explicit
reconnect preferences, not at the teaching notes or payment balances.

```text
python -B demo_week.py
python -B -m unittest -v
```

Run the commands from this directory with Python 3.10+ and no dependencies.
The simulator resets on each run and uses only the shipped fictional
fixtures. There is no way to send messages, reserve times, charge money
or run in the background. The fixture's role string is not authentication.

## Set up and hand over

1. Create your own private House from the [`zenbanez/zenos`](https://github.com/zenbanez/zenos)
   clean seed (**Use this template** or
   `gh repo create my-house --template zenbanez/zenos --private --clone`) and
   pin the exact commit you adopt.
2. Follow `ONBOARDING.md` with the receiving studio's own steward roles and
   bounded delegation. Copy this kit into the local workspace after review;
   substitute the local `{{STEWARD_ID}}` and unique local note ID where needed.
   Do not import another House's or studio's records.
3. Review `studio.json`: draft lead time, lean months, fill threshold,
   forecast window, shortlist size, and the owner's offer ceiling are
   settings. Review the default lesson policy in the [studio routine](studio-routine.md).
4. Follow the owner-led walkthrough; try switching the optional review off
   or changing the trigger without editing the Python. Treat real lesson notes,
   balances, consent and contact details as restricted school records, not
   future fixture data.

## License vs. Adoption Boundary

All kit materials are reusable under the repository's **Apache-2.0** license
([LICENSE](../../LICENSE), [NOTICE](../../NOTICE)). All included studio records
are synthetic and offline-only; connecting real student data or live messaging
requires the adopting steward's separate privacy, consent, and operational approval.
