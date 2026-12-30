# Infrastructure as Code

**terraform-learn · Month 2 · 18 modules · Target depth 5/5**

Build reusable modules and change a deployed design without accidentally replacing stateful resources.

**Prerequisites** · Git, command-line tooling and basic infrastructure concepts. Use a disposable local working directory.

**Tools** · Terraform CLI, HCL, built-in tests, mock providers, Git and a CI runner.

Follow module order for the complete course. The reader's Intensive route sorts by scheduled week while keeping prerequisite order within each week. A plus sign marks further study.

| ID | Week | Topic | Practical outcome |
|---|---|---|---|
| TF01 | 5 | Desired state | Describe the differences between declared, recorded and actual infrastructure. |
| TF02 | 5 | Execution model | Trace init, validate, plan and apply using disposable local resources. |
| TF03 | 5 | Providers, resources and data sources | Pin versions, inspect the lock file and distinguish reads from managed objects. |
| TF04 | 5 | HCL | Use types, expressions, functions, comprehensions and stable for_each keys. |
| TF05 | 5 | Dependency graph | Draw implicit dependencies and inspect ordering, unknown values and cycles. |
| TF06 | 5 | Module contracts | Validate typed inputs, expose useful outputs and test a rejected input. |
| TF07 | 5 | State and identity | Map resource addresses to objects and predict the impact of renaming a key. |
| TF08 | 7 | Remote state and locking | Design a versioned backend and rehearse concurrent-writer handling in an isolated environment. |
| TF09 | 7 | Module composition | Compose networking, IAM, S3, EKS, PostgreSQL and monitoring interfaces. Implement the storage and identity slice first. |
| TF10 | 7 | Environment isolation | Separate DEV and PROD inputs, state ownership and credentials. |
| TF11 | 7 | Lifecycle and replacement | Inspect a replacement plan and explain when lifecycle settings help or hide risk. |
| TF12 | 7 | Import and refactoring | Move an address without recreation. Compare import, moved blocks and a replacement. |
| TF13 | 7 | Drift | Introduce a controlled discrepancy and choose whether to reconcile configuration or actual state. |
| TF14 | 7 | Tests and mocks | Catch an invalid prefix and an overly broad synthetic permission with separate assertions. |
| TF15 | 8 | Secrets and access | Inspect exposure through outputs, plans, logs and state using dummy values only. |
| TF16 | 8 | CI/CD integration | Review a saved plan, gate approval and bind application of the plan to its reviewed inputs. |
| TF17 | + | Multi-account infrastructure | Separate provider aliases, assumed roles and state boundaries. |
| TF18 | 8 | State recovery | Recover a disposable state copy and verify the next plan against known resource identities. |

## Integrated lab

Build a local module, test the private storage contract with mocks, then move one resource into a child module. Rehearse recovery using a separate copy.

**Pass criteria** · Submit a clean plan after the move, two failing negative cases, passing corrected tests, the dependency diagram and a state recovery record. State which AWS behavior remains untested.

## Intensive blocks

- **Week 5 — ID and graph:** TF01–TF07. Reuse the TF01 seed through the TF02 execution trace and the TF04 address/key evidence in TF07. Carry the distinction between graph order and readiness to the first diagnosis.
- **Week 7 — owned changes:** TF08–TF14. Reuse TF09's storage fixture for TF14, TF03's file fixture for TF13, and TF12's moved address for the recovery design. Carry the lock, replacement and mock evidence; do not rerun the labs just to transcribe them.
- **Week 8 — safe operations:** TF15, TF16, TF18. Use the TF15 exposure test to choose TF16's sanitized handoff, then reuse TF08's writer freeze and TF12's moved ID in recovery. Finish the integrated assessment; TF17 is a full optional drill.
