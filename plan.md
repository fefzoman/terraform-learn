# Implementation and acceptance ledger

Baseline: senior data/platform engineer; no Terraform assumed. `CURRICULUM.md` is unchanged and generates all navigation. The intensive path omits TF17. In the learner pass, TF01 establishes intent/observations and an instance address; TF02–04 establish the execution phases, provider ownership and stable keys; TF05 establishes prerequisites and unknowns before TF06 introduces module outputs. TF07 formalizes state ownership before backend, isolation and recovery work. TF12 and TF18 reuse the same address and ID: a successful move is not a restored physical object.

The first slice was TF01: a no-op plan, rejected duplicate and repaired file, plus desktop and mobile smoke. Re-reviewed all 18 chapter fragments in dependency order with their runnable fixtures and transfer answers. TF01, TF05 and TF09 use figures for observation boundaries, graph fan-out/join and module interfaces; TF02, TF10 and TF12 use comparison tables. Other transitions are traced with real plan/test output and worked states rather than extra diagrams.

| ID | Prerequisites | Evidence | Status | Next action |
|---|---|---|---|---|
| TF01 | CLI, Git | No-op despite rejected duplicate; repaired bytes | Accepted: local | Start here |
| TF02 | TF01 | invalid ref → create → no-op | Accepted: local | Learner lab |
| TF03 | TF02 | pinned local provider; failed read → local create plan | Accepted: local | Learner lab |
| TF04 | TF03 | duplicate key → two stable addresses | Accepted: local | Learner lab |
| TF05 | TF02, TF04 | DOT diamond, unknown, cycle → four records | Accepted: local | Learner lab |
| TF06 | TF04–05 | wrong prefix rejected; native test passes | Accepted: local | Learner lab |
| TF07 | TF04–06 | key rename proposes delete/create | Accepted: local | Learner lab |
| TF08 | TF07 | real local lock denied writer B; cancel → no-op | Accepted: local | Learner lab |
| TF09 | TF05–08 | AWS mock wrong interface → pass | Accepted: mock | Learner lab |
| TF10 | TF08–09 | two distinct IDs; wrong input sees DEV update only | Accepted: local | Learner lab |
| TF11 | TF07 | replace order, destroy guard, overlap order | Accepted: local | Learner lab |
| TF12 | TF06–07, TF11 | unsafe baseline → moved-only → preserved ID; separate import | Accepted: local | Learner lab |
| TF13 | TF03, TF08, TF11 | real local-file drift, refresh and repair | Accepted: local | Learner lab |
| TF14 | TF06, TF09 | prefix + single action mutations fail; corrected mocks pass | Accepted: mock | Learner lab |
| TF15 | TF08–10 | redaction vs plan/state/log exposure | Accepted: local | Learner lab |
| TF16 | TF11–15 | modified and stale artifact refused; replay total 55 | Accepted: local | Learner lab |
| TF17 | TF09–10 | swapped alias fails mock identity check | Accepted: mock | Learner lab |
| TF18 | TF08, TF12–13, TF16 | empty state → hypothetical create; restored ID and no-op | Accepted: local | Learner lab |

## Final verification

- `make build` and `make verify`: generated page reproducible; local links/fragments, coverage, navigation and assets; Python fixture checks, Node backup validation, HCL formatting and 13 offline Terraform labs. The changed replay fixture failed independently with exit 1 as expected.
- `make integration`: 5 opt-in labs, with HashiCorp local 2.5.3 and AWS 5.100.0. The local provider really read and repaired disposable files. AWS schema/mock runs verified composition, separate prefix and action failures, and alias routing; no AWS API, live authorization, remote backend, EKS, PostgreSQL, or monitoring service was exercised.
- HTML composition validators: 24 objects, 3 inline SVG diagrams. Chrome browser runner: 274 checks at 1440 and 390 px including navigation and focus targets, both themes, resume and backup restore/rejection/export. Checked the downloaded JSON and verified a direct figure fragment in layout. Inspected the three diagrams with final styles at both widths in both themes. This is not an assistive-technology audit; storage access denial was not browser-fault-injected.
- Tested on macOS arm64 with Terraform 1.17.3, Python 3.13.18 and Node 22.24.0. Hosted CI was authored, not triggered.

References: Linux `ca536db`, C course (local checkout `C-lern`) `551fb65`, Kubernetes `e65ac7f`; point-of-use local anchors and pinned GitHub source lines were matched to those revisions. SRE shell/progress at `27dae5b` informed the workbook navigation and backups. No sibling content or assets are required at runtime. There are no unresolved required sibling links.

Next learner action: open `index.html#tf01` and run `python3 labs/lab.py tf01`. Finish with the [integrated assessment](index.html#assessment).
