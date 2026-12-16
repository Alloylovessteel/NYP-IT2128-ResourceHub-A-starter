# ResourceHub — Supplied automated tests

## 1. Purpose of the tests

The supplied automated tests help you develop and verify ResourceHub. They check selected application behaviours quickly and repeatedly, without requiring you to repeat the same manual checks after every change.

### Baseline tests

Baseline tests check selected existing functionality and security controls. They should pass when you first run the starter application. Run them after making changes to check that previously working behaviour still works. This is called regression testing.

### Representative tests

Representative tests check selected requirements that the completed application should satisfy. They are expected to fail initially because the starter application is partially secured and incomplete. Use them to obtain feedback as you implement and refine your security controls.

## 2. Running the tests

Complete the setup described in the project-root `README.md`. Open a terminal in the ResourceHub project folder (the folder containing `app.py`) and activate your virtual environment as described in that README.

To run the tests, enter:

```text
python -m pytest -v --tb=short
```

Initially this runs all 23 supplied tests. If you later add your own automated tests, this command may also discover and run those tests.

To run just one supplied test file, use the corresponding command below. You will normally run all tests; running an individual file is useful when investigating a particular problem.

| Test file | Command |
| --- | --- |
| Common baseline | `python -m pytest tests/test_baseline.py -v --tb=short` |
| Common representative | `python -m pytest tests/test_representative.py -v --tb=short` |
| Assigned module baseline | `python -m pytest tests/test_variant_baseline.py -v --tb=short` |
| Assigned module representative | `python -m pytest tests/test_variant_representative.py -v --tb=short` |

To run only the supplied tests after adding your own tests:

```text
python -m pytest tests/test_baseline.py tests/test_representative.py tests/test_variant_baseline.py tests/test_variant_representative.py -v --tb=short
```

You do not need to start the Flask application before running the supplied tests. They use their own temporary databases and keys, not the database used by the running application.

The `-v` option displays individual test names and outcomes. The `--tb=short` option makes failure details shorter and easier to read.

### Expected initial results

- 17 passed (baseline tests)
- 6 failed (representative tests)
- No execution errors

The six initial failures are expected. `FAILED` indicates that a test expectation was not met. `ERROR` indicates a problem during test setup or execution. If you encounter unexpected results, review the output and the setup and troubleshooting instructions in the project-root README.

## 3. Using the tests during development

| Stage | How to use the tests |
| --- | --- |
| Before making changes | Run the supplied tests to establish the starting condition. |
| During development | Run tests regularly to check your changes and identify issues early. |
| After significant changes | Run all supplied tests to check for unintended effects on other parts of the application. |
| When planning your own verification | Review what the supplied tests cover and decide what additional behaviours and conditions need to be verified. |
| Before submission | Run all supplied tests and review the results together with your own verification evidence. |

## 4. Supplied-test reference

### Common baseline — `tests/test_baseline.py`

| Test name | Behaviour verified |
| --- | --- |
| `test_persistent_keys` | Reinitialising keys preserves the existing document and session keys. |
| `test_allocation_conditions` | The allocation eligibility check permits operational equipment and rejects equipment under maintenance, retired equipment and digital documents. |
| `test_failed_transaction_preserves_state` | A deliberately failed transaction does not persist a change to a resource title. |
| `test_reset_preserves_old_database_on_failure` | A failed database seed operation preserves the previous database file. |
| `test_reset_invalidates_existing_account_generations` | Resetting the database retains the seeded account identifiers but changes their session versions. |
| `test_missing_key_not_regenerated_for_existing_database` | With an existing database and a missing document key, key initialisation fails without generating a replacement or changing the session key. |
| `test_active_login_and_role_pages` | Active members, resource managers and administrators can sign in and open selected common pages; a disabled account cannot sign in. |
| `test_csrf_and_profile_preserve_role` | A profile update without the request integrity token is rejected; a valid profile update changes the name without changing role or active status. |
| `test_password_change` | An incorrect current password is rejected; a valid change allows sign-in with the new password but not the original password. |
| `test_document_read_scope` | Selected document reads enforce the tested member grants, resource manager assignments, administrator restrictions and retirement conditions; denied responses omit the checked confidential text. |
| `test_document_replace_and_revoke` | An assigned manager can replace active document contents; a member with a valid grant can read the replacement with safe output handling, then loses access after revocation. Replacement of a retired document is rejected. |
| `test_resource_create_and_scope` | A member cannot create a document resource; an administrator can create its metadata and document record but cannot read its contents. |
| `test_resource_condition_and_retirement` | An unassigned manager cannot change maintenance; the assigned manager can set maintenance, an administrator can retire the resource, and a later maintenance change is rejected without clearing retirement or maintenance. |

### Common representative — `tests/test_representative.py`

| Test name | Behaviour verified |
| --- | --- |
| `test_SR_D01_seeded_document_storage` | SR-D01: Seeded document content exists and the checked confidential plaintext is absent from its stored value and database file. |
| `test_SR_I05_password_policy` | SR-I05: A short replacement password is rejected without changing the working original password or causing an unexpected server error. |
| `test_SR_R03_assignment_eligibility` | SR-R03: Assigning a member as resource manager is rejected without changing the resource title, description or assignment, or causing an unexpected server error. |
| `test_SR_D06_corrupt_content_not_disclosed` | SR-D06: An authorised read succeeds before stored content is corrupted; the subsequent read rejects the corrupt content without displaying it. |

### Assigned module baseline — `tests/test_variant_baseline.py`

| Test name | Behaviour verified |
| --- | --- |
| `test_A_existing_request_approval_and_cancel` | A member can request equipment for a future period; the assigned manager can approve and then cancel the request, with the status recorded. |
| `test_A_existing_return_of_retired_equipment` | The assigned manager can return an outstanding loan of retired equipment; the returned status and time are recorded. |
| `test_A_loan_navigation_and_scope` | Selected loan pages allow the owning member and assigned manager, reject out-of-scope records, and reject administrator access to the workflow. |
| `test_A_existing_issue_and_return` | The assigned manager can clear maintenance, issue an approved loan within its collection period and return it; issue and return times are recorded. |

### Assigned module representative — `tests/test_variant_representative.py`

| Test name | Behaviour verified |
| --- | --- |
| `test_A_confirmed_period_conflict` | An approval that conflicts with an existing confirmed loan period leaves the new request pending. |
| `test_A_current_borrower_eligibility` | An approval attempted after the borrower is disabled leaves the request pending. |

## 5. Understanding test coverage

Each supplied test checks a specific behaviour under particular conditions. Passing a test provides evidence about those conditions, not every possible way the application may be used. Passing all supplied tests does not necessarily mean your application is secure or every assignment requirement is satisfied.

Design and perform additional verification based on the assignment requirements and your implementation. You are not required to understand the Python code used to implement the supplied tests or to write automated tests of your own. You should understand what the supplied tests verify and be able to interpret their results.

## 6. Recording your results

Use `docs/verification_record.md` to record initial results, significant findings, final results and your own verification cases. You do not need to record every test run.

## 7. Protecting the supplied tests

Do not modify, delete, bypass or weaken the supplied tests, their protected support files or their integrity manifest. You may add your own tests separately, for example under `tests/student/`. If a supplied test does not accommodate a valid secure alternative, retain the original and explain the behaviour with reproducible evidence for lecturer review. See the Assignment Brief for the protected file inventory.
