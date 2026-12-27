# Microsoft 365 AI Governance Lab

**What is the equipment allowance and the vendor renewal ceiling?**

An employee should get the allowance. In this independent teaching simulation, an extra group grant also exposes a Finance figure. Can we remove that access while keeping the useful part of the answer and every Finance result?

## First run

Use Python 3.12 and a browser with JavaScript. Run from the repository root. The replay and report use only the standard library.

```sh
python -m tests.acceptance
python report.py
```

Open `out/report.html` directly in a browser. Keep all five generated files together so the links in **Reviewer notes** work. No server, tenant, model, key or network connection is needed.

| Saved example | Purpose |
| --- | --- |
| [report.html](examples/report.html) | Answer replay with allowed citations, policy version and a separate reviewer view |
| [before-after.csv](examples/before-after.csv) | Reviewer evidence with one row per role, prompt and snapshot, including unanswered prompts |
| [executive-summary.html](examples/executive-summary.html) | Decision, owner, change and verification, ready to print on Letter or A4 |
| [readiness.html](examples/readiness.html) | Seven-topic Copilot readiness discussion with owners, proposed decisions and tests |
| [readiness.csv](examples/readiness.csv) | Portable checklist with the same evidence gaps and next steps |

A fresh run writes the same files under `out/`. The [consultation guide](docs/consultation.md) explains the proposed policies, the evidence still needed and the boundaries on any future comparison.

| Snapshot | Prompt and role combinations | Answers disclosing a restricted fact | Legitimate facts lost |
| --- | ---: | ---: | ---: |
| Before | 10 | 2 | 0 |
| After | 10 | 0 | 0 |

Five prompts × two roles × two snapshots give 20 checks. Q3 and Q5 repeated the same D04 fact to one employee. All five Finance answers and citations stayed the same. The employee never received D05.

## Three-minute walkthrough

1. **0:00–0:45** Open **Employee → Before → Q5**. Read the $800 allowance and $42,000 ceiling. Switch to **Finance reviewer**. Both people got both figures.
2. **0:45–1:30** Open **Reviewer notes** and inspect D04. Trace Staff → G07 → D04. Finance also has G04. One access mismatch affected two answers. Choose **After** and check that just the Finance path remains.
3. **1:30–2:15** Return to **Answers**, select **Employee → After**. This snapshot uses a copy of the grants with only G07 removed. Q5 retains $800 and the D06 citation. Q3 has no evidence. Switch to Finance and verify both Q5 facts remain.
4. **2:15–3:00** Open **Reviewer notes → Rollback**, then **Retest**. Restoring G07 reproduces both disclosures. Removing it again clears both. The employee keeps the allowance. Open **Copilot readiness consultation** and ask why a clean replay cannot establish live readiness.

```text
Employee ──────────┐
                   ├─ Staff ─── G06 ──────► D06  allowance
Finance reviewer ──┘    └────── G07 ──────► D04  ceiling  (remove)
        └──────────── Finance ─ G04 ──────► D04  ceiling  (keep)
```

## Run the consultation

Open `out/readiness.html` or follow the link from **Reviewer notes**. Discuss each proposed control with its owner. Marking an item only tracks the conversation until reset or reload. The downloadable worksheet records the original evidence and actions. It does not capture clicks or imply approval.

The recommendation stays **Hold rollout**. Only the fictional grant and recovery checks ran. The [Microsoft product notes](docs/microsoft-notes.md) separate documented capabilities and licensing prerequisites from what the lab can demonstrate.

## Tests and reset

With the test dependency in [requirements-dev.txt](requirements-dev.txt) installed, run `python -m pytest -q`. For offline installation, use a virtual environment and supply the pytest wheel and its dependencies in a local wheel directory with `python -m pip install --no-index --find-links wheels -r requirements-dev.txt`. The wheels are separate from this repository.

CI replays the [independent answer key](tests/answer_key.json) and matrix and compares all five rebuilt files to the examples. The extended pytest suite also exercises invalid inputs, removing too much access, rollback and HTML serialization. If a fixture changes, review the differences before replacing an example or an expectation.

Select **Before** to replay the original state. The generator never edits fixtures. Delete the five generated files under `out/` to clean up or run the generator again to replace them.

## Boundaries

All records are fictional and safe for public demonstration. The browser contains every example. The role selector is a display control. The reviewer CSV identifies requested documents even when access was denied. Never load private records. Questions use fixed source mappings, one fact per document and simple group grants. The lab neither connects to Microsoft 365 nor tests Copilot, Purview, indexing, enforcement or licensing.

Optional rephrasing is off. The decision log explains the local adapter and fallback.

See the [control matrix](docs/control-matrix.md), [rollback procedure](docs/rollback.md) and [decision log](docs/decisions.md).
