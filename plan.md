# Upgrade and acceptance ledger

Baseline inspected at `60cb97d`; no reset, commit or hosted deployment. The reader is generated from the curriculum and chapter fragments. Full order retains TF17; Intensive follows weeks 5, 7 and 8 using the excerpts, experiment, stop and reusable evidence marked in each lesson.

| ID | Mechanism | Authored path | Changed case | Evidence | Verification |
|---|---|---|---|---|---|
| TF01 | Intent, binding, observation | `chapters/tf01.html`, `labs/lab.py`, delivery fixture | Duplicate and correct-but-stale opportunity | No-op, rejected bytes, repaired bytes, version 1 exchange | Local + offline contract |
| TF02 | Init, schema, refresh and write boundary | `chapters/tf02.html`, `labs/lab.py` | Missing reference before planning | Validation error, create, state only after apply, no-op | Local |
| TF03 | Provider lock and data-read timing | `chapters/tf03.html`, `labs/lab.py` | Missing file versus unknown filename | Read error versus deferred read, valid bytes and no-op | Real local provider |
| TF04 | Null, unknown, types and keys | `chapters/tf04.html`, `labs/tf04/` | Normalized duplicate | Collision diagnostic and two stable addresses | Local |
| TF05 | Expression edges and explicit ordering | `chapters/tf05.html`, `labs/tf05/` | Back edge; broad dependency diagnosis | DOT edges, unknown input, cycle, no-op after repair | Local |
| TF06 | Input and public output contract | `chapters/tf06.html`, `labs/tf06/` | Invalid source/prefix combination | Validation and native contract test | Local |
| TF07 | Address versus ID; positional shift | `chapters/tf07.html`, `labs/lab.py` | Rename key; remove middle Stock | Delete/create vs keyed deletion, restored no-op | Local |
| TF08 | Locking versus recoverable history | `chapters/tf08.html`, `labs/lab.py` | Writer B races A’s approval | B denied, A cancels, state bytes unchanged | Local lock; S3 design only |
| TF09 | Private storage and composed interfaces | `chapters/tf09.html`, `labs/tf09/` | Observer points at another bucket | Mismatch, distinct scoped Get/Put, privacy | AWS schema + mocks |
| TF10 | Root, inputs, state and privilege | `chapters/tf10.html`, `labs/tf10/` | PROD input in DEV state | DEV-only update proposal, PROD bytes unchanged | Local; credentials design only |
| TF11 | Cause and order of replacement | `chapters/tf11.html`, `labs/lab.py` | Trigger changes; uniqueness/quota counterexample | Replace path, destroy guard and overlap order | Local plan; no AWS API |
| TF12 | Binding move and import | `chapters/tf12.html`, `labs/tf12/` | Unsafe refactor then moved; separate adoption | Changed address, stable ID; import plus update | Local synthetic ID |
| TF13 | Drift versus operator intent | `chapters/tf13.html`, `labs/lab.py` | External file changed with state untouched | Stale no-op, refreshed deletion view, repair and byte check | Real local provider |
| TF14 | Negative controls and mock boundary | `chapters/tf14.html`, `labs/tf09/tests/`, CI | Invalid prefix; wildcard writer action | Independent exit-1 diagnostics and separate green repairs | AWS mocks; hosted job unrun |
| TF15 | Redaction versus persisted content | `chapters/tf15.html`, `labs/tf15/` | JSON capture of dummy | Text redacted; plan JSON, state and log hold dummy | Local |
| TF16 | Explicit plan review and approval receipt | `chapters/tf16.html`, `labs/tf16/`, `labs/lab.py` | Tamper, wrong target, stale baseline, second-resource change | Rejections, fresh decision, no-op and safe handoff; replay total 55 | Local |
| TF17 | Explicit provider aliases | `chapters/tf17.html`, `labs/tf17/` | Route workload to platform account | Incorrect pair rejected; corrected mapping passes | AWS mocks; optional |
| TF18 | Lineage, serial and isolated restore | `chapters/tf18.html`, `labs/lab.py` | Foreign lineage, earlier revision, empty restore root | Rejections, known ID, moved address, no-op and intact source | Local; no original backend writes |

The four unseen diagnoses are in TF05, TF10, TF14 and TF18. Each asks for a discriminating check, a justified decision and independent verification; the key is hidden. The TF16 handoff excludes raw state and plan data.

## Verification and boundaries

- `make build` and `make verify` with Terraform 1.17.3: 13 offline labs, Python contract/fixture/link checks, Node progress/route tests, Terraform formatting, generated reader and SQLite replay.
- `make integration`: five labs, pinned local 2.5.3 and AWS 5.100.0. TF03/TF13 operate on real disposable files. TF09/TF14/TF17 use AWS schema and mocks, not authorization or real deployments. TF14’s invalid prefix and widened policy each fail for their own diagnostic; restoring each control passes.
- Workflow YAML and the separate job commands checked locally; neither hosted job was run. Registry downloads are separate from any cloud operation; no cloud access or credentials were used in the labs.
- Chrome file-reader smoke passed at 1440 and 390 px: keyboard activation and route-control focus, themes, contents, older backup import, persisted route and Resume after reload, optional bookmark and both Next routes. The headless test changes the native select value programmatically after checking keyboard reachability; it is not a screen-reader audit.
- The installed AWS, CI/CD and distributed-systems lesson fragments match exact case. The local C course is installed as `C-lern`, not `c-learn`: lesson 29’s `record-contract` ID was checked in the installed source, and the authored link targets the standard clone name. Inline material is sufficient for all four handoffs.
- The labs do not verify real AWS authorization, S3 remote lock/version behavior, EKS, a database or live delivery. The recovery objects are built-in records stored in local state, not restored external resources.

Next learner action: open `index.html#tf01` and run `python3 labs/lab.py tf01` from the checkout.
