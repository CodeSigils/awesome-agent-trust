# Governance and maintainer workload review

29 December 2026 · [Reviewed revision](https://github.com/CodeSigils/awesome-agent-trust/tree/9d9b4b0ccb919736f918ba567990ea469cdb20b1) · [Peer evidence](2026-12-29-awesome-list-comparative-assessment.md)

**First make confidential reporting and continuity workable for a single
maintainer.** A mandatory second approval today could stall routine work.
For disputed decisions, make the evidence and the route to reconsideration
easy to find. The findings below are proposals. They confer no access,
appoint no reviewer and make no promises to contributors.

## 1. Private conduct reports lack a dependable destination

The [conduct policy](../../CODE_OF_CONDUCT.md#enforcement) sends reporters
to the [owner profile](https://github.com/CodeSigils). The public profile
exposed a website but no public email or social account in the API check.
I could not verify a designated private conduct-reporting method or a
different recipient for a complaint involving the owner. An indirect
route can leave someone unsure who will receive sensitive information.

**Owner decision.** Choose a monitored private contact and a consenting
alternate for cases involving the primary recipient. Identify who receives
reports, how conflicts are handled and what confidentiality limits apply.
Verify the route while signed out before publishing it. Avoid time guarantees
unless a backup can meet them. [Open Source Guides](https://opensource.guide/code-of-conduct/)
explains why a reporter needs a private route and a known recipient.

Keep cases separate. A factual listing disagreement can use the
[existing review process](../../contributing.md#reassessment-after-inclusion).
Private vulnerability reporting was enabled for [security incidents](../../SECURITY.md#reporting-a-vulnerability).
For platform abuse, [GitHub's reporting process](https://docs.github.com/en/communities/maintaining-your-safety-on-github/reporting-abuse-or-spam)
is available independently. Neither channel should be presented as a general
project conduct inbox. Never put personal conduct evidence in the public
listing register.

## 2. One account carries the merge and escalation workload

The [peer sample](2026-12-29-awesome-list-comparative-assessment.md#workload-across-19-peers)
shows 55 incoming PRs. The owner submitted 48, Dependabot submitted two
and five other accounts submitted one each. Of 51 PRs merged in that
window, the same account merged all 51 and authored 44. Forty-three of
the last 50 commits on main were attributed to the owner account.
These counts include a burst of maintenance work and should not be
projected as a steady monthly load. Merge identity cannot tell us how
many people read a change or whether anyone acted improperly.

The access check showed one administrator and no other listed collaborators.
Four of five open PRs were maintainer drafts. [#98](https://github.com/CodeSigils/awesome-agent-trust/pull/98)
was awaiting a contributor revision. Preserve [the existing follow-ups](../reviews/README.md#follow-up-log).
A queue of five does not establish a five-submission backlog.

**Continuity proposal.** Run a handover exercise using the
[existing checklist](../MAINTENANCE.md#new-maintainer-handover).
Ask a willing reviewer to locate an open finding, explain the required
checks and reproduce a decision using only public material. Record where
they got stuck. Grant no access for the exercise. If the owner becomes
unavailable, defer disputed rulings. A reviewer can gather evidence
without authority to merge, administer the repository or read confidential
reports. Revisit delegation after a volunteer accepts a defined role.
See [Leadership and Governance](https://opensource.guide/leadership-and-governance/).

**For a material personal or financial interest**, the deciding maintainer
could name the relationship, invite an uninvolved reader to review the
specific evidence and defer a disputed decision if no one is available.
Apply the same criteria to owner-affiliated and external projects. Keep
[contributor disclosures optional](../../contributing.md#what-to-expect-during-review).
No conflict was established by this study.

For a challenged decision, use one reply in the existing public thread
covering the disputed claim, pinned evidence, relevant criterion, decision
and what would change it. Link a correction in the review log. Do not
promise an independent appeal panel that does not exist. Reopen on
material evidence, including a revised grant, implementation or ownership
record. A lack of response alone does not establish ineligibility.

## 3. Distinguish GitHub enforcement from repository policy

The [agent instructions](../../AGENTS.md#git-workflow--main-is-protected)
require PRs and squash merges. At the reviewed revision they also claimed
direct pushes always fail. The [handover checklist](../MAINTENANCE.md#access-and-settings-checklist)
called PRs preferred. Those descriptions can lead to different decisions.

The live settings showed the following controls on main.

- Three named checks tied to GitHub Actions, administrator enforcement,
  linear history and resolved conversations. Strict up-to-date checks were off.
- No required PR review rule or applicable branch ruleset was returned.
  Default CodeQL covered Actions and Python weekly and on applicable events.
- The [settings verifier](../../.github/scripts/verify-repository-settings.py)
  tests names, strictness, administrator enforcement, linear history and
  conversations. A passing result says nothing about independent approval
  or a universal ban on direct pushes.

Keep the PR-only working rule. [GitHub documents status checks and review requirements separately](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
If stronger platform enforcement is wanted, evaluate a
[PR requirement](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
without requiring another person's approval. Verify owner, contributor,
Dependabot and recovery paths before adopting it. No push was attempted
to test the boundary.

## 4. A license object can lack a usable identifier

The [validator](../../.github/scripts/validate-repos.py) checks for an
absent or empty license and for the literal `NOASSERTION`. GitHub's
[pinned REST schema](https://github.com/github/rest-api-description/blob/969698b2f8d0d511d3ed208a3868d0772d4f5df6/descriptions/api.github.com/api.github.com.json)
references `nullable-license-simple` from `full-repository.license`.
The nested `spdx_id` is required but nullable. An otherwise populated
object with a null ID can therefore pass without a license advisory.

| Mocked license in an otherwise valid public repository | Observed signal |
| --- | --- |
| Null object or empty dictionary | `NO_LICENSE` |
| Object with `spdx_id` equal to `NOASSERTION` | `UNKNOWN_LICENSE` |
| Nonempty object with null, empty, missing or numeric ID | None |
| MIT identifier | None |

A separate GraphQL check of 143 destinations found 108 labeled records,
20 absent license objects and 15 with `NOASSERTION`. None returned a
present object with a null ID. GraphQL cannot prove REST payload parity.
The full validator reported zero hard failures, 25 new and 63 known flags.
No present listing was shown to be misclassified by the null-ID case.

**Recommended next code change.** Extend the [metadata tests](../../tests/test_validate_repos.py)
first. Treat a null or blank identifier on a populated license as
`UNKNOWN_LICENSE`. Decide explicitly whether missing or wrongly typed IDs
are malformed responses under the API error contract. Preserve the existing
empty-object behavior, nonblocking classification for valid unknowns and
manual review even for recognized licenses. Check the [coverage protocol](../CODE-COVERAGE.md#review-protocol)
and document changed semantics with the tests. Do not add a license
allowlist or edit the advisory baseline to hide this condition.

## 5. Reduce repeated work at the point of review

In the last 50 commits, 31 touched MAINTENANCE, 25 touched ROADMAP and
25 touched both. Eighteen of those paired changes touched no Python or
file ending in `.yml`. This measures file overlap,
not hours wasted. [The maintenance directive](../MAINTENANCE.md#maintenance-directive)
and [roadmap directive](../ROADMAP.md#directive) explain why updates travel
together. Preserve both until the owner decides to change them.

| Friction | Smallest experiment | Keep if |
| --- | --- | --- |
| Repeating one listing decision across guides | Review both guides, record case details once in the review log and link them only when procedure or policy changes. | A reader can trace ten consecutive decisions and find the current procedure without conflicting summaries. |
| A maintenance PR faces a listing-only [checklist](../../.github/pull_request_template.md#checklist) | Mark the listing section as conditional and offer a maintenance path covering scope, risk and checks. | Both a one-entry correction and a tooling change can be described without false attestations. |
| A proposal can omit the exact license grant | Ask for the component and a versioned license link when applicable in the [proposal form](../../.github/ISSUE_TEMPLATE/project-proposal.yml) and PR prompt. Allow uncertainty and separate standards. | Fewer clarification rounds are needed without excluding third-party submissions. |

Keep the Python implementation, pinned workflow actions, current validation
scope and weekly reports. The [tests and coverage register](../CODE-COVERAGE.md)
and [CI comparison](2026-12-29-awesome-list-comparative-assessment.md#does-codeql-take-unusually-long-here)
support a focused correction before adding tools or another scheduled job.

## Follow-up on 29 December

The observations above describe the pinned revision. Track changes in the
[test issue register](../CODE-COVERAGE.md#issue-register),
[community review](../MAINTENANCE.md#community-pr-review) for disputed
decisions and the [roadmap](../ROADMAP.md#engineering-research) for
implementation status and outstanding owner decisions.

## Recheck the evidence

Read-only review covered the public guides, templates, review register,
validation and freshness workflows, dependency settings, metadata and
protection checks, test contracts, open PRs and maintainer access. No
third-party code was run. This was a targeted engineering and governance
review, not a fresh eligibility review of every listed project.

- For the file counts, start at `9d9b4b0` and inspect
  `git log -50 --format='%H' --name-only 9d9b4b0`. Count a path once per
  commit. Use the commits API at the same SHA for account attribution.
- Use the peer method for PRs. For access, inspect collaborators by role,
  branch protection, applicable rules, private vulnerability reporting and
  CodeQL setup using authorized read access. Retain aggregate counts only.
  Check the owner's public profile as a contributor would.
- For license behavior, use the public metadata fixture in
  `tests/test_validate_repos.py`, set `pushed_at` to null, patch
  `validator.fetch_json` with each case above and inspect
  `validator.check_repo("org/repo")["errors"]`. For the live comparison
  query `licenseInfo { spdxId }` for the distinct destinations from
  `extract_repos`. Keep endpoint and date with each comparison.

Review reporting routes and handover readiness when roles change. Revisit
workload at the next [research review](../ROADMAP.md#review-cadence), or
earlier if a contested decision stalls or access is lost.
