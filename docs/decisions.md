# Decision log

| Decision | Reason | Tradeoff |
| --- | --- | --- |
| Determine access from observed grants first. Score it against policy separately. | Enforcing the ideal matrix during replay would hide the initial mistake. | The fixture has to describe both actual grants and intended audiences. |
| Filter source IDs before reading text and building citations. | Q5 should retain D06 when D04 is unavailable. | Fixed mappings cannot test search, inference or free-form prompts. |
| Remove a single grant from a copy. | Finance still has G04. Removing all D04 grants breaks two answers. | The simulation does not address nested groups or propagation delays. |
| Ship a self-contained static viewer. | The same evidence can be replayed offline without a service. | All example data is inspectable. Only fictional records belong here. |
| Keep a hand-written key and a standard-library acceptance check. | A mistaken rule cannot silently regenerate its own expected answers. | Intentional changes require separate review of the policy, key and report. |
