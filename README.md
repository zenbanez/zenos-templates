# ZenOS Templates

**Community & starter templates for building real software inside your own ZenOS House.**

[`zenbanez/zenos`](https://github.com/zenbanez/zenos) stays a clean constitutional seed. **`zenos-templates`** is where domain kits, starter systems, and steward-contributed workflows live — so anyone can adopt a workflow into their own private House or contribute templates back without mutating the core seed.

---

## Ecosystem Map

| Repo | Role |
|---|---|
| [`zenbanez/zenos`](https://github.com/zenbanez/zenos) | Clean constitutional House seed (Git, Markdown, `AGENTS.md`, CI guards) |
| **`zenbanez/zenos-templates`** | Reusable starter templates (operations, CRM, accounting, websites, local DBs) |
| [`zenbanez/warrants`](https://github.com/zenbanez/warrants) | Warrants `v0.3` protocol spec, JSON Schema & validator |

---

## Included Templates (`v0.1`)

| Template | Focus | Seed Base | Notes |
|---|---|---|---|
| [quote-desk](templates/quote-desk/README.md) | Estimator-approved RFQ intake → drawing match → quotation | [`zenbanez/zenos`](https://github.com/zenbanez/zenos) | Structured cabling example; offline workflow + practice fixtures |
| [clinic-operations](templates/clinic-operations/README.md) | Staff handoffs, appointment triage & stock reconciliation | [`zenbanez/zenos`](https://github.com/zenbanez/zenos) | Solo + multi-site JSON profiles; stdlib Python + unit tests |
| [music-studio-house](templates/music-studio-house/README.md) | Lesson credits, balances, owner follow-ups & notes | [`zenbanez/zenos`](https://github.com/zenbanez/zenos) | Config-driven routine (`studio.json`); stdlib Python + unit tests |
| [_skeleton](templates/_skeleton/README.md) | Minimal starter scaffold for contributing a new template | [`zenbanez/zenos`](https://github.com/zenbanez/zenos) | Copy this folder to propose a new CRM, ledger, site, or ops kit |

*Ideas for next community templates:* local-first CRM, plain-text accounting ledger, static business website + CMS pipeline, SQLite/local encrypted data vault, local-LLM agent harness setup.

---

## How to Adopt a Template Safely

1. Start your own private House from [`zenbanez/zenos`](https://github.com/zenbanez/zenos) (use **Use this template** or `gh repo create my-house --template zenbanez/zenos --private --clone`).
2. Read the template's `README.md`, workflow docs, and test files **before** copying into your House (`capability is not consent`).
3. Create an intent + bounded delegation in your own House (`AGENTS.md`), substitute local IDs/config, and keep all real business records inside your own private House — never pushed back upstream.
4. **License vs. production boundary:** All code, workflows, and documentation here are licensed under Apache-2.0; using Apache-2.0 files in a private House does not substitute for your own steward sign-off, privacy/security review, and human approval before connecting live data or outbound channels.

## Verify All Templates Locally

```bash
python tests/verify_templates.py
```

Runs structural conformance checks, disclosure/secret scans across every file, and unit suites for Python templates (stdlib only).

## Licensing & Contributing

- **All code, workflows & docs:** Apache License 2.0 ([LICENSE](LICENSE)) and [NOTICE](NOTICE) (note: `"ZenOS"` and `"Ugnayan"` trademarks are reserved per `NOTICE`).
- See [CONTRIBUTING.md](CONTRIBUTING.md) for the conformance checklist and DCO (`Signed-off-by:`) submission steps.
