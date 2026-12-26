# Reproduce, reverse and retest

The teaching correction runs entirely in memory. No external change takes place.

1. Confirm G07 is exactly Staff → D04 and G04 is Finance → D04 in [the grants](../fixtures/grants.json). Stop if the targets differ.
2. Run `python report.py`. The generator retains the original grant map and computes a second one with G07 omitted. Review the D04 paths and compare Q5 for both roles.
3. Run `python -m tests.acceptance`. The corrected result must have zero disclosures, zero legitimate facts lost and unchanged Finance answers. If Finance loses Q3 or part of Q5, check for a missing G04.
4. Select **Before** for the original snapshot. To exercise an actual reconstruction, run `python -m pytest -q tests/test_lab.py -k restore` with pytest installed. The test adds the G07 pair back to a corrected copy, compares every answer and issue with Before, then verifies that dropping G04 instead of keeping it would lose two Finance facts.

Restoring G07 deliberately reproduces the two disclosures. Only use this rollback with the fictional data.
