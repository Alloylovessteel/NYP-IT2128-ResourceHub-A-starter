# ResourceHub — Variation A: Equipment Loan Management

**IT2128 2026S2 ASSN1 — local fictional training application.** This is your assigned-module starter application. Some security requirements are intentionally not yet satisfied. Follow the approved Assignment Brief. Use only the supplied fictional data, on localhost. Never deploy this application or use it with real data.

## Test accounts

Sign in with a **username**, not the role name. For example, enter `admin1` rather than `Administrator`. All synthetic accounts use the password `Training123!`.

| Username | Role | Status |
|---|---|---|
| member1, member2, member3 | Member | Active |
| resource_manager1, resource_manager2 | Resource Manager | Active |
| admin1, admin2 | Administrator | Active |
| disabled1 | Member | Disabled |

## Setup

Open this project root in VS Code. Use a local Python 3.11+ environment.

Windows PowerShell:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

The PowerShell execution-policy command applies only to this terminal process; closing the terminal restores the previous policy. Use it only if permitted by institutional policy. If Group Policy prevents activation, use the environment interpreter directly (see Troubleshooting).

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Then run:

```bash
python -m pip install -r requirements.txt
python -m pip check
python init_keys.py
python init_db.py
python app.py
```

Visit http://127.0.0.1:5000. Keep Flask local; debug mode is off. Do not deploy this training application to a public server or enter real personal/confidential data. Stop with Ctrl+C.

The seeded catalogue covers equipment, facilities, restricted resources and digital documents. Document 401 has a current grant for member1, an expired grant for member2; document 402 has a revoked grant; document 403 is retired with an otherwise-valid member3 grant. Document 404 has metadata but no content yet. Dates are relative to initialisation. IDs are stable for verification. The assigned workflow is Equipment Loan Management. Sign in as a Member or Resource Manager and use Equipment loans in the navigation. Members can submit and view their own requests; the assigned resource manager manages decisions, collection and return. Refer to the assessment brief for the required extension and security rules.

## Equipment loan sample records

| Loan | Equipment | Member | Initial state |
|---|---|---|---|
| 601 | EQ-101 | member1 | On loan |
| 602 | EQ-101 | member2 | Approved future period |
| 603 | EQ-101 | member3 | Pending |
| 604 | EQ-101 | member2 | Approved, collection period ended |
| 605 | EQ-103 | member3 | On loan, overdue; equipment retired |
| 606 | EQ-102 | member2 | Returned |
| 607 | EQ-102 | member1 | Approved, currently within collection period; equipment under maintenance |

Dates are relative to database reset. resource_manager1 manages EQ-101 and EQ-103; resource_manager2 manages EQ-102. For 607, the assigned resource manager may change the condition to Operational before issue. No other assigned workflows are included.

## Resource retirement

Retirement is permanent; there is no un-retire or reactivation function. Confirm the action before retiring a resource. Existing records and authorised closure of outstanding obligations remain available according to the business rules. Maintenance is a separate, reversible operational condition; it does not restore a retired resource. For retired documents, the assigned resource manager retains authorised reading and revocation, but new grants, replacement and member reading are not permitted.

## Runtime data and reset

`private/document.key` and `private/session.key` are generated locally; they are distinct and persist across restarts. Keys are not placed in the database or served static files. The key script does not overwrite existing files. If a database already exists, it checks both key files and refuses to generate replacement keys when either is missing or invalid. Keep the private directory separate from database backups and source control; on Windows, restrict filesystem access using the appropriate user permissions. Local `instance/` and `private/` are excluded by `.gitignore`; do not upload their contents. The threat model is unauthorised possession of a database copy without the key, not compromise of the running app or all local files.

Stop Flask before `python init_db.py`. **This replaces all local application data** with fictional records. It does not regenerate keys. Existing login sessions become invalid after a reset; sign in again. A failed seed operation should not replace the existing DB. Do not delete or regenerate the document key unless intentionally discarding the protected records; they cannot be recovered with a new key. If keys are missing, restore the originals. For this fictional practice environment only, after stopping the app and backing up anything needed, remove the local database and both key files deliberately, then rerun init_keys.py and init_db.py. This destroys access to old protected records; never do it to real data.

## Verification

You will use two complementary kinds of verification during development: **supplied automated tests**, which you run unchanged, and **student-designed verification**, which you plan and execute yourself. See the assessment brief for the requirements and `docs/verification_record.md` for the record. Refer to Lab 3.1, Part E — Verify and explain, for practice in designing tests.

### 1. Run and use the supplied tests

Open a terminal in the project root and activate `.venv` as described in Setup. You do not need to start Flask to run the automated tests. They use separate temporary databases and keys.

```bash
python -m pytest -v --tb=short
```

Before changing the starter application, expect **17 passed, 6 failed and no execution errors**. The six representative failures are expected. Rerun tests during development and before submission. See `tests/README.md` for individual test commands, test descriptions, interpretation and how to use the tests during development. If you add your own tests, use the explicit supplied-file command in `tests/README.md` to record supplied results separately. If activation is unavailable, use the direct environment interpreter as described in Troubleshooting.

Record initial results in Section A and significant and final results in Section B of `docs/verification_record.md`. Keep the supplied tests, support files, test README and manifest unchanged. Passing all supplied tests does not establish that all requirements have been satisfied.

### 2. Design and execute your own verification

Use the requirements and your changes to select cases that give confidence beyond the supplied checks. Consider valid behaviour, denied or invalid operations, boundaries, interacting rules, state preservation and regression. A case may overlap with a supplied check if you investigate additional conditions or deeper evidence, rather than simply repeat it manually. For example, in AMS (the teaching application), a supplied successful approval check does not by itself establish that a different user's unauthorised action is correctly rejected and the original record preserved. Use the actual requirements and implementation of your own assignment to choose cases.

For manual verification, start the local application with the documented command and use fictional data. Record reproducible initial conditions, actions, expected and actual outcomes, and relevant data/state. The automated supplied tests are independent of those manual records. Reset only when needed, following Runtime data and reset; resetting destroys the local sample data. Optional student-authored pytest files may be placed under `tests/student/`; automated test authoring is not required or rewarded merely for automation.

Record student-designed cases in Section C, and conclusions, limitations and unresolved problems in Section D. Rerun meaningful cases following further changes. Refer to the evidence in your Secure Development Journal; avoid duplicating it. Do not submit generated keys, databases, caches or `.venv`.

The database reset recreates sample records using the application's current document storage behaviour. After changes to document protection, stop Flask, reset with `python init_db.py`, then restart. No migration of existing fictional records is required. Retain the original key files.

## GitLab milestones

Commit and push your work at each milestone using the following messages. Record the full versioned messages in `docs/development_journal.md`.

| Milestone | Initial commit message |
|---|---|
| M01 | `[M01-1] Design readiness` |
| M02 | `[M02-1] Common implementation` |
| M03 | `[M03-1] Assigned module implementation` |
| M04 | `[M04-1] Final release readiness` |

Each milestone starts at version 1. If you revise a completed milestone, increase its version number by 1 (for example, `[M01-2] Design readiness`). Keep earlier commits. For other commits, use meaningful descriptive messages. See the journal for when to complete each milestone. Interim dates are recommended; the single formal coursework deadline is Sunday, 24 January 2027.

## Troubleshooting

- If `py` is unavailable, use `python` (Windows) or `python3` (macOS/Linux). Check interpreter selection in VS Code.
- If PowerShell blocks activation and local policy permits, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in each affected terminal, then activate `.venv`. If Group Policy prevents this or it is not permitted, use the environment interpreter directly, e.g. `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` or `./.venv/bin/python -m pip install -r requirements.txt`; use the same interpreter for the other commands. Respect institutional restrictions.
- If sign-in fails, check the username in the Test accounts table (not the role name) and the password. `disabled1` is intentionally disabled.
- If dependencies cannot be installed, use the approved school Python environment or package source. Do not treat skipped request tests as passing.
- If the app reports a missing DB, stop and initialise in the documented order only for a new setup. If existing keys are missing or invalid, restore them as described above; do not reset an existing DB unintentionally.
- If port 5000 is occupied, stop the other local service or change the local port deliberately; retain localhost binding.
- Database operations use explicit SQLAlchemy ORM transactions and SQLite foreign keys. New database fixtures are independent of running local data.

## Structure

`resourcehub/` contains the app factory, models, database support, shared policies, validation, document storage, seed, routes, templates and CSS. `tests/` contains the supplied checks and test support. `docs/` contains the Secure Development Journal and Verification Record templates. Follow the assessment brief for the final requirements and submission arrangements.

**Fresh setup:** use a newly extracted folder and initialise its own database and keys using the setup commands above. Do not copy a database from an earlier development version. The synthetic usernames are `resource_manager1` and `resource_manager2`.
