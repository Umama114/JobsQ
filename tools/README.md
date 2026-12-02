# Tools

Helper scripts, not part of the app.

| File | What it does |
|---|---|
| `md-to-pdf.mjs` | Turns a Markdown document into a PDF in the TrunkQ style (needs Chrome or Edge). Usage is in [../docs/README.md](../docs/README.md). The PDFs are in `docs/pdf/` |
| `pdf-heading-pages.py` | Helper for `md-to-pdf.mjs` (the optional clickable index) |
| `email_finder_test.py` | Sends the same people to six email-finder services (Hunter, Skrapp, Datagma, Enrich.so, Tomba, Icypeas) and compares the answers. Dry run by default; a real run spends credits. Details inside the file |
| `compare_drafts.py` | Writes the LinkedIn messages and referral email with the code version and the AI version (OpenRouter) on saved cases and checks both against the same rules. Adding `run` spends a few cents |
