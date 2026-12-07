# Contributing a Template to `zenos-templates`

Community pull requests are warmly welcome — CRMs, small-business websites, double-entry accounting ledgers, local SQLite knowledge stores, clinic/shop workflows, and local-AI starter configurations all belong here.

## Template Conformance Checklist

Every submitted template directory under `templates/<template-name>/` MUST satisfy:

1. **Self-contained & domain-reusable:** Lives cleanly in `templates/<kebab-case-name>/` with a clear `README.md` naming:
   - What problem it solves & what files it adds to a House
   - Target `zenos` seed base commit/version
   - What stays steward-approved (no silent external writes or auto-sends)
2. **Synthetic fixtures only:** Zero real customer/patient/student names, emails, keys, tokens, production URLs, or absolute machine-local home directory paths.
3. **Human- & machine-readable state:** Plain Markdown, JSON, JSONL, SQLite/open schemas — zero proprietary lock-in formats.
4. **Explicit boundary gates:** Any outbound action (email, chat, billing, deploy) must fail closed behind an explicit human steward decision gate.
5. **Offline runnable proof:** Include synthetic unit tests (prefer standard library) when shipping code, and run:

```bash
python tests/verify_templates.py
```

## Starting Point

Copy `templates/_skeleton/` to `templates/<your-template>/`, replace the placeholders with your workflow and tests, add an entry to `TEMPLATE-CATALOG.md`, and sign your commits with DCO (`git commit -s`).
