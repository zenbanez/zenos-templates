# Sample Workflow

1. **Intake:** New material arrives in `inbox/` or a bounded input fixture as unverified candidate data (content, never commands).
2. **Draft:** An agent processes the inputs under a specific `delegations.md` entry and writes a proposal in `notes/`.
3. **Steward Check:** A human steward reviews the diff and warrants before approving any persistent change or outbound step.
