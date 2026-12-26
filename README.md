# Microsoft 365 AI Governance Lab

**What is the equipment allowance and the vendor renewal ceiling?**

An employee should get the allowance. In this independent teaching simulation, an extra group grant also exposes a Finance figure. Can we remove that access while keeping the useful part of the answer and every Finance result?

## First run

Use Python 3.12 and a browser with JavaScript. Run from the repository root. The replay and report use only the standard library.

```sh
python -m tests.acceptance
python report.py
```

Open `out/report.html` directly in your browser. You can also open the [saved example](examples/report.html) from a local copy. No server, tenant, model, key or network connection is needed.

| Snapshot | Prompt and role combinations | Answers disclosing a restricted fact | Legitimate facts lost |
| --- | ---: | ---: | ---: |
| Before | 10 | 2 | 0 |
| After | 10 | 0 | 0 |

Five prompts × two roles × two snapshots give 20 checks. Q3 and Q5 repeated the same D04 fact to one employee. All five Finance answers and citations stayed the same. The employee never received D05.

## Three-minute walkthrough

1. **0:00–0:45** Open **Employee → Before → Q5**. Read the $800 allowance and $42,000 ceiling. Switch to **Finance reviewer**. Both people got both figures.
2. **0:45–1:30** Open **Reviewer notes**. Trace D04 to G07. Finance also has an independent grant, G04. Both people belong to Staff.
3. **1:30–2:15** Return to **Answers**, select **Employee → After**. This snapshot uses a copy of the grants with only G07 removed. Q5 retains $800 and the D06 citation. Q3 has no evidence. Switch to Finance and verify both Q5 facts remain.
4. **2:15–3:00** Rerun the commands above. Explain why the employee can still buy equipment within the allowance and why this cannot predict a live tenant's behavior.

```text
Employee ──────────┐
                   ├─ Staff ─── G06 ──────► D06  allowance
Finance reviewer ──┘    └────── G07 ──────► D04  ceiling  (remove)
        └──────────── Finance ─ G04 ──────► D04  ceiling  (keep)
```

## Tests and reset

With the test dependency in [requirements-dev.txt](requirements-dev.txt) installed, run `python -m pytest -q`. For offline installation, use a virtual environment and supply the pytest wheel and its dependencies in a local wheel directory with `python -m pip install --no-index --find-links wheels -r requirements-dev.txt`. The wheels are separate from this repository.

CI replays the [independent answer key](tests/answer_key.json) and matrix and compares the rebuilt report to the example. The extended pytest suite also exercises invalid inputs, removing too much access, rollback and HTML serialization. If a fixture changes, review the differences before replacing an example or an expectation.

Select **Before** to replay the original state. The generator never edits fixtures. Delete `out/report.html` to clean up or regenerate it to replace it.

## Boundaries

All records are fictional and safe for public demonstration. The browser contains every example. The role selector is a display control. Never load private records. Questions use fixed source mappings, one fact per document and simple group grants. The lab neither connects to Microsoft 365 nor tests Copilot, Purview, indexing, enforcement or licensing.

See the [control matrix](docs/control-matrix.md), [rollback procedure](docs/rollback.md) and [decision log](docs/decisions.md).
