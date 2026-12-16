# ASSN1 — Security Verification Record

**Name:** …  
**Admin No.:** …  
**LU-Group:** IT2128-0_  
**Assigned variation:** …

## How to use this record

Use the supplied automated tests throughout development and design, execute and evaluate your own additional verification cases. Follow the setup guidance in the project-root `README.md`. Refer to `tests/README.md` for how to run and use the supplied tests and what they verify. Do not change the supplied tests or their protected support files.

Refer to Lab 3.1, Part E — Verify and explain, for practice in designing verification cases. Manual verification is fully acceptable; writing your own automated tests is optional. Choose cases that provide meaningful evidence of the requirements, not simply a large number of tests. There is no fixed minimum number of cases.

Record actual results, including failures, blocked cases and cases not executed. Reference evidence such as relevant record identifiers, observed responses, persisted state, test output or repository-relative evidence files. Screenshots are useful when they add evidence but are not required for every case. Use synthetic data only; do not include secrets or generated keys.

## A — Initial supplied-test results

Before changing the application, run the supplied suites using the README instructions. The expected combined starting result is **17 passed, 6 failed, no execution errors**. A failed test indicates an unmet expectation; an error indicates a problem with test setup or execution.

**Date / code version or commit message:** …

| Supplied test file | Passed | Failed | Errors | Observations |
| --- | --- | --- | --- | --- |
| `tests/test_baseline.py` | | | | |
| `tests/test_representative.py` | | | | |
| `tests/test_variant_baseline.py` | | | | |
| `tests/test_variant_representative.py` | | | | |
| **Total** | | | | |

**Interpretation:** What do the initial results tell you? Relate significant failures to the relevant requirements. Identify unexpected results or setup issues and your next actions. …

## B — Subsequent and final supplied-test results

Record significant changes in test results and the final results. You do not need to record every run. When you run only selected tests, identify the selection so the results can be interpreted correctly.

### Significant run (repeat as needed)

**Date / versioned milestone or other commit message:** …

**Test selection and results (passed / failed / errors):** …

**Interpretation and follow-up:** What changed? What does this establish, and what still needs attention? …

**Evidence reference (where useful):** …

### Final supplied-test results

**Date / code version or commit message:** …

| Supplied test file | Passed | Failed | Errors | Observations |
| --- | --- | --- | --- | --- |
| `tests/test_baseline.py` | | | | |
| `tests/test_representative.py` | | | | |
| `tests/test_variant_baseline.py` | | | | |
| `tests/test_variant_representative.py` | | | | |
| **Total** | | | | |

**Interpretation:** Summarise what the results establish, remaining failures or errors, and any significant regression concerns. If a suite could not be run, identify it and explain why. …

Passing all 23 supplied tests does not establish that every requirement has been satisfied. Use Section C to investigate additional cases and coverage gaps.

## C — Student-designed verification

Select cases across the common application and your assigned module based on requirements, changes and gaps in the supplied tests. Consider legitimate operations, invalid or unauthorised operations, boundary conditions, interacting rules, preservation of state on failure and regression risks. Some overlap with supplied tests is acceptable when your case examines a different condition, provides additional evidence or investigates a requirement in greater depth.

Give each case a unique identifier (e.g. VC-01, VC-02). Copy the following case format for each of your own cases. Include the code version, milestone or commit message where relevant so the result can be related to the implementation reviewed. When referencing a milestone commit, include its versioned message (e.g. `[M02-1] Common implementation`) so the version tested is clear.

### Outcome definitions

| Outcome | Meaning |
| --- | --- |
| Pass | The case was executed and the actual result matched the expected result. |
| Fail | The case was executed and the actual result did not match the expected result. |
| Blocked | Execution was attempted but could not be completed because of an issue or unmet prerequisite. Briefly explain what prevented completion and what is needed to proceed. Record any partial observations. |
| Not executed | The case was planned but not attempted. Briefly explain why it was not attempted. |

### VC-01 — [Case title]

**Requirement(s):** Relevant security requirement IDs or business rules from the brief. …

**Purpose:** What are you verifying, and why does it matter? …

**Initial conditions:** Identify the accounts, records, application state and other prerequisites needed to reproduce the case. …

**Verification steps:** Record the actions performed (or planned if not executed). For automated cases, reference the test and command. …

**Expected result:** Describe the expected response and resulting data or application state, where relevant. …

**Actual result:** Record what was observed, including relevant state. If blocked, record partial observations and the reason; if not executed, state that no result is available and explain why. …

**Outcome:** Pass / Fail / Blocked / Not executed

**Evaluation:** Explain what the result demonstrates or, if incomplete, what remains unverified. …

**Evidence reference:** Identify the supporting evidence, if applicable, and the relevant code version or versioned milestone commit message. …

**Follow-up:** Record any corrective action or further verification needed. If retested, retain significant earlier findings and identify the new result and version (or link to a related case). …

## D — Verification summary

Review your supplied-test results and student-designed cases together.

- **Coverage:** Which common and assigned-module requirements and important conditions have been verified? Refer to relevant test results and case IDs.
- **Findings:** What significant issues were identified, and what actions or retests followed?
- **Limitations:** Which requirements or conditions remain unverified, including blocked or not-executed cases? What defects or risks remain?
- **Confidence:** What do the results establish about the application, and what additional verification would improve confidence?

**Summary:** …

Use this summary to support your CP03 release readiness recommendation in `docs/development_journal.md`.

## Example — using a verification case (AMS, not ResourceHub)

Illustrative example based on the attendance correction workflow in Lab 3.1. The results below are example observations for a hypothetical completed exercise, not results from your application. Choose your own cases for ResourceHub.

### VC-01 — Earlier decision must not be overwritten

**Requirement(s):** Only a Pending attendance correction may receive a decision; rejected operations preserve the existing record.

**Purpose:** Verify that a decision form opened before another administrator acts cannot overwrite the earlier decision.

**Initial conditions:** One Pending statement of absence; two authenticated administrators in separate browser sessions; both have opened its decision form.

**Verification steps:**

1. In the first session, approve the statement.
2. In the second session, submit a rejection from the already-open form.
3. Refresh the record and inspect the stored decision and reviewer.

**Expected result:** The first approval succeeds. The second submission is rejected. The record remains Approved with the first administrator as reviewer.

**Actual result (illustrative):** First approval succeeded; second submission returned a conflict response (HTTP 409). The refreshed record remained Approved with the first administrator as reviewer.

**Outcome:** Pass (illustrative).

**Evaluation:** The earlier decision was preserved in this sequential stale-form scenario. This case alone does not establish behaviour under simultaneous requests.

**Evidence reference:** In an actual record, identify the relevant test record, observed response/state and code version.

**Follow-up:** Investigate simultaneous requests separately if needed for the requirements and coverage.

The example demonstrates the recording format. It is not a required ResourceHub test case.
