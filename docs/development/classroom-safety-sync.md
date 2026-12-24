# Classroom peer reply safety synchronization

Greg Chism requested a selective port of the critical Belay disclosure fixes.
The clean starting checkout was `codex/classroom-safety-sync` at Classroom
`fc3e0cc7fe04137c8ff9fe57d194aa2b9a9acc81`. The upstream source is
[Belay at 449c926](https://github.com/EduCloud-Ecosystem/belay/tree/449c9266b68570419fae874768c7b4e89c4d74d9/backend).
This is a source port with no new service dependency.

## Design and acceptance

| Existing behavior | Change and evidence |
| --- | --- |
| Governance checked the message and could retain a disclosing question or prose. | Check both fields separately and together. Replace the question on a block and retain safe prose only. Exercise both INFO 511 assignments in `test_classroom_release.py`. |
| The last edits could change a previously checked reply. | Recheck rewrites and tone changes before memory and trace writes. Verify even the fixed fallback. Inject unsafe edits in tests. |
| A missing verdict could look like an unsuccessful submission. | Keep the Classroom runner, fixture staging and live checks. Require one consistent verdict for the staged checks. Abort executable disclosure verification on missing evidence. Preserve valid student errors. See `test_verification_availability.py`. |
| A refusal could itself trigger the prose rule. | Reuse Belay's narrow denial handling and `test_denial_scope.py`. Retain Classroom's assessed operation checks and prepared NHANES hint. |

Extra verification may use more runner calls. Existing admission limits still apply.
No new provider, persistence, authority, distress vocabulary, grading writes or
research events. No changes to oracle/control policy, diagnostic admission or
human escalation. This port does not replace the general runner or establish
trust in arbitrary execution output beyond the existing runner boundary.

## Verification and recovery

Use Python 3.12 and the three backend requirements files. From `backend/` run
`ruff check .`, `ruff format --check .`, `mypy` and `python -m pytest -q` for
SQLite and a dedicated PostgreSQL 16 database with both test URLs configured.
Run `python3 .github/educloud/verify.py` at the repository root.
The draft PR records the exact tested head, failures, reruns and skipped checks.
The tests use synthetic tutoring and offline provider doubles. They do not
establish live provider, classroom journey or real learner acceptance.

Keep release closed pending maintainer review. If a regression blocks tutoring,
disable the affected workflow pending repair. Revert the port as a unit in a
reviewed change and rerun both suites before reconsidering release. Reverting
also removes the new protections. There is no schema migration to undo.

## Review of 68a160d

Five failing synthetic cases showed that repeated JSON keys and three resource
or dependency error types could count as completed verification. Reject duplicate
fields at every depth and apply the live runner's unavailable-error classification
in the staged grader. Keep ordinary syntax errors as student feedback. The new
release tests check that no reply event or learner update survives these failures.
