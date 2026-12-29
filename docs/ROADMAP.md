# Roadmap

This file is the dated decision record for awesome-agent-trust and the place
where planned changes to the list, the validation tooling, and the review
process are held. This project has no versioned releases (see
[SECURITY.md](../SECURITY.md)), so nothing else preserves that history.

[Editorial follow-up](#editorial-follow-up) points to open listing questions.
[Future considerations](#future-considerations) records deferred improvements.
[Closed Items](#closed-items) describes past changes and their rationale.
[Current Automation State](#current-automation-state) describes the automation
in use today.

Dates in this file reference the two machine-readable state files they
affect: the `reviewed` date in `.github/advisory-baseline.json` and the
`review_after` dates in `.github/repo-exceptions.json` act as the tick
marks for the [Review Cadence](#review-cadence) below.

## Directive

Review the roadmap and [maintenance guide](MAINTENANCE.md#maintenance-directive)
before and after every meaningful action, including merges. Edit the roadmap
when a decision, planned change or review cadence changes. Move completed work
out of future considerations and record the date and rationale. Link earlier
decisions when superseding them. Keep individual listing outcomes in the
[review log](reviews/README.md#follow-up-log). Skip duplicate history entries
when the decision and operating guidance remain accurate.

## Current Automation State

As of 2026-12-29, two workflows and Dependabot run from `.github/`.
The [file inventory](MAINTENANCE.md#file-inventory) covers the workflow
files, executable scripts and imported modules. See the [maintenance commands](MAINTENANCE.md#maintenance-commands)
for usage and access requirements. Update both guides when automation changes.

| Automation                 | Trigger                                                                               | What it does                                                                                                                                                                                                                                                                                                                        |
| -------------------------- | ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `validate.yml` — 3 jobs    | push to main · PR to main · weekly cron `17 6 * * 1` (Mon 06:17 UTC) · manual dispatch | `awesome-lint` checks list format and local links; `validate-repos.py` checks changed PR GitHub entries or all entries on full runs, plus list-wide ordering and configuration; `secret-scan` runs Gitleaks. Non-GitHub entry links remain advisory. |
| `dependency-freshness.yml` | weekly `30 6 * * 1` · manual dispatch                                                 | `report-action-freshness.py` checks pinned Actions (`@sha # vN`), `report-external-links.py` reports non-GitHub README-link health, and `report-advisory-triage.py` summarizes signal counts and exception-review dates. Reports write to the workflow summary; report scripts fail only on incomplete execution. Full repository validation/advisory drift runs in `validate.yml` (including weekly schedule) to avoid a duplicate scan. |
| `dependabot.yml`           | weekly (GitHub-managed)                                                               | Opens PRs for out-of-date github-actions and npm dependencies                                                                                                                                                                                                                                                                       |

The [proposal form](../.github/ISSUE_TEMPLATE/project-proposal.yml) asks for
category and component evidence. The [PR template](../.github/pull_request_template.md)
separates maintenance work from the one-project checklist.

Intentional automation gaps (not currently planned for implementation):

- **Advisory state** — maintainers review baseline and exception changes manually.

As of 2026-12-29, required PR checks cover format, repository validation, and
secret scanning. Branch protection applies to administrators. GitHub requires
resolved review conversations but no approving review for this solo-maintainer
repository. Community reviews follow the [maintainer procedure](MAINTENANCE.md#community-pr-review).
Contributors need not update a branch just because `main` advanced.
Dependency freshness and advisory drift are reported weekly, and the `LOW_STARS` audit
runs with `--baseline-audit`. Retention and waiver decisions remain
maintainer-made. A maintainer can run
`verify-repository-settings.py` locally to check branch-protection drift; it
uses an existing authenticated GitHub CLI session and makes no changes.
The weekly report checks non-GitHub README links; its advisory-triage summary
reads local state without a token, commit, pull request, or state-file changes.
GitHub Actions settings require full-SHA action references and permit only
`actions/checkout`, `actions/setup-node`, and `gitleaks/gitleaks-action`.

See the [exit-code contract](MAINTENANCE.md#exit-code-contract) for exceptions
to the usual 0 clean, 1 finding and 2 incomplete convention. A repository
API failure returns 1 in normal validation and 2 during the quarterly audit.
Weekly reports return 0 for advisory findings, including unknown results for
individual links or Action pins. Unreadable inputs fail the reporting job.

## Editorial follow-up

The [December reconciliation](reviews/README.md#2026-12-29-reconciliation)
accounts for all 25 signals outside the baseline. The A2A collection
includes general agent examples alongside protocol resources.
The [December advisory review](reviews/2026-12-29-advisory-review.md#proposed-actions)
identified priority questions about licensing, implementation and listing
accuracy. The [eligibility register](reviews/README.md#eligibility-register)
tracks each priority finding. Follow the [five remaining upstream requests](reviews/README.md#december-2026-findings)
for replies and review dates.
The [license review](reviews/2026-12-29-license-review.md) assessed all 15
`UNKNOWN_LICENSE` results. Follow the [five additional requests](reviews/README.md#new-license-questions)
for replies on the same review dates. The [ops0 correction](https://github.com/CodeSigils/awesome-agent-trust/pull/126)
distinguishes the client from the validation service.
The [editorial reassessment](reviews/2026-12-29-editorial-reassessment.md) closed the
Binance wording question. Revisit the skills tracker at monthly triage
and Soloknuckle when the contributor revises the submission.

Use the [reply and license checks](MAINTENANCE.md#recheck-replies-and-license-changes)
for each active case. [Verify the recipient](MAINTENANCE.md#verify-a-clarification-mention)
when requesting clarification. Verify disputed claims with maintainers before deciding contested
removals. Keep new signals visible pending the remaining decisions. Track outcomes in the
[follow-up log](reviews/README.md#follow-up-log).

## Closed Items

Preserve past decisions. When a later change supersedes one, add a dated
entry and link it to the earlier decision.

- 2026-12-29: choose the [MCP authorization specification](reviews/README.md#foundation-profile-correction)
  for the standards section after the directory author clarified its scope.
- 2026-12-29: keep the two weekly workflows and move validation to 06:17 UTC
  for a [four-Monday trial](research/2026-12-29-ci-and-maintenance-costs.md#weekly-schedule-trial).
  Allow independent reports to finish after a failed report and disable
  checkout credential persistence because subsequent Git operations are local.

- 2026-12-29: retain the two weekly workflow schedules. Use the
  [maintainer review routine](MAINTENANCE.md#review-cadence) to follow up
  on open questions. Reconsider automated editorial reminders if missed
  reviews become recurring and due dates can be read reliably.

- 2026-12-29: track all seven priority findings individually. Limit Cullis
  to its separately licensed SDK and [correct the profile assessment](reviews/README.md#foundation-profile-correction).
- 2026-12-29: keep weekly reports usable when a link has an invalid host or
  the GitHub tag response is malformed. Record the affected row as unknown.
- 2026-12-29: clarify DID control and the draft status and scope of ERC-8004.
  The [review log](reviews/README.md#follow-up-log) links both decisions.
  The external destinations remain subject to manual review.
- 2026-12-29: establish [dated listing reviews](reviews/README.md) and link
  license texts from [the criteria](../CRITERIA.md#software-licensing).
  Keep eligibility decisions and registry changes separate from assessments.
- 2026-12-29: split regression tests by responsibility and share script loading.
  Keep standard unittest discovery and the existing CI commands.
- 2026-12-29: use Python 3.11 UTC and ISO timestamp support, matching the
  existing test suite minimum. Keep Ruff as a maintainer audit.
- 2026-12-29: reject non-public repositories, validate API metadata before
  scoring and match repository identities case-insensitively across audits.
  Treat malformed protection data as a failed verification.
- 2026-12-29: share HTTP(S) GitHub parsing across full and PR scans, flag
  unsupported entry destinations and exclude our contributor graph from
  project counts. Distinguish unlisted baseline records from star gains and
  unavailable projects. Verify linear history and resolved conversations
  in the read-only settings check. Keep live scans in `validate.yml` and
  the three advisory reports in `dependency-freshness.yml`.

- 2026-12-29: use OSI approval for [software eligibility](../CRITERIA.md#software-licensing)
  and SPDX for identification. The ISC versus MIT discrepancy in
  [PR #98](https://github.com/CodeSigils/awesome-agent-trust/pull/98#issuecomment-8185741724)
  illustrated why reviewers must check the actual terms. Keep examples
  non-exhaustive and review component scope manually. License detection
  remains advisory, with no automated allowlist or retrospective removals.

- 2026-12-29: document how maintainers verify project claims, communicate
  decisions and follow up on community submissions. Distinguish editorial
  approval from CI eligibility so that a green check does not obscure
  requested corrections. Keep disclosures optional and avoid unnecessary
  branch updates. No new automated checks or protection changes.

- 2026-12-29: retire the [unlisted Xucion record](reviews/2026-12-29-advisory-review.md#unlisted-baseline-record)
  from the LOW_STARS baseline after verifying [PR #100](https://github.com/CodeSigils/awesome-agent-trust/pull/100)
  and the Memory Vault design below. The audit found 38 listed projects
  still below the threshold and none that crossed it. The baseline now
  contains 63 signals. No new signals or waivers were added.

- 2026-12-29: remove `Xucion/TEE-backed-Private-Memory-Layer-for-Agents`
  after the [full scan](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52520375210)
  failed and both GitHub and its API returned 404. The
  [follow-up review](https://github.com/CodeSigils/awesome-agent-trust/pull/100#issuecomment-8185609923)
  confirmed shared history and authorship after the initial review missed it.
  The same owner's [Memory Vault design](https://github.com/Xucion/Memory_Vault/blob/cad1cbbe50e8e66c932c48dfadeb7522e3f03a15/docs/DESIGN.md)
  describes simulated attestation with Gramine Direct. SGX and RA-TLS remain
  future work, so the prototype cannot substantiate the original listing.

- 2026-12-12: update the pinned setup-node action from v7.1.0 to v7.2.0 after
  review and passing required checks; keep Node 24 and npm caching unchanged.

- 2026-12-02: remove `GoPlusSecurity/agentguard` after GitHub returned 404 and
  no public successor was verified. The unavailable entry caused a hard failure
  in the 2026-11-30 scheduled repository validation; a 404 does not establish
  why the repository is unavailable. Reconsider the listing if its public
  source or a verified successor becomes available.

- 2026-12-02: scope pull-request GitHub repository checks to added or changed
  entries and newly introduced URLs, comparing the exact event base SHA.
  Existing broken links remain visible in full scheduled and main-branch scans
  without blocking unrelated contributions; missing base data fails closed.

- 2026-11-09: renew the `capiscio/capiscio-rfcs` exception for `LOW_STARS` and
  `NO_LICENSE` through 2027-05-09. The public, non-archived specification
  repository remains directly relevant through approved AGCP, trust-policy,
  and agent-identity RFCs; its licensing remains unresolved, so the narrow
  exception remains the evidence record rather than an automatic acceptance.
- 2026-10-27: fix two report-path defects identified by review. Advisory
  triage now exits 2 when it cannot read its state files, matching the shared
  incomplete-run contract, and external-link monitoring closes `HTTPError`
  responses. Regression coverage exercises both paths.

- 2026-10-27: pin every repository-managed GitHub Actions job to
  `ubuntu-26.04`. GitHub's hosted runner image project lists that exact x64
  label as generally available; this replaces the temporary `ubuntu-latest`
  migration decision of 2026-10-20 and removes the `RUNNER_X86_64` override so
  every repository-managed workflow has the same explicit operating-system
  baseline.

- 2026-09-14: Gitleaks runs as a third `validate.yml` job (SHA-pinned,
  `contents: read`). Push scans run after commits reach GitHub; they cannot
  prevent initial exposure or guarantee that all secrets are detected.
- 2026-09-14: malformed exception values and timezone-free timestamps now
  produce validation errors; freshness reporting retains diagnostics and
  fails on hard validation errors or crashes. Soft advisories remain non-blocking.
- 2026-09-15: branch protection now requires `awesome-lint`,
  `validate-repos`, and `secret-scan`, including for administrators.
- 2026-09-15: add a read-only, maintainer-run branch-protection verifier; it
  requires no repository secret, scheduled workflow, commit, or pull request.
- 2026-09-15: add weekly advisory monitoring for non-GitHub README links;
  remote failures are reported but never block a merge.
- 2026-09-15: add token-free advisory triage reporting with overdue exception
  review status; state files remain human-maintained.
- 2026-09-15: remove the independent-approval requirement for the solo
  maintainer while retaining required CI and administrator enforcement.
- 2026-09-15: enforce SHA-pinned GitHub Actions at the repository level.
- 2026-09-15: restrict GitHub Actions to the three action sources currently
  used by repository workflows.
- 2026-09-15: clarify quarterly evidence rules for baseline and exception edits.
- 2026-09-15: audit Python scripts with Ruff; retain static-quality checks as
  optional until configuration and dependency cost are justified.
- 2026-09-27: fix external-link extraction for badge-wrapped links; the weekly
  report previously missed 2 of the 6 non-GitHub README links while reporting
  two badge images as if they were links, because the destination pattern
  stopped at a nested image's closing bracket. Image destinations are now
  excluded by suffix, and both behaviours are covered by regression tests. A
  golden test over the real `README.md` additionally pins the exact set of six
  non-GitHub links, so an extractor that drops or invents one fails even when
  the synthetic fixtures still pass.
- 2026-09-27: adopt one exit-code contract across the check scripts — 0 clean,
  1 findings, 2 could not run. CPython already exits 1 on an uncaught
  exception, so a crash and a real finding were previously indistinguishable in
  CI. `validate-repos.py` and `check-markdown-links.py` now preflight their
  required inputs and report an unreadable or undecodable file as exit 2 with
  `COULD NOT RUN` / `COULD NOT CHECK` rather than crashing or counting it as a
  finding. `verify-repository-settings.py` already matched; the advisory report
  scripts keep a hard `return 0` by design. No workflow edit was needed,
  because both gating scripts run as bare `run:` steps where any nonzero code
  fails the job.
- 2026-09-27: cover `report-action-freshness.py`, the last script in
  `.github/scripts/` with no test binding, with ten regression tests over tag
  resolution and report rendering. Writing them exposed that the script read
  each workflow with an unguarded `read_text(encoding="utf-8")`, so an
  undecodable file raised out of `main()` and exited `1` — the same
  crash-versus-finding collision the exit-code contract exists to prevent, and
  a claim the contract section made was therefore false. An unreadable workflow
  is now listed under `COULD NOT CHECK` and the script exits `2`, keeping the
  rows it did resolve visible. The contract section now also records that
  `unittest` keeps its own exit scheme including the `1` collision, and that an
  advisory script can never fail on a finding but still fails on a crash —
  which is why the weekly workflow carries no `continue-on-error`.
- 2026-09-27: cover the settings verifier's public entry point and unreadable
  advisory triage inputs. The tests mock authentication and API responses.
- 2026-09-27: close the remaining entry-point coverage gaps and rename this
  section to `Closed Items`, since it holds no pending work and its own name was
  the last thing still promising otherwise. `report-external-links.py` read
  `README.md` with an unguarded `read_text(encoding="utf-8")`, so a non-UTF-8
  README raised out of `main()` and exited 1 — the same collision the exit-code
  contract exists to prevent, and a claim the contract section made was
  therefore false. It now exits 2 with a `COULD NOT CHECK` line, because
  reporting zero links would assert the list has no external links. Two
  `main()` tests cover that, and a third test asserts the maintenance guide's
  file inventory matches `.github/scripts/`, so the inventory cannot drift out of
  sync silently. The 2026-10-27 update added direct `main()` coverage for
  unreadable advisory state files; remaining defensive branches and the
  entry-point measurement boundary are recorded in
  [CODE-COVERAGE.md](CODE-COVERAGE.md).
- 2026-10-20: add the mixed-license clarification to the README adoption
  disclaimer — some entries cover a public protocol or open component within
  a mixed-license project, and readers should check the linked project's
  licensing materials before adopting or reusing any implementation.
- 2026-10-20: make star counts advisory-only in the contributor policy. A
  sub-five-star repository is a secondary advisory signal for reviewers, not
  an eligibility gate or an exception trigger: contributing.md no longer
  requires a `.github/repo-exceptions.json` request for sub-5-star
  submissions, CRITERIA.md states the same, and supporting evidence is
  invited when useful rather than demanded. Exceptions remain the mechanism
  for genuine policy departures such as licensing or standards-only
  destinations.
- 2026-10-20: review Dependabot's current official documentation against this
  repository's setup and expand MAINTENANCE.md's dependabot section
  accordingly. Version updates stay weekly and ungrouped — one npm devDep and
  low Actions churn do not justify grouping — while repository-level security
  updates are recorded as a separate enabled system with their own fixed
  pull-request limit, and the alert and pull-request lifecycle rules now
  govern the weekly review. Observed gap retained for watching: security
  updates are enabled but have never opened a pull request here, so the
  `http-cache-semantics` advisory was fixed manually.
- 2026-10-20: keep `ubuntu-latest` instead of pinning during GitHub's
  24.04-to-26.04 `latest` migration (rolling out 2026-10-19 to 2026-11-19).
  Toolchain versions are pinned independently — `setup-node` is SHA-pinned
  with an explicit Node 24 and gitleaks runs as a pinned action — so only the
  image floats, and the `RUNNER_X86_64` repository variable remains an
  instant fallback to `ubuntu-24.04` without a workflow edit. Reassess only
  if GitHub announces ubuntu-24.04 deprecation, which its support policy ties
  to the next Ubuntu GA release; no such announcement existed on 2026-10-20.
- 2026-10-20: enable GitHub's repository-level code-security features —
  private vulnerability reporting, CodeQL default setup for GitHub Actions
  and Python (default suite; pushes, pull requests, and a weekly schedule;
  alerts only, no new required check), and malware alerts — and confirm
  secret scanning with push protection already on. MAINTENANCE.md records
  the resulting posture in its code security settings section. These are
  platform settings rather than workflow changes, so branch protection and
  the required-check contract are untouched.
- 2026-10-26: remove `arian-gogani/nobulex` after GitHub returned HTTP 451
  (`Repository access blocked`, DMCA) to authenticated API requests. The
  validator correctly fails closed on unavailable repositories, so retaining
  the entry would prevent complete validation of unrelated pull requests.
- 2026-10-30: create `docs/CODE-COVERAGE.md` as the research-first register for
  coverage evidence, official guidance, and test-quality decisions. Move the
  coverage rationale out of MAINTENANCE, link the register from
  MAINTENANCE/AGENTS/contributing, and record the 109-test, 99% branch-mode
  baseline. The same change hardens the Action-freshness fixture and regex,
  adds targeted tests for previously unmeasured failure paths, and removes a
  time-dependent test.

## Engineering research

The [December assessment](research/2026-12-29-maintenance-architecture-and-sustainability.md) establishes a baseline for
[open investigations](research/2026-12-29-maintenance-architecture-and-sustainability.md#research-priorities).
The [30-day follow-up](research/2026-12-29-ci-and-maintenance-costs.md) found a median
32-second gap across 40 comparable PRs. Retain the current review procedure,
routine update groups and lint checks. If delays recur, measure reviewer
readiness. Revisit validator boundaries when classification logic needs
another caller. Python remains in use. Go feasibility depends on a recurring problem and
[comparative evidence](research/2026-12-29-maintenance-architecture-and-sustainability.md#go-feasibility).
No language migration, new automation or shorter merge procedure is approved.

The [19-list comparison](research/2026-12-29-awesome-list-comparative-assessment.md)
supports retaining PR-scoped validation and manual license review.
The [governance review](research/2026-12-29-governance-and-maintainer-review.md)
led to [continuity guidance](MAINTENANCE.md#continuity-exercise), a
[reconsideration procedure](MAINTENANCE.md#conflicts-and-reconsideration)
and [nullable identifier tests](CODE-COVERAGE.md#issue-register).
Keep the existing eligibility rules and required checks. At the next review,
check ten consecutive decisions for traceability and look for repeated
requests for missing component evidence.

**Open owner decision.** Confirm a monitored private conduct channel and a
consenting alternate for complaints involving the owner. Verify both routes
before publishing them in the [conduct policy](../CODE_OF_CONDUCT.md#enforcement).
GitHub's platform reporting process does not provide project-level triage.

**Branch rules.** Retain the PR-only working rule. GitHub supports
[requiring a PR without an approval](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-a-pull-request-before-merging).
This would preserve the single maintainer's ability to merge their own
work. Before enabling it, verify the existing checks, fork and Dependabot
paths and administrator recovery. No change to live protection is part of
this review.

## Future considerations

These are deliberately deferred improvements, not current CI failures. Each
should be scoped, configured, and reviewed before implementation. None has an
owner, target date, or acceptance criteria yet; assigning those is part of
formally promoting an item into planned work.

1. **External-link scope.** Non-GitHub list entry links are now flagged as
   advisory soft signals (`UNVALIDATED_HOST` / `UNVALIDATED_LINK`), and the
   four standards links (A2A, ERC-8004, W3C x2) were baselined on 2026-09-23.
   Machine checks for recognized non-GitHub code hosts are deferred until a
   real submission needs them; website-only links stay under manual review.
   The weekly reporter checks only README links. The 2026-12-29 review
   found seven non-GitHub destinations there and additional external links in
   [maintenance](MAINTENANCE.md) and [coverage](CODE-COVERAGE.md). The README
   count rose to eight with the MCP replacement. Keep documentation
   monitoring deferred. If revisited, evaluate [lychee](https://github.com/lycheeverse/lychee)
   as an advisory check on tracked documents and avoid duplicating GitHub API
   validation.
2. **Scheduled settings verification.** The read-only branch-protection
   verifier supports local and handover reviews. Automating it would require
   a separately managed credential with repository-administration read access;
   do not add one unless the benefit outweighs that operational risk.
3. **Python static quality checks.** Consider pinned Ruff and optionally mypy
   or pyright for the standard-library scripts. This is optional while the
   scripts remain small and are covered by tests.
### Security tightening under consideration

These security improvements are also deferred considerations, not evidence of
a current compromise or CI failure:

- **Static analysis.** CodeQL default setup now covers GitHub Actions and
  Python with alerts only (enabled 2026-10-20); consider Ruff or another
  focused analyzer if the standard-library Python scripts grow beyond
  their current scope.
- **Settings verification.** The manual check covers required contexts,
  strictness, administrator enforcement, linear history and resolved
  conversations. Scheduling, Actions restrictions and permissions remain
  possible extensions.
- **Scope and external destinations.** Keep the non-endorsement boundary
  explicit and consider separate monitoring or review for external links and
  listed projects, which this repository does not security-audit.
- **Operational response.** Document named ownership, backup coverage, and
  secret-rotation steps so response does not depend on informal maintainer
  knowledge.

## Review Cadence

| Cadence                      | Action                                                                                                                                                                                                                                                                                                                      |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Weekly | [Verify scheduled runs](MAINTENANCE.md#check-scheduled-runs). Review validation failures and advisory changes, pinned Actions, external links, exception deadlines, CodeQL alerts and open Dependabot PRs. |
| Weekly | Check active clarification threads and related PRs for replies or changed evidence. Follow [API recovery guidance](MAINTENANCE.md#github-api-limits-during-review) if coverage is incomplete. |
| Monthly | Review new and overdue signals, unresolved findings, responses and corrections in the [review index](reviews/README.md). |
| Monthly                      | Run `verify-repository-settings.py` from an authenticated maintainer session; investigate any reported branch-protection drift                                                                                                                                                                                               |
| Quarterly | [Reconcile all advisory signals and exceptions](MAINTENANCE.md#listing-reviews). Check star gains, unlisted entries and waiver dates. Update state only with authorization. |
| Every six months | Compare maintenance costs, CI waits and dependency churn with the [engineering baseline](research/README.md). Next review 2027-06-29 or earlier on a material change. |
| Annually | Reassess inclusion, licensing and claim accuracy for every listing, including unflagged entries. |
| Event-driven | Recheck affected listings after a substantive reply, relevant release, changed license text or packaging, ownership transfer, archival, destination change or credible complaint. |
| On PRs with advisory signals | Advisory signals are non-blocking; invite supporting evidence from the contributor when useful (for example package-registry downloads) under the advisory-only star policy in contributing.md                                                                                                                                       |

Last reviewed: 2026-12-29.

<!-- Revision history:
- 2026-12-29: make recipient verification explicit for authorized clarification requests.
- 2026-12-29: separate maintenance submissions, keep case evidence in the
  review log, document conflicts and record the complexity baseline.
- 2026-12-29: flag blank or null SPDX identifiers and reject malformed fields in populated objects.
- 2026-12-29: add peer evidence and record open governance and metadata questions.
- 2026-12-29: record the 30-day CI comparison and dependency and validator findings.
- 2026-12-29: reconcile the scan with pending requests and narrow the A2A description.
- 2026-12-29: record engineering research questions and a six-month reassessment.
- 2026-12-29: link the script inventory and command access requirements.
- 2026-12-29: link the weekly run checks and record the decision to keep
  editorial reminders out of scheduled workflows.
- 2026-12-29: add weekly thread review and event-driven checks for changed
  terms and releases, including changes that preserve a license label.
- 2026-12-29: link five additional license requests and close the ops0 wording question.
- 2026-12-29: close the obsolete Xucion baseline item separately from listing decisions.
- 2026-12-29: record the unidentified-license assessment and pending component questions.
- 2026-12-29: link the targeted reassessment and distinguish pending decisions.
- 2026-12-29: record the first advisory scan for GitHub NOASSERTION.
- 2026-12-29: link the six clarification threads and review dates.
- 2026-12-29: link project-level review outcomes and outstanding eligibility work.
- 2026-12-29: reconcile workflow scope, report failure handling, external
  link inventory and completed verifier coverage with the maintenance guide.
- 2026-12-29: record both standards corrections in the review log.
- 2026-12-29: record periodic and event-driven reviews and open editorial work.
- 2026-12-29: record test suite organization.
- 2026-12-29: record the Python maintenance audit.
- 2026-12-29: record visibility, response validation and identity fixes.
- 2026-12-29: reconcile URL selection, baseline lifecycle, workflow scope
  and the expanded manual protection audit
- 2026-12-29: record software licensing criteria and the ISC review precedent
- 2026-12-29: record contributor review practices and correct the Xucion
  lineage finding while retaining the original removal decision
- 2026-12-29: record the unavailable Xucion entry and replacement review
- 2026-12-12: record the reviewed setup-node action update; automation scope
  and required checks are unchanged
- 2026-12-02: record removal of the unavailable GoPlus AgentGuard entry and
  the evidence boundary; automation and advisory state unchanged
- 2026-12-02: record PR-scoped repository validation and retained full scans
- 2026-10-30: create docs/CODE-COVERAGE.md as the research-first register for
  coverage evidence and test-quality decisions, link it from
  MAINTENANCE/AGENTS/contributing, and record the 109-test, 99% branch-mode
  baseline; update the stale advisory-triage coverage note
- 2026-10-27: record the advisory-triage incomplete-run exit fix and
  external-link HTTP-error cleanup, with direct regression coverage
- 2026-10-27: replace the temporary `ubuntu-latest` migration policy with an
  explicit `ubuntu-26.04` pin for every workflow job and remove the runner
  override from maintenance guidance
- 2026-10-26: remove the DMCA-blocked `arian-gogani/nobulex` entry so the
  required repository validator can complete; record the evidence and
  decision in Closed Items
- 2026-10-20: enable private vulnerability reporting, CodeQL default setup (GitHub Actions + Python, alerts only), and malware alerts, confirm secret scanning with push protection, record the posture in MAINTENANCE.md, and update the static-analysis consideration to reflect that CodeQL is now active
- 2026-10-20: record the Dependabot documentation review (MAINTENANCE section expanded, security-update pull-request gap noted) and the ubuntu-latest 26.04 migration decision — stay on latest with RUNNER_X86_64 as the pin fallback; add open Dependabot pull requests to the weekly cadence row
- 2026-10-20: make star counts advisory-only in the contributor policy, reword the advisory-signal cadence row accordingly, and add the README mixed-license disclaimer clarification
- 2026-10-17: remove the deleted trailingai/trailing entry (HTTP 404), clear its LOW_STARS baseline row, and reconcile the maintenance guide's advisory counts
- 2026-09-27: rename `Open Items` to `Closed Items` now that it holds no pending work, record why `report-advisory-triage.py` stays uncovered on purpose, and guard the external-link reporter's README read as exit 2
- 2026-09-27: make the roadmap a dated record rather than a queue — reframe the header and the Directive around retaining completed entries, refresh the stale `Current Automation State` anchors, and scope the untested `verify-repository-settings.py` entry point as deferred work
- 2026-09-27: cover the Action-freshness reporter, report an unreadable workflow as exit 2 instead of a crash, and record the test suite's own exit scheme in the exit-code contract
- 2026-09-27: record the shared exit-code contract (0 clean, 1 findings, 2 could not run) and the required-input preflight that gives exit 2 a meaning
- 2026-09-27: record external-link extraction fix; answer the external-link scope item by measurement and record [lychee](https://github.com/lycheeverse/lychee) as evaluated and not adopted
- 2026-09-23: baseline standards entry links and defer Layer-2 code-host machine checks
- 2026-09-23: note entry-link validation and criteria updates (PRs #31/#32) and KeyDrift rejection (#30)
- 2026-09-20: remove unavailable AffixIO and AINRP entries, reconcile the advisory baseline, and revisit the roadmap
- 2026-09-14: completed medium audit fixes for input handling, report failure propagation, and accurate security documentation
- 2026-09-14: initial roadmap; implemented items 1-4 + backlog (scheduled report, triage rule, baseline-audit, threshold constant)
- 2026-09-14: added open item 1 (automated secret scanning on PRs) after security review; expanded .gitignore credentials patterns and added .env.example
- 2026-09-14: implemented open item 1 (gitleaks in validate.yml); roadmap fully implemented
- 2026-09-14: added MAINTENANCE.md as the per-file automation reference, linked from Current Automation State
- 2026-09-14: recorded deferred considerations for external links, repository settings, Python quality, advisory triage, and direct-push governance
- 2026-09-14: clarified intentional automation gaps and that future considerations have no owner, target date, or acceptance criteria until promoted to planned work
- 2026-09-14: recorded deferred security-tightening considerations for static analysis, settings verification, governance, scope monitoring, and secret response
- 2026-09-14: added secret-scan hard-failure and required-check enforcement consideration
- 2026-09-15: require secret-scan in branch protection and apply protection to administrators
- 2026-09-15: add manual, read-only branch-protection verification without a repository token or scheduled repository changes
- 2026-09-15: add weekly advisory monitoring for non-GitHub README links without tokens or repository churn
- 2026-09-15: use the first external-link report to replace the stale Google-hosted A2A documentation URL
- 2026-09-15: update the automation inventory for advisory external-link monitoring
- 2026-09-15: classify external 403 and other non-404/410 responses as unknown rather than broken
- 2026-09-15: remove the independent-approval requirement for the solo maintainer
- 2026-09-15: clear the resolved nmcitra/ktp-rfc LOW_STARS baseline entry and reconcile maintenance state facts
- 2026-09-15: enforce GitHub Actions SHA pinning
- 2026-09-15: restrict GitHub Actions to the current checkout, setup-node, and gitleaks sources
- 2026-09-15: reconcile criteria and roadmap wording with all freshness reports
-->
