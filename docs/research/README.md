# Engineering research

Use this index before proposing a new dependency, language, required check,
workflow or maintenance service. The goal is to compare the cost of a change
with a measured problem and the smallest credible alternative.

| Assessment | Status | Revisit |
| --- | --- | --- |
| [2026-12-29 · Maintenance architecture and sustainability](2026-12-29-maintenance-architecture-and-sustainability.md) | Baseline for discussion. Python remains in use. Go feasibility and CodeQL wait times are open questions. | 2027-06-29 or on an [earlier trigger](2026-12-29-maintenance-architecture-and-sustainability.md#reassessment) |

The [30-day follow-up](2026-12-29-ci-and-maintenance-costs.md) compares 40 PRs with
complete, comparable checks. It also examines npm dependency paths, lint
coverage and the scope of a recent validator change.

The [comparative assessment](2026-12-29-awesome-list-comparative-assessment.md)
compares review volume, licensing practices, dependencies and CI times
across 19 peers, including [all four related lists](2026-12-29-awesome-list-comparative-assessment.md#related-awesome-lists).
The [governance review](2026-12-29-governance-and-maintainer-review.md)
examines reporting routes, owner workload, enforcement and a license
metadata edge case. Both are dated December 29, 2026. Revisit them with
the baseline or sooner if roles, access or reporting routes change.

## Maintenance complexity baseline

Measured on 29 December 2026 after the [license validator fix](https://github.com/CodeSigils/awesome-agent-trust/tree/7af89d2581c21d54e9c4ea042165044abc0bb901).
Use these counts at the [six-month review](../ROADMAP.md#review-cadence)
and explain material changes. No CI threshold or scheduled job was added.

| Measure | Observed | How to compare |
| --- | --- | --- |
| Python implementation | 8 files, 1,194 lines, 571 in the validator | Run `wc -l .github/scripts/*.py` including comments and blank lines. |
| Largest functions | Validator `main` 102 lines and `check_repo` 77 | Count from the function definition to the last statement inclusive using Python AST line numbers. Check whether a change touches unrelated responsibilities. |
| Test suite | 144 tests, 2,052 lines including the shared loader | Run `npm test` and `wc -l tests/*.py`. Inspect recurring failure cases before adding fixtures. |
| Branch-mode coverage | 99% combined, 816 statements and 330 branches | Repeat the [coverage measurement](../CODE-COVERAGE.md#reproduce). Keep it optional. |
| Runtime dependencies | No third-party Python imports, one direct npm development dependency, 327 installed paths | Compare imports with the standard library and local modules. Count non-root paths in the npm lockfile. |
| Automation | Three required checks, two scheduled repository workflows | Verify [branch settings](../MAINTENANCE.md#verify-repository-settingspy) and compare the two workflow files. Count GitHub-managed CodeQL and Dependabot separately. |

The [previous budget discussion](2026-12-29-maintenance-architecture-and-sustainability.md#proposed-complexity-budget)
explains when to investigate a split. Prefer a small change that isolates
a recurring failure. Line counts alone do not justify a rewrite.

## Where decisions belong

- Use [listing reviews](../reviews/README.md) for individual projects,
  licensing evidence and author correspondence.
- Keep engineering comparisons and experiments here. A proposal grants no
  authority to change CI, dependencies, repository settings or merge rules.
- Follow the [maintenance guide](../MAINTENANCE.md) for current operations
  and the [roadmap](../ROADMAP.md) for accepted work and deferred options.
  If a significant architecture decision is accepted, record its rationale,
  alternatives, owner, consequences and reversal plan. Introduce a dedicated
  decision record when the first such decision warrants one.

## How to maintain the evidence

1. Name the question, repository revision, time window and population.
   Distinguish observed settings from defaults and measurements from estimates.
2. Link primary sources near the claim. Preserve run IDs, revisions, filters,
   units and reproduction steps. State what could not be measured. Keep
   credentials, private logs and machine-specific paths out of the record.
3. Compare the current approach, a smaller change and alternatives against
   the same outcomes. Include migration, maintenance and security costs.
   Define evidence that would change the recommendation.
4. Save a dated update as `YYYY-MM-DD-topic.md`. Link it here and back to the
   baseline. Preserve previous measurements. Label corrections and explain
   changes to the sample or method. Refresh affected operating guides only
   when a decision changes how the repository is maintained.

The [review calendar](../ROADMAP.md#review-cadence) tracks reassessment.
Use the [coverage register](../CODE-COVERAGE.md) for test-specific evidence.
