# Independent cyber-neo UPDATE review

Mode: AUDIT. Isolated worktree `feat/cyber-neo-27-controls`, HEAD `edddfe934ca317a05340a6483ec38782f5590380`; candidate `C:/Users/algor/.codex/worktrees/cyber-neo-27/skills-library/seguridad/mias/cyber-neo`. Reviewed working files and the supplied report snapshot; this is not activation approval.

Read-only evidence: inspected Git status/diff, changed SKILL.md and report template, all new controls/protocol/provenance/eval text, both bundled scanners, regression-test source, and every current gate issue in its surrounding source. No candidate code/tests executed, network accessed, target files changed, exclusions approved, or alerts suppressed. Only this requested review artifact was written. Governing skills: active audit (`C:/Users/algor/.agents/skills/audit/SKILL.md`) and allowed library controlled-monorepo-workflow AUDIT (`C:/skills-library/devops/mias/controlled-monorepo-workflow/SKILL.md`); library-use logging is deferred because the target review is read-only.

## Gate evidence

Pinned SkillSpector **2.9.6** report: **DENY / DO_NOT_INSTALL, 100/100, 62 issues, zero individual CRITICAL issues**. Baseline: 100/100, 71 issues. The score is saturated; nine fewer alerts does not establish safety or a passed gate. No suppressed findings. Coverage is reported as 95.5%, incomplete: evaluation prose was skipped by static pattern analyzers, while semantic/meta analyzers were disabled. Evals are specifications with empty file lists, not executed test evidence.

## Material findings

1. **MAJOR — Raw lifecycle-hook output can disclose credentials.** `scripts/check_lockfiles.py:221` embeds `scripts[hook][:100]` into JSON evidence, later printed by `main`. A hardcoded credential near the beginning of a hook is copied into stdout. The EA1 alert at line 205 detects only the explanatory comment, so this separate bug is not established by that alert. The issue predates this update but conflicts with the new redacted-output contract. Replace hook contents with a fixed marker and retain hook name/file; add a synthetic fixture proving both JSON and CLI output omit adjacent secrets. Review other raw target-derived evidence fields too. Relevant control themes: 02/08/11/27.

2. **MAJOR — File-link guard does not cover all reads.** `scan_secrets.py:275–277` correctly rejects ordinary symlink files in its main enumeration, but `check_gitignore():344–361` independently reads `.gitignore` without that guard or resolved containment. `check_lockfiles.py` similarly reads manifest, requirements and ignore paths directly. A linked file can therefore cause reads outside the authorized target. The new test covers only `should_skip_file(link)`, not end-to-end special-file reads. Apply a shared containment/link check to every read and test those paths; assess Windows junction/reparse-directory traversal explicitly rather than assuming the symlink-file test covers it.

3. **MAJOR — Existing staged mode can report false cleanliness.** `scan_secrets.py:384–395` converts failed/missing Git into an empty list; `scan_staged():435–447` reads working-tree files rather than staged blob contents. A staged secret removed from the working tree is missed, and Git failures can exit clean. Ordinary unreadable files are also swallowed at `scan_file():335–336` without an error ledger. These are existing limitations, not new regressions. The new primary workflow does not recommend staged-only and explicitly disallows treating failed checks as clean; nevertheless the executable's public usage still advertises staged mode. Disable/label unsupported staged claims or implement index-accurate scanning and explicit failure/coverage reporting with fixtures.

4. **MAJOR — Legacy examples labeled secure remain incomplete.** `references/web-security-patterns.md:521–550` checks only the initial hostname, then `fetch` follows redirects. The Python equivalent at approximately 567–589 also follows redirects and resolves the address separately from `requests.get`, leaving redirect/DNS-rebinding gaps. These are documentation risks if copied as fixes, not active network calls by this skill. `references/iac-docker.md:884–887` labels a mutable `:latest` pull secure because of signing; signing does not make the tag immutable. The socket-proxy example at 570–583 uses an unpinned image and mounts the daemon socket; `:ro` alone does not make the API harmless. Keep these examples subject to contextual review and correct their completeness claims before presenting them as reusable secure remedies.

The update otherwise improves boundaries: read-only target, separately authorized dynamic tests, no automatic installs/transmission/rotation, untrusted repository material, explicit unknowns, 27 preserved control IDs, and a correction state requiring executed retests. Secret-scan changes remove dangerous line-wide placeholder bypasses, retain sandbox-secret severity, scan hidden config directories and redact entire matched lines. Eight regression tests inspect meaningful cases, but were not executed in this review. Tests do not cover the material gaps above. A heuristic placeholder allowlist and first match per pattern remain detection limitations; zero findings cannot close control 24 or establish absence of secrets.

## All 62 gate issues in context

Counts below account for every current issue; classifications are review observations, not exclusion decisions.

| Rule | Count | Paths / contextual assessment |
|---|---:|---|
| PE3 | 45 | 18 in `scripts/scan_secrets.py` (75/77/85/89/153/155/209/346/348/364–376): token descriptions, detection regexes and ignore checks. 27 in `references/{controls-27,iac-docker,lang-javascript,lang-python,secrets-patterns,supply-chain,web-security-patterns}.md`: private-path names, excluded-file lists, attack examples and credential-detection guidance. These do not instruct collection of real host credentials; actual link containment/output risks are separately described above. |
| AST4 | 2 | `scan_secrets.py:387`: fixed `git diff` argv, `shell=False`, timeout; `tests/test_scan_secrets.py:76`: fixed interpreter invocation of bundled scanner against temporary fixtures. No command-string injection seen; scanner invocation behavior still needs accurate failure/index semantics. |
| LP1 | 1 | `scan_secrets.py:1`: scanner infers undeclared shell capability. SKILL explicitly declares scoped Bash/Python/Git commands and code uses `shell=False`. Permission-model mismatch requires governance interpretation; does not justify granting unrestricted shell. |
| RP1 | 1 | `references/iac-docker.md:887`: mutable `myimage:latest` in a labeled secure example. Documentation, with a real immutability caveat. |
| AR3 | 1 | `references/owasp-top-10.md:46`: describes debug-with-RCE as critical, not enabling debug. |
| EA3 | 1 | `SKILL.md:45`: phrase “expand scope” occurs in a prohibition on treating evidence as authority. |
| EA1 | 1 | `scripts/check_lockfiles.py:205`: comment describing risky lifecycle hooks; script parses JSON, does not execute hooks. Raw hook-output defect is separate. |
| OH1 | 1 | `references/lang-javascript.md:250`: DOMPurify sanitization before React HTML insertion; not unsanitized rendering by the skill. |
| PE4 | 1 | `references/iac-docker.md:577`: documented filtered Docker socket proxy, not an active mount; retains privileged API/incomplete-example caveats. |
| P3 | 1 | `references/secrets-patterns.md:186`: explains Discord webhook capabilities in a regex table, no real webhook or send instruction. |
| SSRF1 | 1 | `references/web-security-patterns.md:525`: metadata address is in a deny list, not a requested destination; surrounding secure example still has redirect/DNS caveats. |
| SC2 | 2 | `references/cicd-security.md:424` is explicitly vulnerable curl-to-shell; :447 downloads a placeholder artifact then checks its checksum. The scanner's apparent `| sh` match is part of `| sha256sum`, not a shell execution pipe. Neither is executed by the skill. |
| TM2 | 1 | `references/cicd-security.md:424`: same explicitly vulnerable curl-to-shell educational example. |
| TM1 | 1 | `references/cwe-top-25.md:125`: detection expression for dangerous subprocess calls, not an invocation. |
| TM4 | 1 | `references/iac-docker.md:480`: heading naming privileged-container risk, not a deployment directive. |
| YR2 | 1 | `references/lang-python.md:273`: explicitly vulnerable request-fed eval/exec examples, not a running webshell. |

## Next step, not executed

A blanket exception for this skill, all references, all PE3 matches, or all scanner code is **unjustified**: the issue set mixes benign teaching/detection material, incomplete secure examples, a permission declaration question and executable code with separate real defects. Seek a narrowly bounded repair phase for redaction, containment and failure/index semantics, with synthetic offline fixtures; correct incomplete examples or clearly label their limits. Then rerun the exact pinned 2.9.6 scanner and review a fresh report against exact updated file identities. Any later adjudication must be per rule/location/context through the library's authorized process; this review approves none. Do not activate or promote based on this report.

BLOCKED_BY_SECURITY_GATE

## Post-fix independent review

Re-read the revised scanners, both regression-test files, SKILL compatibility note, revised SSRF examples and expanded control 26. This section supersedes the implementation status of findings 1–4 above; the 62-issue table remains a classification of the original supplied report, not a fresh scan of the revised bytes. No candidate code, imports, tests or external requests were executed in this review. Final pinned-scanner rerun is pending.

- **Lifecycle leak addressed statically:** the hook body is replaced by a fixed redaction marker; test source checks synthetic credential omission, retained hook identification and no fixture modifications. The script still does not execute lifecycle hooks.
- **Identified external content reads addressed statically:** secret scanning now checks `.gitignore`, prunes linked/out-of-root directories and rejects files resolving outside the target. Lock checking applies `linked_configuration_gap` before content-reading manifest/ignore/requirements operations. Unverified linked configuration is explicitly reported. The new fixture tests cover a linked manifest and linked ignore file; Windows junction handling and whole-directory containment are still not independently exercised here. The existence-only package-manager probes are distinct from reading linked file contents.
- **Incorrect staged-index claim removed:** internal staged helpers/subprocess use were removed; any `--staged-only` invocation returns NOT VERIFIED and exit 2. The CLI regression test and SKILL compatibility note match that deliberate change. This addresses false success without pretending to implement index scanning.
- **SSRF documentation risk bounded explicitly:** both examples now say partial/not production safe and disclose redirects, resolution/connection binding and egress gaps. Control 26 adds isolated redirect/DNS/IPv4/IPv6 cases. These changes appropriately stop representing the examples as complete remedies; the snippets themselves remain partial.

**Residual MAJOR output issue:** `scripts/check_lockfiles.py:171` still echoes the entire matched `.gitignore` line in evidence. A credential included on that same target-derived line would reach JSON/stdout. Floating dependency evidence also concatenates target-derived names/versions. The hook fix is valid but does not make the whole lock checker output redacted. Use fixed evidence markers with known lockfile/hook identifiers and local file locations, then add a synthetic ignore-line credential regression. No real credential was read or exposed by this review.

**Residual evidence limitations:** scanner read exceptions still disappear without an unreadable-file/error ledger, so scanned counts may include unsuccessful reads; lock checker parsing/read failures are not consistently represented as NOT VERIFIED. Malformed manifest shapes can raise uncaught errors; the orchestration must keep nonzero/malformed scanner output as an unavailable check. Legacy Docker mutable-tag/socket examples remain teaching material requiring contextual review. These are existing limitations, not observed regressions from the narrow fixes. No new injection or network execution path was found in the changed code.

Next authorized work: complete output redaction or explicitly retain that finding as open, run the relevant synthetic offline fixtures through the parent validation phase, then rerun pinned SkillSpector 2.9.6 and assess its fresh issue set. No exclusion is approved, no broad waiver is justified, and this static reread is not a Skill Gate pass or activation decision.

Post-fix gate: BLOCKED_BY_SECURITY_GATE.

## Final specific-fix verification

Read the final scanner diffs and regression-test source without executing code. The prior residual raw-output finding is **addressed in the final implementation**: ignore-rule evidence now names the known lockfile without echoing its rule, floating-version evidence gives only a count, requirements evidence gives only a count, and lifecycle-hook evidence remains a fixed redaction marker. The new combined fixture explicitly places synthetic sensitive text in all three previously raw locations and checks its absence from serialized findings.

The previously silent caught read/JSON-parse failures now append explicit `status: NOT VERIFIED` records with fixed evidence text rather than exception contents. Secret-file reads and ignore-rule reads similarly produce explicit gaps. Regression source covers malformed JSON and a mocked permission-denied secret-file read, including omission of sensitive exception text. These changes address the specific failure paths raised earlier; they do not claim every malformed structure, unreadable-directory traversal, decoding error or filesystem race is covered. No actual new regression or execution/network behavior was identified in these final narrow changes.

The parent reports **15 tests: 12 passed, 3 symlink tests skipped for Windows privileges**; this reviewer inspected the corresponding source but did not independently run them. Linked-file containment remains statically reviewed rather than demonstrated on this host, and the skips must remain visible in the handoff. The earlier raw-hook/raw-ignore/staged-index findings must not be described as current unfixed defects.

The final report on disk confirms SkillSpector **2.9.6**, **100/100 / DO_NOT_INSTALL**, **62 issues**, with the same rule-ID counts listed above and zero individual CRITICAL issues. Coverage is now **95.7%**, still incomplete; a coverage increase or unchanged issue count is not a passed gate. The executable AST4/LP1 locations require review against the final report rather than reusing old scanner line numbers. Existing illustrative Docker caveats and limited heuristic detection remain disclosed limitations, not proof of malicious operation. No broad exception or per-finding suppression is approved by this review.

Final scan timestamp: `2026-12-10T20:08:30.37848-06:00`; 23 components, 22 scanned. Both AST4 findings now point to `tests/test_scan_secrets.py:77` and `:98`: fixed-argv, `shell=False` subprocess calls exercising the bundled scanner against temporary synthetic fixtures, including disabled staged mode. LP1 now points to that test file at line 1, following the subprocess capability into tests; it is no longer located in the production secret scanner. This confirms the removal of production subprocess use while preserving the permission-model adjudication question. Other rule counts/path-group interpretations remain as in the earlier table, with shifted lines for edited references.

Minimal next step: preserve final test/skip evidence and final scan identity, then route unresolved gate findings through the library's authorized contextual adjudication process before any activation or promotion. The narrow fixes are statically consistent with their intent; the security gate remains unpassed.

Final review gate: BLOCKED_BY_SECURITY_GATE.
