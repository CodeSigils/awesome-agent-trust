# AGENTS.md

Guidance for AI agents working on this repository. Humans: `contributing.md`
is the contributor guide; `docs/MAINTENANCE.md` is the operations manual.

## Git workflow — `main` is protected

- `main` is protected: admin-enforced required CI checks
  (`awesome-lint`, `validate-repos`, `secret-scan`) must pass; strict
  up-to-date-before-merge is disabled (2026-12-19) to reduce Dependabot-merge
  BEHIND churn for contributor PRs. Linear history required. Direct pushes
  fail, including for admins.
- Never push directly to `main`. Squash-merge through a PR. Reserve auto-merge
  for reviewed maintainer work. Review community submissions before merging.
- Run `git status` and `git fetch origin` first, before starting any work.
- Being behind `main` alone requires no sync. Test the combined changes locally.
  Ask for an update only for conflicts or a concrete dependency on the new base.
  Never rewrite a contributor's branch. See [Git workflow hygiene](docs/MAINTENANCE.md#git-workflow-hygiene).

## Periodic and event-driven reviews

- Start with the [review index and follow-ups](docs/reviews/README.md).
  Search by owner, repository and previous names. Read the relevant dated
  findings and any corrections before checking current evidence.
- Follow the [operating procedure](docs/MAINTENANCE.md#listing-reviews),
  [calendar](docs/ROADMAP.md#review-cadence) and
  [review template](docs/reviews/README.md#review-template). Use pinned sources
  and distinguish verified facts, unanswered questions and proposed actions.
- Keep historical assessments intact. Link dated corrections and record
  outcomes in the [follow-up log](docs/reviews/README.md#follow-up-log).
  A review alone gives no authority to contact contributors, remove entries
  or change the advisory registries. Follow the authorization rules below.

## Community PR review

Read [the review procedure](docs/MAINTENANCE.md#community-pr-review),
[inclusion criteria](CRITERIA.md) and [contributor guidance](contributing.md).
Keep a review-only request read-only. Obtain authorization for public responses,
workflow approvals, contributor edits and delivery unless already given.

1. Read the diff, discussion and prior reviews. Verify the destination,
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

## Before editing anything

- Read `docs/MAINTENANCE.md` — daily operations, the verification gate,
  branch-protection facts, and revision-history conventions. It is
  authoritative.
- Read `docs/ROADMAP.md` before documentation or policy work — it is a
  dated decision record; add a dated change-log row when policy changes.
- Read the relevant modules in `tests/` and `docs/CODE-COVERAGE.md` before
  changing tests or a measured script. The suite is the behavioral record;
  the register holds coverage evidence, official guidance, and test-quality
  decisions. Review both with `docs/MAINTENANCE.md`.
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
