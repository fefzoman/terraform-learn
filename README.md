# Terraform Fieldnotes

Open [index.html](index.html#tf01) in a browser. From the repository root:

```sh
python3 labs/lab.py tf01
```

Bring Git, Bash, Python 3.10+, GNU Make and **Terraform 1.17.3**. Node
18+ checks the browser script; the course itself needs no server or Node.
HashiCorp's [Terraform installation instructions](https://developer.hashicorp.com/terraform/install)
cover supported platforms. Match the pinned version; do not use cloud credentials.

- **Study:** [course overview](index.html), [study order](index.html#weeks),
  [implementation and acceptance ledger](plan.md).
- **Offline:** `make verify` builds/checks the static site, checks the
  fixtures and runs the built-in-resource and simulation labs.
- **Opt-in:** `make integration` may initialize pinned AWS and local provider
  plugins from the Terraform Registry, then runs native AWS mocks and real
  plans against disposable local files. No AWS API calls or remote applies.
  CI reports this in **provider-integration**, separate from **offline**.
- **Author:** edit chapter fragments and run `make build`. Keep stable IDs.

Run all lab commands from this checkout root. The runner prints every lab's
temporary directory and deletes only that directory on exit. The exercises use
synthetic data, no production backend, and no inherited Terraform CLI flags or
provider credentials. Capture only sanitized observations. Do not run the provider
fixtures with ordinary `apply`, credentials, or a shared backend.

The course remembers progress when browser storage permits. Use **Progress
backup** on the overview to download JSON. To restore, open the backup in a
text editor and paste its contents into **Backup JSON**, then choose **Replace
progress from JSON**. This replaces the current tracker, not any lab files.
Use **Study route** to change Contents, Previous, Next and Resume. The
Intensive route follows weeks 5, 7 and 8 and omits TF17 without changing its
bookmark or progress. Route preference is stored separately from backups.

For the integrated assessment, collect the TF06 contract evidence, TF14 negative
diagnostics, TF12 moved-only and clean plans, TF16 reviewed change summary
(not its raw plan), and TF18 recovery record. Keep
mock results labeled simulated. The course tests no real AWS authorization,
remote backend or live delivery.

Optional browser smoke: with Node 22+ and a local Chromium or Chrome,
`CHROME_BIN=/absolute/path/to/chrome node tests/browser-smoke.cjs`.
