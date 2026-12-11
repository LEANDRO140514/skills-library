# Cyber Neo report contract

Use this structure in the user's language. Braces are placeholders, not findings.
States follow `verification-protocol.md`. Do not copy examples as actual results.

## Identity and scope
- Project, resolved path, commit/artifact, dirty-state limitations and date.
- Cyber Neo version 0.2.0; stack, roles/tenants, providers and trust boundaries.
- Environment(s) actually observed, authorization scope and report destination.
- Eligible/inspected/skipped files, exclusions and sampling limits. State unknown
  counts; calculate coverage only with a real numerator and denominator.

## Executive assessment
- Confirmed findings by critical/high/medium/low/info; top three next actions.
- Controls OK / FAIL / NOT APPLICABLE / NOT VERIFIED (totals must equal 27).
  If reporting a later retest, count CORRECTED AND REVERIFIED separately and
  include it in that total. Show open gaps and accepted risks separately.
- Release-relevant blockers and unavailable evidence; do not issue certification.
- Optional **finding-priority heuristic**:
  `min(100, critical*25 + high*10 + medium*3 + low)`.
  0 = no findings identified, 1–20 low, 21–50 medium, 51–80 high, 81–100 critical.
  Unknown controls remain unknown regardless of score. Do not label 0 "Secure".

## Complete 27-control matrix

Render exactly one row for each ID 01–27 in `controls-27.md`; do not omit
unavailable controls. Use this column contract:

| ID | Control | Applicability / reason | Status | Environment | Evidence / CN IDs | Inspected / executed tests | Gaps / next action |
|---|---|---|---|---|---|---|---|

Mark missing access NOT VERIFIED. Narrow sample scope explicitly. A static
confirmed flaw can be FAIL while runtime tests are NOT RUN. Control 27 must
separate audit completeness from later correction/retest closure.

## Confirmed findings

For each CN-XXX:
- Title, severity, confidence and impact/reachability rationale.
- Control IDs, verified CWE/OWASP/ASVS mapping or unmapped with reason.
- File:line, endpoint or deployed configuration; revision and environment.
- Redacted evidence and relevant mitigating controls.
- Meaning, importance and next action in plain language.
- Proposed minimal correction, compatibility/regression risk and owner.
- Positive/negative test IDs, execution status and actual result or missing access.
- Lifecycle: open / proposed fix / fixed awaiting retest / corrected and reverified.
- Accepted risk, if any: approver, reason, date and review condition.

Sort by severity, OWASP category and location. Deduplicate root causes and list
affected locations. Do not invent CVSS values or treat every pattern as a finding.

## Reproducible verification evidence

For each test record ID, control/finding links, purpose, positive/negative type,
preconditions, synthetic actors/data, revision/environment, bounded steps,
expected response and side effects, execution status (EXECUTED / NOT RUN /
BLOCKED), actual response/state, timestamp, artifact and cleanup. No complete
secrets, password hashes, customer data or raw secret-bearing outputs.

## Dependency and supply-chain assessment

Report auditor/version/command/exit status, advisory freshness, relevant package,
installed version, advisory/CVE, impact and supported fixed version. If tooling
or lookup failed, state NOT VERIFIED. Include lockfile/registry integrity, CI
trust boundaries, hooks and code-analysis limitations; do not claim a complete
package audit from a lockfile existence check.

## Rotation, limitations and follow-up

- Suspected exposed credentials: provider/type/location only; owner and rotation
  status with provider evidence references. Proposed revocation is not completed.
- Checks not run, missing roles/history/deployment access, skipped paths and why.
- Prioritized small fixes and required regression tests; no fixes applied in audit.
- Additional ASVS scope/version and precise mapping gaps, plus other relevant risks.
- If no findings: say none were identified within the assessed scope, list what
  was inspected and what remains unverified. Never infer universal safety.

## Later correction closure (only when evidence exists)

| CN ID | Authorized change / revision | Positive retest | Negative retest | Actual results | Closure / remaining gaps |
|---|---|---|---|---|---|

A proposal, code diff, accepted risk or unexecuted test cannot close a finding.
Audit completion itself neither authorizes deployment nor makes all controls OK.
