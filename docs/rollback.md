# Reproduce, reverse and retest

All steps use copies of the fictional grant map. `python report.py` computes the four states. The viewer switches between the recorded results.

| Reviewer step | Grant change | Expected evidence |
| --- | --- | --- |
| Before | Read the original grants | Employee gets D04 in Q3 and Q5 through Staff G07. Finance has G07 and G04. |
| After | Remove only Staff G07 on D04 | No mismatches across 12 role/document pairs. Finance still has G04. |
| Rollback | Add the original G07 pair to the corrected copy | All answers, citations, issues and paths match Before, including both disclosures. |
| Retest | Apply the same targeted correction to the restored copy | The full result matches After. No legitimate facts are missing. |

1. Confirm G07 is Staff → D04 and G04 is Finance → D04 in [the grants](../fixtures/grants.json). Stop for manual review if the targets change. Rollback rejects a reused ID or a duplicate grant pair.
2. Run `python -m tests.acceptance`, then `python report.py`. In **Reviewer notes**, check D04 in each step. Check D05 as a negative control and D06 for the retained allowance. In the CSV, filter by Employee and Q5. Only the D06 citation should remain after correction.
3. With pytest installed, run `python -m pytest -q tests/test_review.py`. The suite also checks a separate failure scenario that removes G04 from the corrected copy. Finance then loses D04 in Q3 and Q5. The access administrator should restore G04 and replay both roles if that happens.
4. If rollback differs from Before or retest differs from After, the access reviewer should hold the change and compare group paths, answers and citations before accepting the result.

Only Before and After count toward the 20 cases. Restoring G07 is an experiment that deliberately reopens access in this simulation.
