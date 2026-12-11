# The 27 application security controls

Retain ByBrayan's control IDs for traceability. The descriptions and test design
below are an original operational expansion; see `sources.md`. Apply the
evidence rules in `verification-protocol.md`. Each test below is a plan until
execution is authorized and its actual result recorded. A positive test proves
an intended action works; a negative test proves an invalid action cannot have
the protected effect. Check response **and persisted side effects**, not status
codes alone. Cover each relevant role, tenant, route and deployment boundary;
record samples and omissions. Never use real customer data or payments.

## 01 — Server authentication and sessions
- Inspect: server-side identity verification, registration, token signature,
  issuer/audience/expiry, session lifecycle and logout/revocation design.
- Positive: a test user performs a permitted private operation with a valid session.
- Negative: missing, expired, malformed and revoked credentials cannot read or
  change protected data; logged-out sessions follow the documented invalidation policy.
- Pass evidence: auth flow plus role/route test results and absence of effects.
  Stateless token expiry and revocation limits must be disclosed.

## 02 — Private credentials outside clients
- Inspect: browser/mobile artifacts and network responses, server-only credentials
  and intended public/publishable keys. Names and entropy alone do not prove leakage.
- Positive: a public key permits only its designed public/client capability.
- Negative: unauthenticated and ordinary users cannot obtain or exercise privileged
  credentials; review bundle scans without transmitting candidate values to providers.
- Pass evidence: artifact revision, redacted scanner scope and privilege model;
  unavailable published bundles remain a verification gap.

## 03 — Object and tenant isolation
- Inspect: ownership checks, tenant boundaries, RLS, grants, RPCs, views, storage
  and privileged server bypasses. RLS enabled is not proof of effective isolation.
- Positive: account A can perform its intended read/write operation on A's object.
- Negative: A cannot read, update, delete, enumerate or move B's objects by changing
  IDs, query filters or tenant claims. Include anonymous and cross-organization roles.
- Pass evidence: role/operation matrix, deployed policy/grant evidence and results;
  a 200 with no data may be correct if no unauthorized effect occurs.

## 04 — HTTPS and transport
- Inspect: TLS termination, redirects, certificate validity, secure API/asset URLs,
  trusted proxies, HSTS applicability and mixed content.
- Positive: the authorized HTTPS path succeeds with certificate validation.
- Negative: plaintext transport cannot receive confidential payloads; HTTP redirect
  works and insecure subresources are absent in sampled flows. A redirect after
  sending a password over HTTP does not protect that password.
- Pass evidence: deployed transport and header observations, environment and host.

## 05 — Password storage
- Inspect: provider responsibility, adaptive salted hashing, parameters and migration.
  Argon2id minimum baseline: 19 MiB, t=2, p=1; tune under expected load. scrypt is
  an alternative; assess legacy bcrypt limits and applicable compliance requirements.
- Positive: correct password authenticates through the provider/library.
- Negative: wrong password fails; stored password representations are not plaintext
  or reversible encryption and identical passwords do not have identical salted hashes.
- Pass evidence: configuration/contract and safe test-account observations, no
  password or hash dumps. Do not implement custom hashing for managed auth.

## 06 — Backend input and business validation
- Inspect: schemas, types/ranges/lengths, allowed fields, quantity/ownership rules
  and mass assignment protection at every sensitive server entry point.
- Positive: valid permitted data produces exactly the intended change.
- Negative: invalid types, negative/excess quantities, unknown privileged fields,
  missing fields and forbidden ownership changes cause no unauthorized state.
- Pass evidence: representative boundary cases plus coverage of omitted endpoints.

## 07 — XSS and output contexts
- Inspect: source-to-render paths in HTML, attributes, URLs, script contexts,
  DOM APIs and stored content; contextual encoding and maintained sanitizers.
- Positive: intended text renders as text; deliberately allowed rich text still works.
- Negative: safe local canary cases for each actual context cannot execute script,
  introduce active attributes/URLs or escape the rendering boundary; check stored
  content on later viewing by another test role. Do not exfiltrate data.
- Pass evidence: data-flow and context-specific assertions. A bold-text probe only
  tests HTML interpretation; it neither proves nor disproves exploitable XSS.

## 08 — Logging, monitoring and alerts
- Inspect: authentication failures, privileged changes, correlation, access control,
  retention, redaction and alert destinations; sanitize log-injection boundaries.
- Positive: a controlled test event is traceable and the test alert reaches its sink.
- Negative: synthetic secret/PII canaries are absent from logs; unauthorized roles
  cannot access logs; untrusted text cannot forge a separate trusted event.
- Pass evidence: redacted event/alert references. Logging code alone cannot verify delivery.

## 09 — Administrative authorization
- Inspect: server-side role checks for every administrative API/action, including
  background jobs and alternate verbs; client menus are not authorization.
- Positive: an administrator can execute an intended test operation.
- Negative: ordinary/anonymous users and manipulated role claims cannot perform it,
  even by calling the endpoint directly; no protected data or state changes.
- Pass evidence: role-action matrix and route/middleware evidence.

## 10 — Safe database queries
- Inspect: query construction, raw ORM escape hatches, dynamic identifiers, stored
  procedures and parameter binding. ORM presence alone is not proof.
- Positive: normal values and literal punctuation return expected authorized results.
- Negative: safely constructed adversarial test values cannot change query structure,
  broaden results or bypass permissions; do not run destructive SQL probes.
- Pass evidence: bound parameters/data-flow and isolated query tests.

## 11 — Public variables and environment configuration
- Inspect: NEXT_PUBLIC_, VITE_, EXPO_PUBLIC_ and equivalent build substitutions;
  templates, server config, source maps and built artifacts.
- Positive: intended public configuration is usable and contains no private capability.
- Negative: private/server credentials do not enter public artifacts or responses;
  example files contain no real credentials. A .env filename does not ensure privacy.
- Pass evidence: build mode/revision and artifact checks, with values redacted.

## 12 — Request and resource limits
- Inspect: login/registration/reset and sensitive or expensive APIs; identity/IP/tenant
  keys, distributed enforcement, proxy trust, maximum bodies and cost budgets.
- Positive: legitimate bounded traffic works below documented limits.
- Negative: a small, pre-agreed test exceeding a safe test threshold is rejected or
  delayed without executing the protected operation; trivial identifier/header
  changes do not bypass the intended limit. Never stress a shared service.
- Pass evidence: configured limit/window and bounded request results; 429 alone
  cannot prove all endpoints or instances enforce the limit.

## 13 — CORS
- Inspect: origin allowlists, credential mode, origin reflection, null origin,
  preflights and actual responses. Intentionally public credential-free APIs may use *.
- Positive: an intended browser origin can perform an authorized request.
- Negative: a browser from an unauthorized origin cannot read protected responses;
  test actual and preflight paths, subdomain/lookalike origins and credentials.
- Pass evidence: browser enforcement plus headers. CORS is not server authorization
  and does not prevent direct clients from making requests.

## 14 — Security headers
- Inspect: contextual CSP, framing controls, HSTS, nosniff, Referrer-Policy and
  relevant routes/error/static responses at the actual deployment edge.
- Positive: normal scripts/assets/embedding required by the product still work.
- Negative: disallowed inline execution, framing and content types are blocked by
  the intended policies. CSP Report-Only is observational, not enforcement.
- Pass evidence: policy plus browser behavior and route coverage. A scanner grade
  or header name alone cannot pass this control.

## 15 — Session cookies
- Inspect: Secure, HttpOnly, appropriate SameSite, Domain/Path, expiry and session
  renewal. Separate JS-readable CSRF tokens from authentication cookies.
- Positive: intended same-site or cross-site login flows work with the chosen policy.
- Negative: auth cookies are unavailable to JS and plaintext transport; session
  fixation, excess cookie scope and obsolete sessions follow the documented defenses.
- Pass evidence: redacted cookie attributes and session tests; never print cookie values.

## 16 — CSRF
- Inspect: ambient cookie credentials, state-changing verbs, tokens, Origin/Referer
  checks and custom-header design. Do not demand a cookie defense from a correctly
  implemented non-ambient bearer-only API; justify that architecture.
- Positive: a legitimate authenticated mutation succeeds with required protection.
- Negative: a controlled foreign-origin form/request with missing, mismatched or
  another session's token has no effect; state-changing GET paths are reviewed.
- Pass evidence: relevant browser paths and state verification. SameSite or CORS
  alone is not a universal CSRF defense.

## 17 — Recovery and account lifecycle
- Inspect: random tokens, expiry/single use, user enumeration, reset URL/host trust,
  reset throttling, password-change/session policy and privileged-account MFA.
- Positive: a valid test recovery completes once and intended login works afterward.
- Negative: reused, expired, modified and wrong-account tokens fail; concurrent
  redemption cannot reset twice; responses do not reveal account existence.
- Pass evidence: test-account lifecycle and before/after session behavior.

## 18 — Uploads and retrieval
- Inspect: extension/MIME/content checks used together, size/count/decompression
  limits, generated names, storage permissions, quarantine/scanning when relevant,
  execution isolation and safe download headers. Signature bytes alone are insufficient.
- Positive: an authorized user uploads and retrieves an allowed benign file.
- Negative: mismatched content, executable/active formats outside policy, traversal
  names, oversized safe fixtures and unauthorized retrieval fail without leaving
  public/executable content. No malware or decompression bombs are necessary.
- Pass evidence: both upload and download policy/results, storage access and cleanup.

## 19 — Payments, prices and webhooks
- Inspect: server-derived product/price/currency/quantity, order/customer binding,
  provider-specific webhook authenticity, original body where required, event
  identity/deduplication, replay window, retries, ordering and atomic state transitions.
- Positive: one authorized sandbox payment event produces one intended fulfillment.
- Negative: client price/currency/order changes, forged or modified notifications,
  duplicates, concurrent duplicates, replays and out-of-order events cannot create
  duplicate credit/fulfillment or mark the wrong order paid. Browser success is not proof.
- Pass evidence: provider contract, sandbox events and persisted order/effect counts.
  Apply the provider's actual verification scheme; do not assume every provider
  signs the same raw body or timestamp.

## 20 — Production errors and exceptions
- Inspect: deployed debug flags, generic responses, protected diagnostic logs,
  error boundaries, transaction rollback and fail-closed authorization.
- Positive: an intended operation and its documented recoverable error behave correctly.
- Negative: controlled validation/internal/auth-provider errors reveal no secrets,
  paths or traces and do not grant access or leave partial unauthorized changes.
- Pass evidence: observed responses/state plus environment; development behavior
  alone cannot establish production configuration.

## 21 — Vulnerable dependencies
- Inspect: relevant manifests/locks, resolved versions, advisory freshness,
  transitive/build/runtime exposure and provider-supported remediation.
- Positive: the installed auditor processes the intended lockfile successfully.
- Negative: an offline synthetic vulnerable-package fixture, where supported by the
  auditor, is detected; malformed input/advisory outages are reported as gaps.
- Pass evidence: command/version/time/exit status and parsed results. Audit exit
  codes indicating findings are not crashes; successful tool execution is not proof
  that every dependency is safe. Do not update packages during audit.

## 22 — Unnecessary dependencies
- Inspect: direct imports, dynamic imports, plugins, scripts, platform/optional
  features and build configuration; analyzer suggestions are not removal authority.
- Positive: trace a necessary package to an actual supported workflow.
- Negative: challenge an apparently unused package against dynamic/optional paths
  before recommending removal; prepare regression cases covering those paths.
- Pass evidence: usage analysis and stated limits. Removal/build/regression tests
  belong to a separately authorized change phase; never report them as executed here.

## 23 — Exposed private files
- Inspect: web roots, proxy rules, deployment artifacts and storage for internal
  config, .git, backups and dumps. Check SPA fallback behavior and alternate hosts.
- Positive: intended public assets remain accessible.
- Negative: synthetic private canary files cannot be retrieved through authorized
  test routes, encodings or storage paths; a 200 SPA shell is not a leak, and a
  403 for one path is not proof that other paths are protected.
- Pass evidence: response classification/content checks without printing real secrets.

## 24 — Secrets in available Git history
- Inspect: available refs, all historical blobs within scope, ignored/untracked
  files separately, shallow-clone/missing-ref limits and scanner redaction settings.
- Positive: an isolated synthetic repository with a deleted fake credential is
  detected in its older commit by the selected history scanner.
- Negative: a current-tree-only scan must not close historical exposure; missing
  tool/history coverage remains NOT VERIFIED. Do not fetch or validate live keys.
- Pass evidence: scanner/version/flags and refs/commit coverage, never secret values.

## 25 — Credential revocation and replacement
- Inspect: provider/location of each exposure, owner, replacement deployment and
  incident review. Removing text or rewriting history does not revoke credentials.
- Positive: authorized provider/audit records confirm replacement is active.
- Negative: authorized revocation records or controlled provider verification
  confirm the exposed credential no longer works. Do not exercise a leaked key.
- Pass evidence: redacted provider record references and deployment identity;
  proposed rotation is pending, not performed. N/A needs evidence of no relevant
  exposure in a sufficiently assessed scope, not simply zero regex matches.

## 26 — Additional OWASP/ASVS risks
- Inspect: use the stable ASVS release recorded in `sources.md` as a requirements
  baseline, with a justified risk level and selected applicable requirements.
  Cover SSRF/egress, traversal, deserialization, cryptography, MFA/session lifecycle,
  business logic/races, least privilege, supply chain/CI and relevant recovery/backup
  controls; add AI/agent risks only if the application actually includes them.
- Positive: each selected requirement has design and implementation evidence.
- Negative: design bounded, isolated abuse cases per relevant trust boundary.
  For SSRF include redirect destinations and DNS/address changes using controlled
  local fixtures, plus IPv4/IPv6 and egress policy; do not probe real metadata services.
- Pass evidence: per-requirement status and verified IDs or named chapters if exact
  IDs are unavailable. A generic "OWASP checked" cannot pass. Framework version
  freshness and runtime evidence remain explicit. Do not claim complete ASVS compliance.

## 27 — Evidence, retesting and closure
- Inspect: every control row, finding linkage, environment, commands, expected vs
  actual results, gaps, owner and priority. Distinguish the audit from later repairs.
- Positive: every executed check has reproducible evidence; each closed finding
  has an identified change and successful retest, including legitimate behavior.
- Negative: unexecuted tests, a written fix, missing runtime access or risk
  acceptance alone cannot become OK/CORRECTED AND REVERIFIED.
- Pass evidence: report completeness for the audit; correction closure is a separate
  field and stays pending until authorized fixes and retests actually occur.
  Record accepted risk with approver/reason; do not turn accepted failures into passes.
