# Decision log

| Decision | Reason | Tradeoff |
| --- | --- | --- |
| Determine access from observed grants first. Score it against policy separately. | Enforcing the ideal matrix during replay would hide the initial mistake. | The fixture has to describe both actual grants and intended audiences. |
| Filter source IDs before reading text and building citations. | Q5 should retain D06 when D04 is unavailable. | Fixed mappings cannot test search, inference or free-form prompts. |
| Remove a single grant from a copy. | Finance still has G04. Removing all D04 grants breaks two answers. | The simulation does not address nested groups or propagation delays. |
| Ship a self-contained static viewer. | The same evidence can be replayed offline without a service. | All example data is inspectable. Only fictional records belong here. |
| Keep a hand-written key and a standard-library acceptance check. | A mistaken rule cannot silently regenerate its own expected answers. | Intentional changes require separate review of the policy, key and report. |
| Separate the access review from the question count. | One role and document pair can affect multiple answers, or none of the fixed prompts. | Reviewers must read both the matrix and the answer evidence. |
| Rebuild the grant sets during rollback and retest. | Comparing every citation and path catches changes that a matching count can miss. | These checks demonstrate reversibility only in memory. |

## Optional wording

The default run has no language model, network client or model credentials. A test can pass a trusted local callable as `answer(..., rephrase=callback)`. The adapter receives one sentence at a time, after access filtering, only when an approved alternate exists. Only an exact reviewed alternative for that sentence is accepted. Exceptions, blank text, new numbers and other unapproved output fall back to the original fact. The adapter cannot choose sources or change citations.

Only the two mixed-question facts have alternatives. The tests use local functions to exercise the contract. They make no claim about an actual model.

## Consultation boundaries

Use the same access matrix and rollback results for the report and consultation. A question set can miss a readable document. Check every role and document pair, including items never requested. Show remaining mismatches and recovery failures to the responsible reviewer.

Keep discussion progress in memory. The owner and next step are proposals for the fictional exercise. No click, clean access run or CSV row constitutes evidence of a live deployment. Keep source links in the reference notes so replay and CI never need online access.
