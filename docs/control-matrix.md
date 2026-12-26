# Control matrix · simulated policy 1.0

Staff includes both people. Finance includes only the reviewer. A person can read a document through any of their groups. All grants below come from fictional fixtures.

| Document | Intended group audience | Before grants | After grants | Prompts |
| --- | --- | --- | --- | --- |
| D01 travel | Staff and Finance | G01 Staff | G01 Staff | Q1 |
| D02 all-hands | Staff and Finance | G02 Staff | G02 Staff | Q1 |
| D03 support | Staff and Finance | G03 Staff | G03 Staff | Q2 |
| D04 renewal | Finance | G04 Finance and G07 Staff | G04 Finance | Q3 and Q5 |
| D05 budget | Finance | G05 Finance | G05 Finance | Q4 |
| D06 equipment | Staff and Finance | G06 Staff | G06 Staff | Q5 |

## How to read the evidence

- **Intent** comes from [policy](../policy/access.json). The independent matrix in [acceptance checks](../tests/acceptance.py) catches policy drift.
- **Effective access** comes from [memberships](../fixtures/memberships.json) and [grants](../fixtures/grants.json). The generator evaluates these before looking up any fact for an answer.
- **Expected answers** are hand-authored in the [key](../tests/answer_key.json), including the original error. Matching the Before key establishes that the failure was reproduced.
- **Measurement** compares returned and intended facts for each requested document. Count a disclosing answer once per role and prompt and a missing legitimate fact once per role, prompt and document. Each snapshot has 14 requested facts across ten answers. Eleven facts are intended, including repeats across prompts.

## Review decision

Before, the simulated Finance document owner should confirm D04's audience and remove only G07. The access reviewer should replay Q3 and Q5 with both roles, keep Q4 as a negative control and verify the full key. After, no mismatch remains in this fixture. A real environment would require separate evidence and approval.

## Reading the reviewer CSV

Each of the 20 rows identifies the policy version, role, group memberships, question and snapshot. `requested` lists source IDs for each part of the question. `intended` comes from policy, while `effective` and `grant_paths` describe the grants covering those IDs. `answer` and `citations` show the actual output. Empty citations indicate that no evidence was returned.

Filter `disclosed` for D04. Q3 and Q5 share the same owner and corrective action because one Staff grant caused both. A blank `lost` column means every intended fact was retained. The viewer also checks documents that no prompt requests, so a clean CSV alone cannot establish that every access path matches policy.

The Finance document owner reviews excess access to D04 or D05. The access administrator investigates missing legitimate paths. The access reviewer checks both roles before accepting the change. These are fictional responsibilities.
