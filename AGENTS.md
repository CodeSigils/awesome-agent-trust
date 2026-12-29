# AGENTS.md

Start with `git status` and `git fetch origin`. Read the
[maintenance directive](docs/MAINTENANCE.md#maintenance-directive) and
[roadmap directive](docs/ROADMAP.md#directive) before making changes.
Revisit both after the work, including after a merge.

## Where to look

| Task | Start here | Check alongside it |
| --- | --- | --- |
| Run checks or diagnose CI | [Maintenance commands](docs/MAINTENANCE.md#maintenance-commands) and [exit codes](docs/MAINTENANCE.md#exit-code-contract) | [Workflow details](docs/MAINTENANCE.md#workflows), [script inventory](docs/MAINTENANCE.md#file-inventory) and [failure triage](docs/MAINTENANCE.md#failure-triage-and-ownership) |
| Change tooling or tests | [Testing](#testing) and [coverage research rule](docs/CODE-COVERAGE.md#research-first-rule) | [Measurement commands](docs/CODE-COVERAGE.md#reproduce) and [issue register](docs/CODE-COVERAGE.md#issue-register) |
| Propose a dependency, workflow, gate or language change | [Engineering research](docs/research/README.md) and [maintenance assessment](docs/research/2026-12-29-maintenance-architecture-and-sustainability.md) | [Operating constraints](docs/MAINTENANCE.md#architecture-reassessment) and [research priorities](docs/research/2026-12-29-maintenance-architecture-and-sustainability.md#research-priorities) |
| Review policy or plan work | [Current automation](docs/ROADMAP.md#current-automation-state) and [closed decisions](docs/ROADMAP.md#closed-items) | [Future considerations](docs/ROADMAP.md#future-considerations) and [review cadence](docs/ROADMAP.md#review-cadence) |
| Review a listing | [Eligibility evidence](#eligibility-evidence), [past findings](docs/reviews/README.md#eligibility-register), [list](README.md), [criteria](CRITERIA.md), [contributor guide](contributing.md) and [PR review](docs/MAINTENANCE.md#community-pr-review) | [PR checklist](.github/pull_request_template.md#checklist), [proposal form](.github/ISSUE_TEMPLATE/project-proposal.yml) and [community standards](CODE_OF_CONDUCT.md) |
| Review advisories or settings | [Advisory state](docs/MAINTENANCE.md#advisory-state-files) and [quarterly review](docs/MAINTENANCE.md#quarterly-advisory-review) | [Handover](docs/MAINTENANCE.md#new-maintainer-handover) and [protection checks](docs/MAINTENANCE.md#verify-repository-settingspy) |
| Report a vulnerability or credential exposure | [Security policy](SECURITY.md) | [Private reporting](SECURITY.md#reporting-a-vulnerability) and [credential response](SECURITY.md#accidental-credential-exposure) |

## Git workflow — `main` is protected

- `main` is protected: admin-enforced required CI checks
  (`awesome-lint`, `validate-repos`, `secret-scan`) must pass; strict
  up-to-date-before-merge is disabled (2026-12-19) to reduce Dependabot-merge
  BEHIND churn for contributor PRs. Linear history is required.
  [Check enforcement separately](docs/MAINTENANCE.md#access-and-settings-checklist)
  from the repository's PR-only policy.
- Never push directly to `main`. Squash-merge through a PR. Reserve auto-merge
  for reviewed maintainer work. Review community submissions before merging.
- Being behind `main` alone requires no sync. Test the combined changes locally.
  Ask for an update only for conflicts or a concrete dependency on the new base.
  Never rewrite a contributor's branch. See [Git workflow hygiene](docs/MAINTENANCE.md#git-workflow-hygiene).

## Eligibility evidence

GitHub license detection supplies metadata. The [validator](.github/scripts/validate-repos.py)
raises `NO_LICENSE` for an empty license field and `UNKNOWN_LICENSE`
for a null, blank or `NOASSERTION` identifier in a populated object.
Both are advisory. A missing field or invalid type in a populated object
is an API error. Even a recognized
label can cover only a dependency or describe terms that
restrict the feature being listed. A missing label can also coexist with a
valid grant. Passing CI cannot answer which rights apply to that feature.

Before accepting software, [verify the exact component and revision](docs/MAINTENANCE.md#verify-software-licensing).
Compare the license text, file headers and package declarations with the
[official references](CRITERIA.md#software-licensing). Check nested terms and
the boundary between client and service. Narrow unsupported claims. If
evidence conflicts, defer and ask a specific question. Never waive a software
eligibility requirement through a baseline entry or specification exception.

## Periodic and event-driven reviews

- Start with the [review index and follow-ups](docs/reviews/README.md).
  Search by owner, repository and previous names. Read the relevant dated
  findings and any corrections before checking current evidence.
- Follow the [operating procedure](docs/MAINTENANCE.md#listing-reviews),
  [calendar](docs/ROADMAP.md#review-cadence) and
  [review template](docs/reviews/README.md#review-template). Use pinned sources
  and distinguish verified facts, unanswered questions and proposed actions.
- Track each high-priority finding in the [eligibility register](docs/reviews/README.md#eligibility-register).
  Include the project, evidence, status and next action. Check the linked PR,
  response and current listing before closing it. A green check or silence
  cannot close a finding.
- Keep historical assessments intact. Link dated corrections and record
  outcomes in the [follow-up log](docs/reviews/README.md#follow-up-log).
  A review alone gives no authority to contact contributors, remove entries
  or change the advisory registries. Follow the authorization rules below.

## Clarifications and replies

- Follow [upstream clarification steps](docs/MAINTENANCE.md#clarify-an-upstream-finding)
  before opening a related PR, issue or discussion. Verify the public name
  and @handle, distinguish submitter from maintainer, search for existing
  threads and link the exact evidence. Obtain authorization for outreach.
- For an authorized clarification, address the verified person by public
  name when available and include a live @mention in the request. If the
  account is uncertain, use a role greeting and record why. Follow the
  [mention checks](docs/MAINTENANCE.md#verify-a-clarification-mention)
  before reporting success. Never infer notification delivery or consent.
- Keep one project per listing PR. Link the outstanding question in the
  draft and record verified correspondence in the register. A read-only
  watch gives no authority to post reminders or change a listing.
- [Check replies and license changes](docs/MAINTENANCE.md#recheck-replies-and-license-changes)
  before deciding. Recheck the relevant version even if GitHub's label
  stayed the same. Distinguish required remote processing from telemetry.
- On 403, 429 or an uncertain write, follow the [API recovery guide](docs/MAINTENANCE.md#github-api-limits-during-review).
  Respect reset and retry times, verify the destination before resending
  and never report a partial scan as complete.

## Community PR review

Follow [conflict and reconsideration guidance](docs/MAINTENANCE.md#conflicts-and-reconsideration).
Keep personal reports out of public reviews. Do not assign access, name
a private recipient or claim independent review without confirmation.

Read [the review procedure](docs/MAINTENANCE.md#community-pr-review),
[inclusion criteria](CRITERIA.md) and [contributor guidance](contributing.md).
Keep a review-only request read-only. Obtain authorization for public responses,
workflow approvals, contributor edits and delivery unless already given.

Contributors provide evidence that a proposed entry meets the criteria.
Maintainers verify that evidence against primary sources. If a required
claim remains unsupported, name the criterion, ask for the specific evidence
needed and pause the decision until it arrives. Keep the review focused on
verification and leave the case for inclusion to the contributor.

1. Read the diff, discussion and prior reviews. Search [past assessments](docs/reviews/)
   and the register by project name, owner and URL, including former names,
   transfers, forks and resubmissions. Verify continuity before applying an
   earlier finding. Recheck it against the current revision. Verify the destination,
   contributor relationship where claimed, license, implementation, category,
   duplicates and evidence. Welcome third-party and AI-assisted submissions.
   For every software entry, [verify the applicable license](docs/MAINTENANCE.md#verify-software-licensing)
   against the actual code and features, even if CI reports no advisory.
2. Inspect what a fork workflow will run before approving it. Validate the
   reviewed head against current `main`. Report limits and separate advisory
   findings from failures.
3. Address the contributor by @username in the PR, thank them, cite evidence
   and give a next step. Use **Approve** for acceptance, **Request changes**
   for required corrections and **Comment** for optional feedback. A green
   merge button does not settle outstanding editorial requests.
4. Recheck the head, review threads and required checks before merging.
   Preserve attribution, verify the result on `main` and report post-merge
   failures separately. Leave the contributor's fork intact.

## Testing

Before editing a script, read the matching `test_*.py` module in [tests/](tests/).
Use the [module guide](docs/MAINTENANCE.md#python-quality-expectations) to
find related cases, including [CLI exit codes](tests/test_cli_contracts.py).
Import scripts through [the shared loader](tests/_support.py), for example
`from _support import validator`.

For a bug fix, reproduce the failure and add a regression test that fails
before the fix. Cover new branches and failure modes in the relevant module.
Follow the [research-first rule](docs/CODE-COVERAGE.md#research-first-rule)
when changing tests or coverage evidence.

From the repository root, run one module with
`python3 -m unittest discover -s tests -p 'test_advisories.py'`.
Replace the filename to focus on another module. Run `npm test` before
committing to discover and run the full suite.

## Architecture proposals

Consult the [research index](docs/research/README.md) before recommending
architectural expansion or migration. Verify current evidence, compare a
smaller alternative and explain maintenance costs and rollback. Treat
proposed thresholds and experiments as research until explicitly adopted.

## Keep the guides synchronized

Revisit both guides before and after each relevant action. Edit only
affected guidance. Keep individual case outcomes in the
[review log](docs/reviews/README.md#follow-up-log), linking them from the
guides when a procedure or policy changes.

- [MAINTENANCE](docs/MAINTENANCE.md) owns current operations. Update affected
  commands, diagrams, inventory and dated history with the implementation.
- [ROADMAP](docs/ROADMAP.md) owns decisions. Record policy changes and move
  completed work out of future considerations. Keep historical context.
- [CODE-COVERAGE](docs/CODE-COVERAGE.md) owns measurements and test evidence.
  Follow its [review protocol](docs/CODE-COVERAGE.md#review-protocol) when
  changing scripts or tests. Update the links above if a guide moves or a
  heading changes. The local link checker skips fragments.
- Verification gate before any commit: `npm run lint`, `npm test`,
  `python3 .github/scripts/check-markdown-links.py` (plus
  `.github/scripts/validate-repos.py` for repository-list changes).

## Repo invariants

- Fewer than five stars is advisory and needs no exception. The
  [license examples](CRITERIA.md#software-licensing) are illustrative.
  Do not reject an unfamiliar license solely because it is absent there.
- Do not edit `.github/advisory-baseline.json` or
  `.github/repo-exceptions.json` unless a maintainer explicitly asks.
- For PR validation, distinguish changed-entry failures from existing list
  debt in the full scheduled scan; missing base data must not pass as clean.
