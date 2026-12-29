# Maintenance Guide

This document is the maintainer's reference for awesome-agent-trust: what
automation exists, which files implement it, how each one works, and the
commands used to keep the list healthy. It complements
[ROADMAP.md](ROADMAP.md), the dated decision record whose
[Future considerations](ROADMAP.md#future-considerations) hold the
outstanding work — this file is the map of what exists today. This guide is
paired with [CODE-COVERAGE.md](CODE-COVERAGE.md), the research-first register
for coverage evidence and test-quality decisions; review it whenever tests or
measured scripts change.

## Updating this document

### Maintenance directive

Review this guide and the [roadmap](ROADMAP.md#directive) before and after
every relevant action, including merges, removals, policy or automation
changes, registry edits and handovers. Review [coverage evidence](CODE-COVERAGE.md)
when scripts or tests change. Correct drift in the same change.

Edit this guide when operations change. Update affected commands, diagrams,
inventory, workflow or script descriptions, current facts and revision
history. Update the roadmap for decisions, deferred work or completed plans.
Record individual cases in the [follow-up log](reviews/README.md#follow-up-log)
and link to them when they change a procedure or policy. A review that
leaves guidance accurate needs no additional history entry.

## System overview

```text
validate.yml: push to main / PR into main · weekly · manual
                        |
                        v
              validate.yml  (protected PR gate)
        +---------------+------------------+
        v               v                  v
  Job 1:           Job 2:            Job 3:
  awesome-lint     validate-repos     secret-scan
  (npm)            (live GitHub API)  (gitleaks)
  list format      public/archived/   SHA-pinned,
  badges / TOC     license / stars /  contents: read
  local links      activity / order   fails on leaks
        +---------------+------------------+
                        |
                        v
          protected PR merge eligible when checks pass

  dependency-freshness.yml: Monday 06:30 UTC · manual dispatch
                        |
                        v
        +-- report-action-freshness.py -> Action SHA table
        +-- report-external-links.py    -> README link health
        +-- report-advisory-triage.py   -> advisory/exception triage
                        |
                        v
            workflow summary (report scripts fail only on incomplete execution)

  every week -> dependabot.yml -> PRs for stale Actions/npm deps

  maintainer, on cadence -> validate-repos.py --baseline-audit
                        |
                        v
        triage -> advisory-baseline.json / repo-exceptions.json
```

Three layers of automation exist, all maintained by the repository owner:

- **Gating** — `validate.yml` runs on pushes to `main`, pull requests
  targeting `main`, the weekly schedule and manual dispatch. Branch
  protection requires all three checks and resolved conversations.
- **Reporting** — `dependency-freshness.yml` runs every Monday and writes an
  advisory-only summary (pinned Action SHA freshness, external-link
  health, and exception triage) to the workflow summary page. Soft findings are
  reported but do not fail the run; incomplete execution (for example an
  unreadable input) does. Full repository validation/advisory drift runs in
  `validate.yml` (including its weekly schedule). This workflow is not a
  required PR check.
- **Maintainer tools** — run the settings verifier locally with read access
  to branch protection. Use `--baseline-audit` for quarterly star reviews.

## File inventory

| File                                                                                            | What it is                                                       |
| ----------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| [`.github/workflows/validate.yml`](../.github/workflows/validate.yml)                           | The CI gate: 3 jobs (awesome-lint, validate-repos, secret-scan)     |
| [`.github/workflows/dependency-freshness.yml`](../.github/workflows/dependency-freshness.yml)   | Weekly advisory report (Action SHA, external-link health, and triage) |
| [`.github/dependabot.yml`](../.github/dependabot.yml)                                           | Weekly dependency-update PRs for GitHub Actions and npm          |
| [`.github/scripts/validate-repos.py`](../.github/scripts/validate-repos.py)                     | Live GitHub checks scoped to PR changes or the full list       |
| [`.github/scripts/gh_api.py`](../.github/scripts/gh_api.py)                                     | Shared GitHub API client: token resolution, retry, token masking |
| [`.github/scripts/pr_scope.py`](../.github/scripts/pr_scope.py)                                 | Selects changed PR repository links using the exact base README |
| [`.github/scripts/verify-repository-settings.py`](../.github/scripts/verify-repository-settings.py) | Read-only check of `main` branch protection                      |
| [`.github/scripts/check-markdown-links.py`](../.github/scripts/check-markdown-links.py)         | Offline check that every repository-relative `.md` link resolves |
| [`.github/scripts/report-external-links.py`](../.github/scripts/report-external-links.py)       | Weekly advisory health report for non-GitHub README links        |
| [`.github/scripts/report-advisory-triage.py`](../.github/scripts/report-advisory-triage.py)     | Weekly advisory counts and exception-review status               |
| [`.github/scripts/report-action-freshness.py`](../.github/scripts/report-action-freshness.py)   | Finds pinned Actions whose SHA differs from the latest major tag |
| [`.github/advisory-baseline.json`](../.github/advisory-baseline.json)                           | Observed soft-flag snapshot (maintainer-owned, dated)            |
| [`.github/repo-exceptions.json`](../.github/repo-exceptions.json)                               | The only place soft checks may be waived (maintainer-owned)      |
| [`.github/ISSUE_TEMPLATE/project-proposal.yml`](../.github/ISSUE_TEMPLATE/project-proposal.yml) | Issue form for proposals and eligibility questions               |
| [`.github/pull_request_template.md`](../.github/pull_request_template.md)                       | Maintenance summary or one-project submission and checklist      |
| [`.env.example`](../.env.example)                                                              | Documents the `gh auth login` path and local token overrides     |
| [`package.json`](../package.json)                                                               | npm scripts (`lint` -> awesome-lint, `test` -> unittest)         |
| [`tests/`](../tests/) | Regression suites by responsibility and shared script loading in `_support.py` |
| [`docs/CODE-COVERAGE.md`](CODE-COVERAGE.md)                                                     | Coverage baseline, research-first issue register, test-quality decisions |

Editorial and operational references:

| File                                        | Role                                                                     |
| ------------------------------------------- | ------------------------------------------------------------------------ |
| [AGENTS.md](../AGENTS.md) | Task routing, verification and repository boundaries |
| [README.md](../README.md)                   | The list itself; the validator's input                                   |
| [CRITERIA.md](../CRITERIA.md)               | Inclusion criteria, quality gates, exclusion rules                       |
| [contributing.md](../contributing.md)       | Submission process, pre-submission checklist, PR guidance                |
| [SECURITY.md](../SECURITY.md)               | Reporting policy for vulnerabilities                                     |
| [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) | Community standards; editorial rules for inclusion/removal disagreements |
| [Review index](reviews/README.md) | Dated assessments, evidence requirements, corrections and decisions |
| [Engineering research](research/README.md) | Dated measurements, alternatives and decisions under investigation |
| [Sustainability assessment](research/2026-12-29-maintenance-architecture-and-sustainability.md) | Maintenance costs, change impact, dependency risks and CI timings |
| [ROADMAP.md](ROADMAP.md)                    | Planned work, review cadence, revision history                           |

## Workflows

Both workflows set `persist-credentials: false` on checkout. Subsequent Git
commands use local history. Steps that call GitHub receive tokens explicitly.

### Check scheduled runs

The repository has two cron triggers in the default branch's workflow files.
Both use UTC. [Validation](../.github/workflows/validate.yml) runs on
`17 6 * * 1` and [dependency freshness](../.github/workflows/dependency-freshness.yml)
on `30 6 * * 1`. Both can also run manually. Dependabot version checks
and CodeQL default setup have independent schedules. The weekly maintainer
review covers all four, as summarized in [Maintaining](../README.md#maintaining).

For the first four Mondays after the schedule change, record each scheduled
run's creation time and any missing runs in the [weekly schedule trial](research/2026-12-29-ci-and-maintenance-costs.md#weekly-schedule-trial).
Measure delay from each workflow's own scheduled time in UTC.

At the weekly review, check each workflow separately in
[Actions](https://github.com/CodeSigils/awesome-agent-trust/actions) or run
this read-only command from the repository root with GitHub CLI.

```bash
for workflow in validate.yml dependency-freshness.yml; do
  gh run list --workflow "$workflow" --event schedule --limit 3 \
    --json workflowName,createdAt,status,conclusion,headSha,url
done
```

1. Compare the latest `schedule` event with the expected Monday in UTC.
   A push or PR check can be green while a scheduled run is missing.
   [GitHub can delay or drop scheduled events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
   Check queued and in-progress runs before starting another copy.
2. If a run failed, inspect the failed step and revision. For example, the
   [December 28 validation](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52328905784)
   ran late and caught a missing repository. [PR #100](https://github.com/CodeSigils/awesome-agent-trust/pull/100)
   fixed the listing. Changing the schedule would not have fixed the failure.
   For a cancellation, check whether a newer run covered the same work.
3. If the run is absent, confirm the workflow is active and its schedule
   exists on `main`. Check [GitHub Status](https://www.githubstatus.com/).
   If coverage is still missing, an authorized maintainer can
   [run the affected workflow manually](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)
   on `main`. Verify the new run's event, SHA, conclusion and report in
   Actions. The command above filters out manual runs.
4. Record any unresolved gap and the last successful coverage in the review.
   A missing report cannot establish that nothing changed. For blocked API
   requests, follow [API recovery](#github-api-limits-during-review).

### validate.yml — the CI gate

Triggers: `workflow_dispatch`, weekly Monday 06:17 UTC, push to `main`,
pull requests against `main`. `concurrency` cancels a superseded run for the
same ref. The workflow-wide `permissions: contents: read` is least
privilege. Branch protection requires all three jobs to pass and applies to
administrators. No approving-review requirement is configured because this is
a solo-maintainer repository. All jobs use the pinned `ubuntu-26.04` GitHub-hosted runner label.

| Job              | Steps                                                                                                     | Fails on                                                       |
| ---------------- | --------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| `awesome-lint`   | checkout -> setup-node (Node 24, npm cache) -> `npm ci` -> `npm run lint` -> `check-markdown-links.py`    | Bad list format, badges, TOC, descriptions, broken local links |
| `validate-repos` | full-history checkout (`fetch-depth: 0`, needed for PR base-SHA diff) -> `npm test` -> `validate-repos.py` with `GH_TOKEN: ${{ github.token }}` | Tests, missing, non-public or archived repos, API failures, ordering or configuration |
| `secret-scan`    | full-history checkout (`fetch-depth: 0`) -> `gitleaks/gitleaks-action@<sha> # v3.0.0` with `GITHUB_TOKEN` | Detected secrets in the scanned changes                     |

All action references are SHA-pinned with a `# vN` comment. Repository
settings require SHA pinning and allow only `actions/checkout`,
`actions/setup-node`, and `gitleaks/gitleaks-action`; adding another action
requires an explicit maintainer policy update. The freshness workflow below
reports when a pin falls behind its major tag.

For `pull_request`, the validator compares the checked-out README to the exact
event base SHA and checks GitHub repositories in added or changed list entries
and newly introduced GitHub project URLs. Missing base history or an invalid base SHA
fails with exit 2. The check still runs when no repositories changed; ordering
and configuration remain list-wide. PR-scoped scans do not report baseline
advisories as resolved. Push, scheduled, manual, and default local runs retain
the full live scan. The scheduled scan reports existing list debt independently
of contributor PRs. This does not resolve a queued workflow or bypass required
checks.

Both scan modes derive repository identities from URL paths, excluding query
strings and fragments, so equivalent links continue to match their exceptions.

### dependency-freshness.yml — the weekly advisory report

Triggers: weekly Monday 06:30 UTC and manual dispatch. Runs three advisory
reports and appends them to the workflow summary page (`$GITHUB_STEP_SUMMARY`):

1. `report-action-freshness.py` — a "GitHub Action freshness" table of every
   pinned `uses: owner/repo@sha # vN` and whether the SHA matches the latest
   `vN` tag.
2. `report-external-links.py` — checks non-GitHub `http(s)` Markdown links in
   `README.md` and appends their status to the workflow summary.
3. `report-advisory-triage.py` — groups advisory signals and shows whether
   each exception review date is current or overdue.

After checkout succeeds, a failed report leaves the job red while the
remaining reports still run. Cancellation or a failed checkout stops reporting.
Inspect each report separately before treating the weekly review as complete.

Full repository validation and advisory-drift reporting are handled by
`validate.yml` (including its weekly scheduled run), avoiding a duplicate full
GitHub API scan.

The action-freshness script reports unresolved lookups as `unknown`; these
require follow-up and do not establish freshness. External-link results are
advisory: a remote outage, rate limit, redirect, or broken link does not fail
the workflow. Triage output never edits state files. Report scripts exit 0 for
findings and exit 2 when they cannot complete, so incomplete execution fails
the step without masking crashes as findings. The workflow is not a required PR
check.

Maintainers should review the weekly `dependency-freshness` run’s step summary
(Actions → `dependency-freshness` → `report` job → Summary) for the
advisory-triage table. An `overdue` or `invalid` exception review date means
the exception needs action: refresh its evidence and `review_after`, or remove
the exception if it no longer applies, then update the state file in a reviewed
PR. Overdue rows are reported but do not fail the workflow by themselves.

### dependabot.yml — dependency updates

Two distinct GitHub systems produce dependency pull requests, and the
configuration file only governs the first:

- **Version updates** — `.github/dependabot.yml` checks the `github-actions`
  and `npm` ecosystems on Mondays at 06:00 and 06:15 UTC respectively.
  The file sets a limit of five open version-update PRs per ecosystem.
  GitHub's [default three-day cooldown](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference#cooldown)
  applies to version updates.
- **Security updates** — enabled at the repository level, not in the file.
  Advisories trigger them rather than the weekly schedule, they always target
  the default branch, and they carry a separate fixed limit of ten open pull
  requests that the file cannot change.

No automerge is configured; every update still passes the three `validate.yml`
jobs before merge. Three lifecycle rules shape the review routine:

- Merging a security-update pull request marks its Dependabot alert resolved.
- A pull request whose update has already landed on `main` is closed
  automatically; nudge a stuck one with `@dependabot recreate` or
  `@dependabot rebase`.
- Dependabot stops rebasing an unmerged pull request after 30 days, so each
  proposal needs a merge, close, or supersede decision within that window.
  Review open dependency pull requests in the weekly Monday pass.

As of 2026-10, security updates are enabled but no security-update pull
request has opened; the `http-cache-semantics` advisory was fixed manually. A
security alert without a pull request is a prompt to check, not evidence that
no fix is needed.

Every configuration key and default is documented in GitHub's
[Dependabot options reference](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference).

### Dependency and runtime update strategy

The repository uses automated updates where GitHub supports them and
maintainer review where it does not.

**Automated (Dependabot / GitHub security):**
- Version updates: `.github/dependabot.yml` monitors `github-actions` and
  `npm` weekly (see [Dependabot options reference](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference)
  and [Configuring Dependabot version updates](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/configure-version-updates)).
- Security updates: enabled at the repository level for Dependabot alerts;
  security updates are not configured by `dependabot.yml` and may open pull
  requests outside the weekly schedule (see [Dependabot security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-security-updates)
  and [Configuring Dependabot security updates](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/configure-security-updates)).
- Review rule: do not auto-merge dependency updates without human review; use
  changelog/diff/maintainer checks and require the `validate.yml` gates before
  merge (see [Managing dependency threats](https://learn.github.com/well-architected/library/application-security/recommendations/managing-dependency-threats/)).

**Pinned but not Dependabot-managed (manual review):**
- GitHub Actions runner label: workflows pin `ubuntu-26.04` (not
  `ubuntu-latest`) for predictability. Review runner-label changes when GitHub
  announces image deprecations/migrations; hosted images follow the
  runner-images support/deprecation policy and `-latest` moves on GitHub's
  schedule (see [actions/runner-images](https://github.com/actions/runner-images)
  and [GitHub-hosted runners reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)).
- Node.js major version: `validate.yml` pins `node-version: 24` via
  `actions/setup-node`. Review this on Node LTS/support changes and when
  tooling (for example `awesome-lint`) requires a newer runtime (see
  [actions/setup-node](https://github.com/actions/setup-node)).
- Python: use Python 3.11 or newer for scripts and tests. The validator uses
  [UTC](https://docs.python.org/3/library/datetime.html#datetime.UTC) and
  native ISO timestamps ending in `Z`. The tests use `typing.Self`. CI uses
  the runner-provided `python3` standard library only; no
  third-party Python runtime dependency is pinned. If a script gains a version
  requirement, document and pin it explicitly.

**When Dependabot cannot auto-fix an alert:**
- If an alert has no compatible non-vulnerable update path (common for a
  transitive dev dependency constrained by an upstream package), do not force a
  breaking major override without a tested branch (`npm ci`, lint/tests, and
  workflow checks). If exposure is low and no compatible fix exists, dismiss the
  alert with a factual reason/comment and revisit when upstream updates (see
  [Dependabot security updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-security-updates)).

## Scripts reference

### Exit-code contract

Every check script uses the same three codes, so a CI failure can be triaged
from its exit code before its log is read:

| Code | Meaning                                                                                     |
| ---- | ------------------------------------------------------------------------------------------- |
| `0`  | The check ran and found nothing to report.                                                  |
| `1`  | The check ran and found a problem. This is the code that fails a gating CI step.            |
| `2`  | The check could not determine an answer: a required input was missing, unreadable, or undecodable. |

`1` is reserved for conclusions because CPython already claims it — an
uncaught exception exits `1`, so a crash and a genuine finding would otherwise
be indistinguishable. `2` therefore carries the environmental case, and matches
the code `argparse` uses for a usage error.

For `validate-repos.py`, `API_ERROR` is a hard failure and exits `1` even when
an API timeout, access error, or response failure leaves repository metadata
indeterminate. Read the error category and per-repository detail; exit `1`
alone does not distinguish an unavailable lookup from a confirmed finding.
Missing required inputs or an unreadable PR base still exit `2`.

This contract governs the check scripts in `.github/scripts/`. The test suite
keeps `unittest`'s own scheme and is not wrapped: it exits `0` on success, `1`
on a failed assertion, `2` on a usage error, and also `1` on a module that will
not import. That last collision is accepted deliberately, because a test module
that will not import is self-evident while it is being written.

The three advisory report scripts (`report-external-links.py`,
`report-advisory-triage.py`, and `report-action-freshness.py`) deliberately keep
a hard `return 0` for findings: their output is a review signal, not a merge
gate. They still exit `2` when they cannot complete. The practical effect in CI
is that a *finding* can never turn the weekly job red while a *crash* does,
which is the reason not to add `continue-on-error` to the weekly workflow — that
would hide exactly those crashes.

`validate-repos.py --baseline-audit` is a check rather than an advisory report:
it returns `2` when one or more repository API lookups fail, because the audit
cannot safely report a complete baseline review in that state.

When a single run both finds problems and cannot complete, `2` takes precedence
over `1` so that a partial run is never presented as a complete failure set. The
findings are still printed. Both gating scripts run as bare `run:` steps, so
any nonzero code fails the job regardless of which code it is.

### validate-repos.py

The core validator and the heart of the review system.

**Input.** Full and PR scans share the [URL parser](../.github/scripts/pr_scope.py).
It accepts HTTP and HTTPS with case-insensitive scheme and GitHub host,
retains owner and repository spelling, and ignores query strings, fragments
and paths below the repository. A GitHub entry without a usable owner and
repository pair goes to manual review as `UNVALIDATED_LINK`.

Additional GitHub project links in [README.md](../README.md) remain in scope.
The list's own contributor graph outside GitHub entries is administrative
navigation. Excluding it keeps this repository out of its own star report.
The scan count measures distinct GitHub repositories, not Markdown rows.
Recognized non-GitHub code hosts
(GitLab, Codeberg, sr.ht, Bitbucket) and other external destinations surface
as `UNVALIDATED_HOST` / `UNVALIDATED_LINK` advisory soft flags so a
maintainer reviews them instead of letting them pass silently.

**Per-repository check** (`check_repo`). Fetches
`https://api.github.com/repos/{repo}` with eight workers. The shared client
retries transient transport failures. After an authenticated 404, the
validator retries anonymously to distinguish limited token access from a
missing public repository.

| Signal         | Kind | Condition                                          |
| -------------- | ---- | -------------------------------------------------- |
| `NOT_FOUND`    | hard | Anonymous lookup returns 404, including after an authenticated 404 |
| `NOT_PUBLIC`   | hard | Private or internal repository, even when accessible to the token |
| `API_ERROR`    | hard | HTTP or transport errors, invalid response structure, missing fields or invalid timestamps |
| `ARCHIVED`     | hard | `archived: true`                                   |
| `MISORDERED`   | hard | category entries not alphabetized                  |
| `CONFIG_ERROR` | hard | exception/baseline files malformed or inconsistent |
| `NO_LICENSE`   | soft | empty GitHub license field                         |
| `UNKNOWN_LICENSE` | soft | Populated license with a null, blank or `NOASSERTION` SPDX identifier |
| `LOW_STARS`    | soft | stars < `STAR_THRESHOLD` (5)                       |
| `INACTIVE`     | soft | last push > 365 days ago                           |
| `WEAK_DESC`    | soft | description shorter than 15 characters             |
| `BARE_ENTRY`   | soft | list entry lacks a ` - `/` — ` description         |
| `UNVALIDATED_HOST` | soft | entry links a recognized non-GitHub code host; maintainer verifies existence, license, and activity |
| `UNVALIDATED_LINK` | soft | website, unrecognized host or unsupported GitHub entry, including profile-only URLs |

Hard signals exit with status 1 and block the merge; soft signals are
advisories that never block. `compare_advisories` refuses to claim
"resolved" advisories when any API call failed. A listed repository that is
missing, non-public or archived remains a hard failure. Its old quality flags cannot be
reported as improvements based on that failure.

Before any API call, a full or PR scan confirms that `README.md` and both state files
exist and decode. An unreadable required input prints `COULD NOT RUN`, names the
file, and exits 2 without spending an API request, because a missing or
undecodable input is environmental rather than a finding about the list.
Malformed JSON stays at exit 1 as a `CONFIG_ERROR`, since a broken state file
is a real defect in a maintainer-owned file. The star audit preflights only the README and baseline.

**Report sections.** The script prints hard errors, `NEW_<SOFT>` advisories
(review candidates), `KNOWN ADVISORIES`, `UNLISTED`, `RESOLVED ADVISORIES (update the
baseline)`, `ACCEPTED EXCEPTIONS`, then a `SUMMARY` line and exit code.

**Examples.**

```bash
python3 .github/scripts/validate-repos.py                       # full validation
python3 .github/scripts/validate-repos.py --pr-base <base-sha>  # changed PR entries
python3 .github/scripts/validate-repos.py --baseline-audit      # LOW_STARS star audit
```

**Unlisted and unavailable repositories.** A complete full scan reports
`UNLISTED` for repository signals whose owner/repo pair no longer occurs
in the scanned README. This includes star, activity, license and description
signals. It excludes line-number and external-link advisories. PR scans do
not infer removals or resolutions. Counts in this section are signal pairs.

Repository lookups, exceptions and baseline comparisons ignore owner and
repository case. Preserve display spelling and exact link labels. Duplicate
repository identities under one baseline signal are configuration errors.
Check visibility, flags, star count and nullable description, license and push
time before interpreting quality signals. Retry malformed responses before
changing the baseline.

The quarterly `--baseline-audit` requires both the baseline and README. It
reports `UNLISTED` low-star entries separately and skips their API lookups.
Among remaining entries, `RESOLVED` means at least five stars, `STILL BELOW`
means fewer than five, `UNAVAILABLE` means a listed project returned 404,
was non-public or was archived, and `API ERRORS` means the audit needs a retry.

Check the removal PR, spelling and possible renames before retiring a stale
baseline record. Never infer adoption from disappearance. Neither command
edits the baseline or exceptions.

### gh_api.py

Shared client used by the validator, Action freshness report and settings verifier.

- `resolve_token()` — `GH_TOKEN`, then `GITHUB_TOKEN`, then falls back to
  `gh auth token` (5-second timeout). CI always provides one via
  `${{ github.token }}`. Locally, use an authenticated session or the
  least-privileged token needed for the check (see [`.env.example`](../.env.example)).
  Quotas depend on the resource and authentication context.
- `fetch_json()` — GET with GitHub headers and optional Bearer auth.
  Retries transient failures (URLError, timeout, connection resets) up to
  `max_retries` total attempts; `HTTPError` is never retried because
  403/429/5xx are server-side decisions.
- `mask_token()` replaces exact occurrences of the supplied token with
  `***` in messages passed to it. Keep raw credentials out of diagnostics.

### GitHub API limits during review

Use the [REST limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api),
[request guidance](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api)
and [GraphQL limits](https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api)
to interpret a failed request. Record the endpoint, status, resource,
remaining quota and reset time from the affected response. Omit tokens,
cookies and private payloads. A 403 alone can also mean missing access.

| Observation | Action |
| --- | --- |
| `x-ratelimit-remaining: 0` | Pause requests to that resource until after `x-ratelimit-reset` (UTC epoch seconds). Honor any longer `retry-after` delay. Use the affected response if a separate quota lookup disagrees. |
| Secondary limit or abuse warning | Pause related work across REST and GraphQL. Honor `retry-after` in seconds and any exhausted quota. Without a stated delay or exhausted quota, wait at least a minute. Increase delays exponentially on repeats and stop after bounded retries. |
| Access denial without a limit message | Verify the signed-in account, repository, visibility and permissions. Use only a client already authorized for the action. Do not retry blindly or rotate credentials to evade limits. |
| Uncertain write outcome | Read the destination and match author, thread, title and body before retrying. If verification is unavailable, leave the action unconfirmed. |

Reduce demand first. Reuse pinned evidence and recent CI results for the
same revision, prefer existing notifications for replies, and scope live
checks to changed entries during review. Preserve required full scans.
An incomplete scan cannot establish a clean result, a removal or resolution.
Rerun the affected check after recovery and report remaining gaps.

REST and GraphQL have separate primary budgets and share some secondary
limits. When only REST's primary budget is exhausted, an authorized,
bounded [GraphQL read via GitHub CLI](https://cli.github.com/manual/gh_api)
can still check independent questions. For example, check two existing
threads in one request from an authenticated session.

```bash
gh api graphql -f query='
  query {
    scanner: repository(owner: "getagentseal", name: "agentseal") {
      issue(number: 42) { url updatedAt closed comments { totalCount } }
    }
    sdk: repository(owner: "mishrasanjeev", name: "grantex") {
      discussion(number: 2452) {
        url updatedAt closed answer { url } comments { totalCount }
      }
    }
    rateLimit { cost remaining resetAt }
  }'
```

Check for errors and missing objects even on HTTP 200. Compare timestamps
and state with the last successful check. Counts alone miss edits and
nested replies. Read changed conversations, including replies and further
pages, before reporting an outcome. This query does not validate listings.

### verify-repository-settings.py

Reads `main` branch protection and verifies that `awesome-lint`,
`validate-repos`, and `secret-scan` are required status checks, strict
up-to-date-before-merge is disabled, and protection applies to administrators.
It also requires linear history and resolved review conversations. Missing
or disabled protection flags are drift. The check reads settings only.
It never changes a repository setting, creates a commit, or opens a pull
request.

GitHub requires repository-administration read access for this endpoint, so
the script is deliberately a maintainer-run check rather than scheduled CI.
It uses an existing `gh auth login` session or an ephemeral `GH_TOKEN` /
`GITHUB_TOKEN`; it does not store a token. A missing token or an unreadable
protection response exits 2 and settings drift exits 1, so it already follows
the [exit-code contract](#exit-code-contract). Run it before a handover and at
the monthly settings review:

```bash
python3 .github/scripts/verify-repository-settings.py
```

### check-markdown-links.py

Offline link checker run in the `awesome-lint` job and locally. Walks every
`*.md` file (excluding `.git` and `node_modules`), extracts inline link
targets, and resolves repository-relative ones against the filesystem.
Skips scheme URLs (`https:` etc.), protocol-relative `//` links, `#`
fragments, and placeholder targets. Check heading links separately when
editing navigation. Exits 0 when every target resolves, 1
listing each broken target with file and line, and 2 when a file could not be
read or decoded. An undecodable file is an environmental problem rather than a
broken link, so it is reported on its own `COULD NOT CHECK` line instead of
being counted as a finding.

### report-external-links.py

Checks unique non-GitHub `http(s)` Markdown links in `README.md` using HEAD,
falling back to GET when a server does not support HEAD. Destinations are
matched rather than whole links, so a badge-wrapped link
(`[![badge](url)](url)`) contributes its outer target rather than the badge
image. Image destinations are recognised by suffix and excluded, so badge
images are never reported as links; reference-style definitions and raw HTML
tags are not parsed. The report labels
links as `ok`, `redirect`, `broken` (a 404 or 410 response), or `unknown`
(timeouts, rate limits, access denials, 5xx responses, and other transient
errors). Malformed HTTP(S) hosts such as unmatched brackets appear as
`unknown` without interrupting the other checks.
It follows redirects and exits 0 for findings: external availability is a
review signal, not a merge gate. The weekly dependency-freshness workflow
writes the report to its summary without a token, commit, pull request, or
state file. An undecodable `README.md` exits 2 with a `COULD NOT CHECK` line
instead of an empty report, because reporting zero links would claim the list
has no external links.
A regression test runs the extractor over the real `README.md` and asserts the
exact set of non-GitHub links, so a change that drops or invents a link
fails even when the synthetic fixtures still pass.

### report-advisory-triage.py

Reads `advisory-baseline.json` and `repo-exceptions.json` locally, summarizes
counts by signal, and marks exception review dates as `current`, `overdue`, or
`invalid date`. It never edits either maintainer-owned file and always remains
advisory; the weekly workflow appends it to the summary without a token. An
unreadable state file produces a `COULD NOT CHECK` warning and exit status 2,
so an incomplete report cannot look clean.

### report-action-freshness.py

Scans `.yml` files recursively under `.github/` for SHA-pinned
`uses: owner/repo@<40-hex> # vN` references, resolves the latest commit of
the `vN` tag (following annotated tags), and reports each pin as `current`
or `update available`. Missing objects, invalid target SHAs and failed
lookups produce `unknown` for the affected pin. Output is a
"GitHub Action freshness" table written to the workflow summary.

A workflow file that cannot be read is listed under a `COULD NOT CHECK` heading
instead of raising, and the script then exits `2` under the contract above. The
rows it did resolve are still printed, so a partially readable repository never
produces a report that looks complete. The glob is `*.yml`, which currently
matches every workflow here; GitHub also accepts `.yaml`, so a workflow added
with that extension would be skipped silently.

### Python quality expectations

The maintenance scripts use only the Python standard library at runtime. They
use type annotations, docstrings, defensive input/API error handling, and a
regression suite in `tests/`. CI currently enforces
Python behavior through `npm test` and the live validator; it does **not** run
a Python formatter, linter, or static type checker. Do not imply that a clean
CI run provides those additional guarantees. The scripts are executable
standalone utilities with `python3` shebangs; CI still invokes them explicitly
with `python3`.

Use `test_validate_repos.py` for repository checks, `test_pr_scope.py` for
changed links and `test_advisories.py` for exceptions, baselines and triage.
The API client, repository settings, external links and action freshness have
separate modules. CLI exit codes, local Markdown links and the script inventory
live in `test_cli_contracts.py`. Run one module with
`python3 -m unittest discover -s tests -p 'test_advisories.py'`.

For every Python change, preserve the existing type-hint and error-handling
style, add regression coverage for new branches or failure modes, and run:

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall .github/scripts tests
```

See [CODE-COVERAGE.md](CODE-COVERAGE.md) for the measured branch-mode
baseline, the research-first rule for test-quality issues, and the register of
official guidance behind the tests.

Ruff can be run as a maintainer-only, dependency-isolated audit without
changing the repository:

```bash
uvx ruff check .github/scripts tests
```

The 2026-12-29 audit passed with Ruff 0.17.8 and the maintainer’s local
configuration targeting Python 3.11. Record the tool
version and configuration when comparing later findings. Ruff, mypy, or
pyright should not become required CI checks unless
their configuration, version pin, and maintenance cost are explicitly
reviewed first.

### Code coverage and test-quality evidence

Coverage is a maintainer diagnostic, not a CI gate. The measured baseline, the
reproduction commands, the research-first rule, and the issue register of
official guidance live in [CODE-COVERAGE.md](CODE-COVERAGE.md). Review that
register with this guide whenever the test suite or a measured script changes;
do not add a coverage threshold without an explicit policy review.

## Advisory state files

Two maintainer-owned JSON files encode the review state. Contributors must
not edit them (see contributing.md and the PR template).

### advisory-baseline.json

A dated snapshot (`reviewed`) of observed soft flags — "as of this date,
these repositories were flagged, and a human looked". Recording a flag here
does **not** waive it; it only stops the weekly report from re-listing it as
`NEW`. When a flagged signal resolves, the weekly run prints `RESOLVED
ADVISORIES: N (update the baseline)`; the maintainer clears those entries
and bumps `reviewed`.

Structure: `advisories` keyed by soft-check name (`INACTIVE`, `LOW_STARS`,
`NO_LICENSE`, `UNKNOWN_LICENSE`, `UNVALIDATED_LINK`), each a list of item strings (for GitHub
entries the `owner/repo` pair; for non-GitHub entry links, the display name
and host). As of 2026-12-29 it holds 2 INACTIVE, 37 LOW_STARS, 18
NO_LICENSE, and 5 UNVALIDATED_LINK entries.

### repo-exceptions.json

The only waiver mechanism. Each entry names a repository, the soft checks
being waived, an evidence-backed `reason` (at least 20 characters), and a
future `review_after` ISO date that makes the waiver self-expiring. Only
soft checks may be waived; hard failures cannot be. An exception for a
repository not listed in the README is a `CONFIG_ERROR`. Malformed entries
(records whose `repo` is not a string, whose `checks` is not a list or
contains non-string values, or whose `review_after` is not an ISO date) are
reported as validation errors instead of crashing the run.

Current entry: `capiscio/capiscio-rfcs` (`LOW_STARS` + `NO_LICENSE`,
2027-05-09). The 2026-11-09 review confirmed that the public, non-archived
repository remains relevant through its approved AGCP, trust-policy, and
agent-identity RFCs; its license remains unresolved.

## New maintainer handover

Use this section when transferring operational ownership. Account-specific
values are intentionally not recorded here; verify them in the repository
settings before the outgoing maintainer leaves.

### Continuity exercise

Before handing over, ask a willing reviewer to use public material to
trace one open finding, identify its criterion and revision, locate
the upstream thread and explain the next action and required checks.
Compare their result with the register. Correct any ambiguity in the
owning guide. This exercise needs no write access or confidential material.

If the maintainer is unavailable, reviewers may gather public evidence
and identify urgent cases. Defer disputed decisions until an authorized
maintainer can act. Keep [security reporting](../SECURITY.md#reporting-a-vulnerability)
separate from [conduct reports](../CODE_OF_CONDUCT.md#enforcement).
At handover, verify the published contact routes from a signed-out view.
Confirm the recipients' consent before listing a primary or alternate
contact. Never forward a private report to its subject.

### What the maintainer can access

The workflow definitions in `.github/workflows/` and automation code in
`.github/scripts/` are versioned repository files. Anyone with repository read
access can inspect or clone them; a maintainer with write access can propose
changes through pull requests. Editing branch protection, Actions policies,
repository variables, Dependabot settings, or other repository controls
requires the corresponding administrative permission. GitHub secret values
are never readable after creation—even by maintainers—so confirm that the
incoming maintainer can use the configured secrets in Actions and has a secure
process for replacing them when needed.

### Access and settings checklist

1. Confirm the incoming maintainer has repository write access and can approve
   pull requests. Grant the minimum required organization/team permissions.
2. In **Settings → Branches**, verify that `main` protection requires
   `awesome-lint`, `validate-repos`, and `secret-scan`, including for
   administrators, linear history and resolved conversations. Run
   `verify-repository-settings.py` with an authenticated
   GitHub CLI session. Always use a pull request and squash merge.
   The verifier checks status contexts and branch controls. Inspect required
   reviews and applicable rulesets separately before describing what GitHub
   enforces. See the [governance review](research/2026-12-29-governance-and-maintainer-review.md#3-distinguish-github-enforcement-from-repository-policy).
3. In **Settings → General**, confirm `delete_branch_on_merge` matches the
   merge-settings state fact below and `allow_auto_merge` matches the git
   workflow section. If a co-maintainer with write access is onboarded, note
   that a merged PR of theirs loses its head branch to this setting, so keep
   any long-lived work on a separate branch.
4. In **Settings → Actions → General**, confirm workflows are enabled,
   scheduled workflows may run, SHA pinning is required, and only
   `actions/checkout`, `actions/setup-node`, and `gitleaks/gitleaks-action`
   are allowed. Update the policy before adding another action.
5. Verify repository secrets. CI uses the automatic `GITHUB_TOKEN`; local API
   checks may use `GH_TOKEN` or `GITHUB_TOKEN`, or the GitHub CLI token. Never
   put a personal token in the repository.
6. Confirm Dependabot alerts and pull requests are enabled, and identify the
   person/team responsible for reviewing action and npm updates.
7. Confirm the security-reporting destination in [SECURITY.md](../SECURITY.md)
   and the person/team who triages reports. Do not investigate a suspected
   secret in a public issue; rotate/revoke it first.

### Code security settings

Repository-level code-security features, enabled on 2026-10-20. None of them
add required status checks or interact with branch protection:

- **Private vulnerability reporting** — enabled, with GitHub's default
  report form and daily limit; no custom schema or CWE requirement.
  [SECURITY.md](../SECURITY.md) remains the public reporting policy, and
  private reports arrive in the repository's Security tab for maintainer
  triage.
- **Code scanning (CodeQL default setup)** — enabled for the GitHub Actions
  and Python languages with the default query suite, running on pushes and
  pull requests to `main` and on a weekly schedule. Alerts appear in the
  Security tab; no workflow file was added and no new status check is
  required for merge.
- **Malware alerts** — enabled; GitHub alerts the maintainer when a
  dependency in the dependency graph is identified as containing malware.
- **Secret scanning and push protection** — both enabled, with non-provider
  patterns and validity checks off. Push protection blocks pushes
  containing supported secrets at push time; the `secret-scan` gitleaks job
  runs on pushes to `main` and pull requests targeting `main`.
- **Dependabot security updates** — enabled at the repository level; the
  pull-request lifecycle rules are in the
  [dependabot section](#dependabotyml--dependency-updates) above.

### First-day verification

From a fresh clone, run the commands in the [maintenance commands](#maintenance-commands)
section in this order:

```bash
npm ci
npm test
npm run lint
python3 .github/scripts/check-markdown-links.py
python3 .github/scripts/validate-repos.py
```

Then inspect the latest `validate` and `dependency-freshness` workflow runs.
The live validator requires GitHub API access; an `API_ERROR` means metadata
is incomplete and must not be treated as evidence that a repository is gone.

### Failure triage and ownership

- `awesome-lint` or local-link failures: correct README/docs formatting or
  repository-relative paths, then rerun the local commands. A `valid git
  repository` complaint is not a formatting fault — see
  [git workflow hygiene](#git-workflow-hygiene).
- `validate-repos` hard failures: check the specific repository and API error;
  remove or replace archived, non-public or missing entries only after confirming the result.
- A `COULD NOT CHECK` or `COULD NOT RUN` line, or any exit status of 2: the
  check never reached a conclusion — a required file was missing, unreadable,
  or not UTF-8. Repair the input before trusting that run; a partial check is
  not a clean result. See the [exit-code contract](#exit-code-contract).
- `NEW_*` advisories: review evidence, then baseline, exception, or remove the
  entry according to [CRITERIA.md](../CRITERIA.md); advisories alone do not
  block a merge.
- `secret-scan` failures: inspect the log to distinguish a finding from scanner
  or infrastructure failure. For a confirmed exposed credential, revoke or
  rotate it and follow [SECURITY.md](../SECURITY.md). For scanner failures,
  restore scanning and rerun; an incomplete scan is not a clean result. Push
  scans occur after commits reach GitHub and cannot prevent initial exposure.
- Action or npm freshness reports: open/update a dependency PR and let the
  normal validation checks verify it; do not edit generated advisory state as
  a substitute for review.

Record the current maintainer, backup maintainer, Dependabot reviewer, and
security contact in the repository’s private team/on-call documentation.
Keep those names out of this public guide unless the project explicitly wants
them public.

## Maintenance commands

Run the six executable Python scripts from the repository root. The
[file inventory](#file-inventory) also lists two imported modules,
`gh_api.py` and `pr_scope.py`. Neither is a standalone command.

Authentication is optional for public repository validation and Action
freshness checks, but recommended for full scans (see [`.env.example`](../.env.example)).
The [settings verifier](#verify-repository-settingspy) requires an authenticated
account with repository administration read access.

| Command                                                      | Purpose                                          |
| ------------------------------------------------------------ | ------------------------------------------------ |
| `npm ci`                                                     | Install locked dev dependencies                  |
| `npm run lint`                                               | awesome-lint format check (list rules)           |
| `npm test`                                                   | Validator regression tests (unittest)            |
| `python3 .github/scripts/verify-repository-settings.py`     | Read-only branch-protection drift check          |
| `python3 .github/scripts/check-markdown-links.py`            | Check all repository-relative Markdown links     |
| `python3 .github/scripts/report-external-links.py`           | Report non-GitHub README link health (advisory)  |
| `python3 .github/scripts/report-advisory-triage.py`          | Group advisories and flag overdue reviews        |
| `python3 .github/scripts/validate-repos.py`                  | Full live validation of every listed GitHub repo |
| `python3 .github/scripts/validate-repos.py --pr-base <base-sha>` | Check changed entries against a locally available base commit |
| `python3 .github/scripts/validate-repos.py --baseline-audit` | Star audit over the LOW_STARS baseline           |
| `python3 .github/scripts/report-action-freshness.py`         | Pinned-Action SHA freshness table                |
| `python3 -m json.tool .github/advisory-baseline.json`        | Validate baseline JSON                           |
| `python3 -m json.tool .github/repo-exceptions.json`          | Validate exceptions JSON                         |

Expected healthy output: `npm run lint` reports successful linting; all tests
pass; check-markdown-links prints `PASS: all repository-relative Markdown
links resolve` and exits 0; validate-repos prints `SUMMARY: 0 hard failure(s)`
with advisory counts and exits 0. `ACCEPTED EXCEPTIONS` appears only when
one or more flags were actually waived in the selected scope. A status of 2
means the run was incomplete.

For the weekly check, use the [scheduled run history command](#check-scheduled-runs).

## Listing reviews

Use the [December reconciliation](reviews/README.md#2026-12-29-reconciliation)
as an example of matching flags to earlier reviews. Compare the upstream
commit and listed claim before reusing prior evidence. A flag can remain
outside the baseline after editorial review.

Start with the [review index](reviews/README.md), previous decisions and
[calendar](ROADMAP.md#review-cadence). For a list-wide assessment, record
the reviewed commit with `git rev-parse HEAD`, disclose local changes and run
`python3 .github/scripts/validate-repos.py` without `--pr-base`. A PR scan
cannot establish that a previous finding has cleared. Run the quarterly
commands below for star and exception reconciliation.

Check the [eligibility register](reviews/README.md#eligibility-register) for
earlier findings under the current and former names. Verify owner and history
before carrying a finding forward. Check linked threads before any authorized
follow-up to avoid duplicate requests. For license questions, verify the
contact against the relevant file history or project ownership records.
Use the [clarification procedure](#clarify-an-upstream-finding) to record the contact and thread.
At monthly triage, check each open row against current files, linked discussions and the listing on `main`.
Record the response or next question. A draft removal remains a proposal.

Compare each signal with the baseline, the current README and the evidence
for that project. Investigate unavailable results before reporting a
resolution. In the annual review, also inspect unflagged listings for
relevance, current ownership, implementation, claims and applicable
[software terms](#verify-software-licensing). For a reported change, focus
on the affected project and verify the report against current sources.

Publish substantive findings using the [review template](reviews/README.md#review-template)
in a documentation PR. Keep listing corrections, individual removals and
authorized registry edits in separate follow-ups. Follow the
[response and correction procedure](reviews/README.md#follow-up-and-corrections).
Link the final evidence and decision in the index after verifying the result.
A wording correction can resolve an editorial finding while the external
link still requires manual review. See the [follow-up log](reviews/README.md#follow-up-log).

For skill catalogs, distinguish the submission rules from evidence that
maintainers apply them. Check a concrete change and its review history.
Limit any licensing or verification claim to the component the evidence
covers. See the [catalog reassessment](reviews/2026-12-29-editorial-reassessment.md).

### Quarterly advisory review

Run the baseline audit and triage report together:

```bash
python3 .github/scripts/validate-repos.py --baseline-audit
python3 .github/scripts/report-advisory-triage.py
```

Review baseline changes separately. Confirm any `UNLISTED` entry against
the list history and distinguish it from a resolved signal. Never remove a
list entry based on star count alone. Check exception evidence before the
review date. Record whether to retain, revise or retire the waiver and
keep any authorized registry update separate from the report.

## Community PR review

### Conflicts and reconsideration

Apply the same [criteria](../CRITERIA.md) to owner-affiliated and external
projects. A deciding maintainer with a material personal or financial
interest should disclose the relevant relationship without personal details,
invite an uninvolved reviewer to examine the evidence and defer a disputed
ruling until independent input is available. Record who made the decision
and why. Do not require contributors to disclose relationships or imply
an independent review occurred without evidence.

For a [challenge](../contributing.md#reconsidering-a-decision), recheck the
claim, criterion, pinned revision and any new evidence. Reply in the
existing thread where possible. Explain the outcome and what would change
it. Link corrections in the [follow-up log](reviews/README.md#follow-up-log).
Silence alone never establishes ineligibility. Keep private conduct and
security reports out of public editorial records.

### Establish what is being submitted

Read the proposal, commits, complete diff, comments and outstanding review
threads. Record the base and head SHAs. For a list entry, apply
[CRITERIA.md](../CRITERIA.md) and the [submission checklist](../contributing.md#pre-submission-checklist).
Check for an existing entry under another name or URL, choose the primary
category, and check alphabetical placement and one factual sentence.

Use public evidence proportionate to the claim:

- Compare the PR account with the project owner, linked commits, releases
  and maintainer records. Organization ownership and an individual's role
  are different claims. Report what you could verify. Accept independent
  submissions without asking for personal identification or private data.
- Check [software licensing](#verify-software-licensing), recent activity,
  source, tests and documentation. Link to a specific revision for contested
  claims. Separate optional integrations from defaults, prototypes from
  deployed features and planned capabilities from current ones.
- For adoption or reproduction claims, identify who ran what, on which
  version, and any invitation or sponsorship disclosed. Distinguish reading
  a report from reproducing it. Welcome voluntary disclosures, including AI
  assistance. Apply the same evidence standard to everyone.
- For removals, confirm a missing destination separately from an API outage.
  A 404 alone cannot explain why it is unavailable. Follow redirects, shared
  commits, tags and maintainer statements before substituting a successor.
  Recheck its capabilities even when lineage is clear. Follow the
  [contested removal procedure](../contributing.md#removing-or-replacing-an-entry).
  Correct mistakes publicly in the original thread and update the decision
  record, as in [the Xucion follow-up](https://github.com/CodeSigils/awesome-agent-trust/pull/100#issuecomment-8185609923).

### Verify software licensing

Apply the [software licensing criteria](../CRITERIA.md#software-licensing)
to every software submission. The validator flags missing GitHub license
metadata (null or empty object) as `NO_LICENSE`. A populated object with
a null, blank or `NOASSERTION` identifier yields `UNKNOWN_LICENSE` after
trimming whitespace. A missing `spdx_id` key or an invalid non-null type
in a populated object yields `API_ERROR`. Check the response before
making any decision about that project.
Review each signal independently. The latter can appear on
both a custom grant and a project with an eligible SDK. Compare the
component paths and current license files before reaching a decision.
See the [December examples](reviews/README.md#december-2026-findings)
and the [review of 15 unidentified licenses](reviews/2026-12-29-license-review.md).

For a mixed-license repository, compare the shipped component's actual
terms with its manifest and the standard text. Identify the clause and
its effect. Separate a changed redistribution condition from a formatting
difference. For a future grant, record both the version and the conversion
rule. For a client, check which operations run on a remote service.

1. Identify the component and revision that provide the advertised feature.
   Read the applicable license text, including subdirectory licenses, file
   headers, exceptions and any additional restrictions.
2. Compare the terms and version with [SPDX](https://spdx.org/licenses/)
   and confirm approval in the [OSI directory](https://opensource.org/licenses).
   Preserve distinctions such as `-only` and `-or-later` when reporting a
   license. An identifier alone cannot establish eligibility.
3. Check package metadata, release documentation and the PR against that
   text. For example, if the submission says MIT but the license and package
   both say ISC, request a factual correction. ISC itself qualifies.
4. Link the evidence in the review, preferably at a pinned revision. State
   which component qualifies and what remains uncertain. Request a correction
   for inaccurate claims. Defer if you cannot establish applicable terms.

| Situation | Review action |
| --- | --- |
| Multiple licenses | For alternatives (`OR`), verify a qualifying option covers the feature. For cumulative terms (`AND`), check every applicable license. |
| Open core or paid service | Verify the listed capability in the open component. Narrow the wording if it includes proprietary features. |
| Missing, custom or modified terms | Look for a license grant in the source or release. Ask for clarification if needed. Do not infer approval from a familiar title or a public repository. |
| [Business Source License 1.1](https://mariadb.com/bsl11/) | Check the specific version, effective change date and change license. A future conversion cannot qualify the current release. Verify that a qualifying license applies today. |
| [SSPL](https://opensource.org/blog/the-sspl-is-not-an-open-source-license), [Commons Clause](https://commonsclause.com/) or non-commercial restrictions | These terms alone do not qualify. Check for an alternative OSI-approved grant covering the same code. |

Treat missing detection as a prompt to investigate. If no qualifying grant
exists, explain which criterion the software fails. Do not use the advisory
baseline or a standards exception to bypass this review.

### Clarify an upstream finding

1. **Identify the right person.** A submitter can correct PR wording.
   For a project-wide question, verify the upstream owner and relevant
   maintainer using public project guidance, ownership records and file
   history. A commit alone cannot establish licensing authority. Use the
   verified public name when available and [mention the verified account](#verify-a-clarification-mention)
   in the request. If uncertain, address
   the project maintainers without guessing an identity.
2. **Choose one conversation.** Search the [register](reviews/README.md#eligibility-register),
   related PRs, open and closed issues and discussions, including former
   names. Reuse a relevant thread. Keep submission corrections in the PR.
   For an upstream question follow the project's contact policy and templates,
   including Q&A where requested. Keep [security reports](../SECURITY.md)
   private. Obtain authorization before sending messages or reminders.
3. **Make the question answerable.** Thank the recipient, identify this
   list and the exact claim, link the pinned evidence and criterion, then
   ask for the release, source path or terms that would settle the question.
   Link any related draft and explain the proposed action. Accept clarification
   of existing terms without requesting relicensing. For example:

   > Hi {public name} (@{handle}), thank you for maintaining {project}.
   > We're reviewing {feature} for Awesome Agent Trust. The {linked package}
   > names Apache-2.0, but {linked section} differs from the published text.
   > Which terms apply to {component and version}? A release link would help
   > us decide whether to narrow {linked draft} to the client.

4. **Verify and record.** Check the published URL, sender, recipient and
   text. Record the date, contact evidence, thread, related PR and next
   review in the register. Use **Awaiting response** only after verification.
   Describe each authorized listing change in its own PR with evidence,
   scope and validation. Keep contested changes in draft while material
   questions remain. Update the PR description with the upstream link.
   Keep registry changes separately authorized.

### Verify a clarification mention

- For a direct question, put the verified person's @handle in ordinary
  text in the greeting. Use the handle alone if no public name is known.
  A profile link, organization name or cross-reference alone does not
  establish that a person was mentioned. If only a role is known, address
  the maintainers and record the uncertainty in the review log.
- For an authorized correction, reread the existing message, check its
  author and edit only our own text. Preserve the evidence and discussion.
  Keep one place to answer. Link a related draft and upstream thread to each
  other without automatically tagging the same person twice. A contact
  audit alone does not authorize edits or reminders.
- Reopen the published message and check that GitHub rendered the intended
  username as a profile mention. Record the URL, identity evidence and date.
  [GitHub's mention guidance](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#mentioning-people-and-teams)
  describes access and organization membership conditions. It explicitly
  covers edited comments. A rendered mention in an issue or PR description
  does not prove delivery or readership. Keep the existing review dates.

### Recheck replies and license changes

Review active threads and related PRs using the [review calendar](ROADMAP.md#review-cadence).
Include edited comments, nested replies, accepted answers, closed threads,
PR body changes and new commits. Link the response, verify the responder's
role and compare the cited release with the actual grant. A thread closure,
a promise to change terms or a green check cannot settle eligibility.

On a reply, relevant release or change of ownership, and before merging a
pending decision, compare the pinned revision with the current destination.
Check root and nested licenses, notices, file headers, package metadata,
published artifacts and the feature path even if the SPDX label is unchanged.
Distinguish a future conversion from a grant effective for that release.
If terms changed, record the affected versions, changed clause, remaining
uncertainty and next action in a dated follow-up. Preserve earlier evidence.

For client software, trace what leaves the machine during normal operation
and separately check optional reporting. In [ops0 validation](https://github.com/ops0-ai/ops0-cli/blob/f2b8c9eb0a7a7c9d8391fc0ec9a8fecbc361fba8/internal/cmd/validate.go#L103-L148),
the client submits files for validation before checking the telemetry setting
for a separate report. Disabling that report does not make validation local.

Use the [reminder guidance](#give-a-decision-in-the-pr-conversation) as
review points. Monitoring is read-only. Report new evidence, incomplete
checks and decisions due to the maintainer. Never infer consent from silence.
After an authorized decision, verify the listing on `main` and update the
[follow-up log](reviews/README.md#follow-up-log).

### Validate the reviewed change

Before approving a fork run, match its repository, event and head SHA to
the PR. Inspect what will run, including workflow, script, package and
dependency changes. Keep untrusted code away from credentials and privileged
runners. For a listing, apply the reviewed Markdown diff to a disposable
checkout of current `main` and use the trusted base's tooling. Do not execute
the listed project's code merely to assess inclusion.

Run lint, tests and local link checks from the maintenance commands above.
For a combined checkout use `python3 .github/scripts/validate-repos.py --pr-base <base-sha>`
with the exact base used for that checkout. Check the parents of a cached
test merge before relying on it. If the base is unavailable, report the
check as incomplete. Separate changed-entry failures from existing full-list
issues. A low star count alone needs neither a waiver nor a change request.

### Give a decision in the PR conversation

For an external submission use GitHub's review actions on the reviewed
commit. These are editorial decisions. A solo maintainer can merge without
a required approval, so check the discussion even when GitHub shows green.

| Decision | When to use it | Next step |
| --- | --- | --- |
| Approve | The entry meets the criteria and the wording is accurate. | Thank the contributor and merge once the required checks pass. |
| Request changes | A specific correction is necessary. | Link evidence, explain the impact and offer wording where useful. Review the revision and approve when addressed. |
| Comment | A suggestion is optional or a question would help. | Say whether the contributor needs to respond. |
| Defer | Evidence or validation is incomplete. | Leave the PR open, explain the uncertainty and say what would resolve it. |
| Close | A confirmed exclusion, duplicate or unresolved substantive issue prevents inclusion. | Cite the criterion and explain what would justify reconsideration. |

Defer and close are dispositions, not GitHub review buttons. For your own
PR, record the rationale in the description or a comment. Never self-approve.
Keep sensitive findings in the [private reporting channel](../SECURITY.md).

Address the contributor by @username, thank them, acknowledge useful
disclosures, explain what you checked and give the next action. Use the PR
conversation instead of opening a separate discussion. Adapt the wording
to the evidence. Two examples:

> Hi @username, thanks for the submission. The SDK guide says the merchant
> contacts the buyer. Could you change “asks the buyer” to “supports buyer
> approval”? I'll review the update on this branch.

> Hi @username, thanks for linking the replay report. I checked the verifier
> and the license. The entry accurately describes archive integrity checks.
> I'm approving it for Audit Trails & Observability.

After about seven days without a reply, consider a friendly reminder. After
about fourteen days, consider a small editorial fix if the contributor
permits maintainer edits and the maintainer has authorized the change.
Explain the edit, preserve intent and attribution, and rerun checks. Leave
substantive changes to the contributor. These are flexible reminders.
Silence alone never implies consent or warrants closure.

### Merge and follow through

Recheck the head SHA, diff, review decisions, resolved conversations and
the three required checks on that head. Revisit new commits before merging.
For an authorized external merge use
`gh pr merge N --squash --match-head-commit <reviewed-sha>`. Preserve the
contributor's authorship and review the squash message for unintended trailers.

Confirm GitHub reports the merge, fetch and prune, fast-forward a clean local
`main`, and verify the resulting entry and attribution. Follow the full-list
validation and CodeQL runs on the merge SHA. Report failures with links and
distinguish pre-existing problems from regressions. Confirm local status and
branch cleanup. Revisit this guide and the roadmap for affected decisions.

## Git workflow hygiene

- **Squash-merge every PR.** For community contributions follow the
  [review procedure](#community-pr-review). For same-repository work use
  `gh pr merge N --squash --delete-branch` after review.
- **Start new branches from a synced main**: `git switch main && git pull --ff-only`
  first. A merge to main can leave other open PR branches behind (and
  sometimes conflicting), even though strict up-to-date is disabled.
- **Merge related PRs oldest-first**, and prefer ready contributor PRs before
  routine Dependabot PRs when practical. This reduces avoidable BEHIND/conflict
  churn and review disruption.
- **A behind branch alone needs no sync.** Test against current `main`
  locally. Request a refresh for a conflict or a concrete dependency on
  the new base. Explain why. Prefer a normal merge of the base into the
  branch when a refresh is needed. Never rewrite a contributor's branch.
  For an authorized rebase of your own branch, first verify its remote
  tip and use `git push --force-with-lease=refs/heads/<branch>:<verified-sha> origin HEAD:<branch>`.
  Stop and inspect if the lease fails.
- **Lint on a local branch.** If awesome-lint reports an invalid repository,
  check the remote and upstream with `git remote -v` and `git branch -vv`.
  A new local review branch can track the verified base temporarily with
  `git branch --set-upstream-to=origin/main`. Publish only to the intended
  feature branch with `git push -u origin HEAD` when authorized.
- **`git branch -d` rejects squash-merged branches** — "not fully merged" is
  expected, because the squash commit isn't a descendant of the branch tip.
  Confirm the content is on main, then delete with `-D`.
- **Auto-merge is optional** for reviewed maintainer work. Never use it to
  skip human review of dependency updates or to queue external contributions.
  For queued merges, wait for the merge before verifying automatic branch
  deletion. Prune only confirmed merged, same-repository branches.
- **Leave fork branches intact.** A contributor allowing maintainer edits
  does not authorize rewriting or deleting their branch. Cleanup applies
  to our local review branches and our own remote branches only.

## 2026-12-02 Actions incident

During GitHub's [Webhooks and Actions incident](https://www.githubstatus.com/),
the required validation checks did not report for PRs #72, #79, and #80. The
approved fork run for [PR #72](https://github.com/CodeSigils/awesome-agent-trust/pull/72)
remained [queued without jobs](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/46868897651),
and attempts to rerun or cancel it failed. No validation runs appeared for
the other two PR heads during the incident. Repository configuration and branch
protection were not changed; the platform incident matched the symptoms but
did not establish the cause of each individual missing run.

GitHub resolved the incident on December 2 and reported that some lost workflow
events needed to be repeated. On December 3, reopening the PRs triggered fresh
successful runs for [#79](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/47061425977)
and [#80](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/47061457531),
and both were merged. The stuck #72 run had no usable logs. After its branch
was brought current and its required checks passed, [#72](https://github.com/CodeSigils/awesome-agent-trust/pull/72)
merged on December 5, 2026.
For similar missing runs, check platform status, retrigger through normal PR
events after recovery, and escalate a persistently stuck run with its URL and
timestamps. Do not bypass required checks.

## Review cadence

Use the [roadmap calendar](ROADMAP.md#review-cadence) for the full cadence.

- **GitHub** runs the [scheduled checks](#check-scheduled-runs). The triage
  report reads advisory counts and exception review dates. It does not read
  upstream conversations or decide whether a listing qualifies.
- **Maintainers** check the [register](reviews/README.md#eligibility-register)
  and related PRs weekly. [Recheck the evidence](#recheck-replies-and-license-changes)
  when a reply, release or change of terms arrives. After about seven days,
  consider a friendly reminder. Around day fourteen reassess the evidence
  under the [follow-up guidance](#give-a-decision-in-the-pr-conversation).
  These are review points. Public messages require authorization.
- **Optional personal monitoring** can flag replies and review dates sooner.
  A personal watch is separate from repository automation. Keep the public
  thread links, decisions and next review dates in the register so another
  maintainer can follow up without access to the watch.

At the [quarterly review](#quarterly-advisory-review), compare the
[review log](reviews/README.md#follow-up-log) with the baseline's `reviewed`
date and each exception's `review_after`. A dated report does not renew
either registry.

### Architecture reassessment

Use the [peer comparison](research/2026-12-29-awesome-list-comparative-assessment.md)
for examples of validation and review practices. Check current GitHub
documentation and live settings before adopting another project's controls.
Use the [complexity baseline](research/README.md#maintenance-complexity-baseline)
at the existing six-month review. Investigate changes that repeatedly
increase maintenance work or spread one decision across several modules.

Before expanding the toolchain, compare the proposed change with the
[engineering baseline](research/2026-12-29-maintenance-architecture-and-sustainability.md) and its
[proposed complexity budget](research/2026-12-29-maintenance-architecture-and-sustainability.md#proposed-complexity-budget).
Check recurring failures, affected callers, update workload and measured
wait times. Reassess on 2027-06-29 or at an [earlier trigger](research/2026-12-29-maintenance-architecture-and-sustainability.md#reassessment).
Record the comparison in the [research index](research/README.md).

Use the [30-day study](research/2026-12-29-ci-and-maintenance-costs.md#reproduce-the-sample)
to compare CI completion gaps. Report missing runs separately and cap
potential waiting time at the merge timestamp.

The proposals do not change the [merge procedure](#merge-and-follow-through),
required checks, Python support policy or dependency schedules.

## State facts

Validation and merge procedures reviewed 2026-12-29. Other settings
retain their previously recorded scope.

- `validate.yml` runs 3 jobs (awesome-lint, validate-repos, secret-scan).
  `main` requires all three checks and applies branch protection to
  administrators. Linear history and resolved conversations are required.
  Strict synchronization is disabled and the solo maintainer needs no
  independent approval. Every repository-managed workflow job uses the pinned
  `ubuntu-26.04` runner label.
- Merge settings: `allow_auto_merge` is `true` and `delete_branch_on_merge` is
  `true` (enabled 2026-10-05), so a merged same-repo head branch is removed
  without maintainer action. Fork PR branches are unaffected by design.
- GitHub Actions are enabled with SHA pinning required; the allow-list permits
  only `actions/checkout`, `actions/setup-node`, and
  `gitleaks/gitleaks-action`.
- `dependency-freshness.yml` reports action SHA drift, external README-link
  health and exception triage every Monday. `validate.yml` checks live advisory drift.
  `dependabot.yml` opens weekly update PRs.
- Validator baseline: 2 INACTIVE, 37 LOW_STARS, 18 NO_LICENSE, and 5
  UNVALIDATED_LINK entries;
  the single registered exception waives two soft flags. Live repository state
  is refreshed by the scheduled validator run.
- Code security (enabled 2026-10-20): private vulnerability reporting, CodeQL
  default setup (GitHub Actions + Python, alerts only), malware alerts,
  secret scanning, and push protection are on; non-provider patterns and
  validity checks are off. See the
  [code security settings](#code-security-settings) section.
- The [review index](reviews/README.md) tracks open editorial findings.
  The roadmap tracks deferred
  considerations such as Layer-2 machine checks for recognized non-GitHub
  code hosts and scheduled settings verification.

Last reviewed: 2026-12-29.

<!-- Revision history:
- 2026-12-29: verify the rendered recipient of clarification requests and distinguish delivery from publication.
- 2026-12-29: document continuity and conflict handling, separate maintenance
  submissions, clarify guide updates and link the complexity baseline.
- 2026-12-29: distinguish the PR-only working rule from the settings verifier's scope.
- 2026-12-29: distinguish unknown license identifiers from malformed GitHub responses.
- 2026-12-29: link the comparative review of 19 curated lists.
- 2026-12-29: link the CI sample and distinguish completion gaps from actual waits.
- 2026-12-29: link the advisory reconciliation and clarify evidence reuse.
- 2026-12-29: index the engineering baseline and link reassessment triggers.
  Existing operating procedures remain in effect.
- 2026-12-29: distinguish the six executable scripts from two helper modules
  and clarify the monthly settings check's access requirement.
- 2026-12-29: reconcile the [foundation profile replacement](reviews/README.md#foundation-profile-correction) with the advisory baseline.
- 2026-12-29: move validation to 06:17 UTC, preserve independent reports
  after failures and disable checkout credential persistence in both workflows.
- 2026-12-29: document scheduled run checks and recovery, distinguish
  maintainer follow-up from optional personal alerts and link the README schedule.
- 2026-12-29: document upstream questions, response verification, changes to
  license terms, client data flows and recovery from GitHub rate limits.
- 2026-12-29: document how to verify and record license contacts.
- 2026-12-29: retire the unlisted Xucion LOW_STARS record after verifying
  the removal and successor. Keep the 25 new signals outside the baseline.
- 2026-12-29: link the license review and document clause, conversion and service checks.
- 2026-12-29: document how to check catalog review evidence and component scope.
- 2026-12-29: distinguish unknown license terms from empty metadata in advisory triage.
- 2026-12-29: check existing upstream requests before following up.
- 2026-12-29: document eligibility tracking and verify the Cullis SDK scope on main.
- 2026-12-29: reconcile workflow triggers, validation scope, local checks and
  reporting behavior with the scripts. Link the agent routing guide.
- 2026-12-29: verify the DID and ERC-8004 corrections on main. The external
  link signals still apply because the names and destinations did not change.
- 2026-12-29: document review discovery, evidence, reconciliation and follow-up.
- 2026-12-29: map the regression modules and focused discovery command.
- 2026-12-29: document the Python 3.11 minimum and local Ruff audit.
- 2026-12-29: document visibility failures, malformed API responses and
  case-insensitive repository comparisons.
- 2026-12-29: align full and PR URL selection, separate unlisted signals
  from resolutions, expand read-only protection checks and clarify workflow roles
- 2026-12-29: document manual license review, component scope and conflicting
  metadata without changing license detection or CI
- 2026-12-29: document community review, fork safety, contributor feedback
  and verification after merge. Reconcile sync and branch cleanup guidance.
- 2026-12-29: remove the unavailable TEE-backed Private Memory entry after
  checking the proposed replacement. Record the evidence in the roadmap
  and drop the stale test count from the validation instructions.
- 2026-12-12: update the pinned setup-node action from v7.1.0 to v7.2.0;
  Node 24, npm caching, and the required validation checks remain unchanged
- 2026-12-04: normalize GitHub URL queries and fragments consistently for full
  and PR-scoped validation, preserving exception matching
- 2026-12-03: record the Actions incident, recovery evidence, and remaining
  validation gate for the affected contributor PR
- 2026-12-02: remove the unavailable GoPlus AgentGuard list entry after a
  confirmed GitHub 404 and unsuccessful successor search; no automation or
  advisory-baseline change
- 2026-12-02: scope PR repository lookups to changed entries using the event
  base commit; retain full scheduled/main checks and list-wide structural gates
- 2026-11-09: renew the `capiscio/capiscio-rfcs` LOW_STARS and NO_LICENSE
  exception through 2027-05-09 after confirming its public, non-archived,
  standards-focused scope; licensing remains unresolved
- 2026-10-30: extract the coverage rationale into docs/CODE-COVERAGE.md, add a
  research-first issue register and links from MAINTENANCE/AGENTS/contributing,
  harden the Action-freshness fixture and regex, add targeted coverage tests
  (109 regression tests, 99% branch mode), and remove a time-dependent test;
  state facts unchanged
- 2026-10-30: add a code-coverage rationale section with the measured
  branch-mode baseline, the reason coverage is not a CI gate, and the isolated
  `uvx` command to reproduce it; no test or workflow change, state facts
  unchanged
- 2026-10-27: make advisory-triage return exit 2 when state files cannot be
  read, close external-link HTTP error responses, and add regression coverage
  for both failure paths; update the test count to 75
- 2026-10-27: pin every GitHub Actions job to `ubuntu-26.04` rather than the
  moving `ubuntu-latest` label; remove the obsolete `RUNNER_X86_64` override
  from the handover checklist
- 2026-10-26: remove the DMCA-blocked `arian-gogani/nobulex` entry after the
  live GitHub API returned HTTP 451; this restores complete repository
  validation for unrelated pull requests
- 2026-10-20: document the code-security posture — private vulnerability reporting, CodeQL default setup (GitHub Actions + Python, alerts only), malware alerts, secret scanning, and push protection — and add a state-facts bullet; none of these settings add required checks
- 2026-10-20: expand the dependabot section — separate version updates from repository-level security updates, record the documented PR limits and default cooldown, and add the alert/PR lifecycle rules and 30-day rebase window that govern the weekly review
- 2026-10-20: reword the review-cadence reference to match the advisory-only star policy — supporting evidence on PRs with advisory signals is invited but optional
- 2026-10-17: remove the deleted trailingai/trailing entry (HTTP 404) from the README, clear its LOW_STARS baseline row, and reconcile the validator baseline to 39 LOW_STARS entries
- 2026-10-05: enable `delete_branch_on_merge`, replace the manual-prune rule with the setting, and state that a fork PR's branch is never deleted because it lives in the contributor's repository
- 2026-10-05: correct the merge rule — `--auto` cannot delete the head branch at merge-request time because the PR is still open, so the merged branch must be pruned by hand instead of trusting `--delete-branch`
- 2026-10-05: refresh a stale branch with `git push --force origin HEAD:<branch>` over the SSH remote instead of a token-bearing HTTPS URL, and reconcile the documented test count with the suite; 73 regression tests
- 2026-10-05: lead `.env.example` with the `gh auth login` path instead of instructing maintainers to mint a personal access token
- 2026-09-27: guard the external-link reporter's README read so an undecodable file exits 2 with `COULD NOT CHECK` instead of crashing or claiming zero links, and assert that the file inventory matches `.github/scripts/`; 68 regression tests
- 2026-09-27: describe the roadmap as a dated decision record with the outstanding work in its `Future considerations` section, so this guide and the roadmap agree on what each file is for
- 2026-09-27: cover the Action-freshness reporter with ten regression tests; report an unreadable workflow under `COULD NOT CHECK` and exit 2 rather than crashing; record the test suite's own exit scheme and the advisory scripts' crash-visibility in the exit-code contract; 65 regression tests
- 2026-09-27: adopt one exit-code contract for the check scripts — 0 clean, 1 findings, 2 could not run — so an incomplete run is distinguishable from a clean failure set; 55 regression tests
- 2026-09-27: document that `npm run lint` fails on an unpushed branch because the branch-to-remote pairing is local state, and that `--repo-url` must not be used to silence it
- 2026-09-27: exclude image destinations from the external-link report so badge images are not reported as links, and pin the real README link set with a golden test; 47 regression tests
- 2026-09-27: match link destinations instead of whole links so badge-wrapped links report their outer target; 45 regression tests
- 2026-09-23: clarify that external contributor PRs are not auto-merged
- 2026-09-23: record the advisory baseline for standards entry links (A2A, ERC-8004, W3C x2) and defer Layer-2 code-host checks
- 2026-09-23: enable auto-merge and update the git workflow hygiene section
- 2026-09-23: document git workflow hygiene (squash merges, stale-branch refresh, clone/branch-delete pitfalls)
- 2026-09-23: reconcile maintenance docs with validator and criteria changes (non-GitHub entry-link advisories, recognized-code-host + license criteria)
- 2026-09-20: remove AINRP after evidence review and reconcile advisory counts
- 2026-09-14: fix malformed-input handling, preserve reporting failures, and clarify secret-scan triage; 30 regression tests
- 2026-09-15: record branch protection requiring awesome-lint, validate-repos, and secret-scan for all users, including administrators
- 2026-09-15: document credential-exposure response in SECURITY.md and align the handover checklist with all required checks
- 2026-09-15: add a token-safe, read-only branch-protection verifier for maintainer-run settings reviews
- 2026-09-15: add weekly advisory monitoring for non-GitHub README links without a token or repository changes
- 2026-09-15: replace the stale Google-hosted A2A documentation URL found by the first external-link report
- 2026-09-15: add external-link reporting to the system overview
- 2026-09-15: classify non-404/410 external-link failures as unknown to avoid false broken-link reports
- 2026-09-15: remove the independent-approval requirement because the repository has one maintainer; retain all required checks and administrator enforcement
- 2026-09-15: clear the resolved nmcitra/ktp-rfc LOW_STARS baseline entry and reconcile test, workflow, and advisory counts
- 2026-09-15: enforce GitHub Actions SHA pinning and document the repository setting
- 2026-09-15: restrict GitHub Actions to checkout, setup-node, and gitleaks
- 2026-09-15: add weekly token-free advisory triage reporting without state-file changes
- 2026-09-15: clarify quarterly evidence rules for baseline and exception edits
- 2026-09-15: mark standalone Python maintenance utilities executable
- 2026-09-15: document maintainer-only Ruff audit scope and subsequent clean-up
- 2026-09-14: initial maintenance guide covering all automation, scripts, advisory state files, and commands
- 2026-09-14: reflect hardened exception/baseline input validation (malformed records reported, not crashed) and up-to-date test count (27)
- 2026-09-14: add new-maintainer handover, access verification, first-day checks, and failure-triage guidance
- 2026-09-14: document full-history checkout required by the Gitleaks push-range scan
- 2026-09-14: document workflow/script permissions and Python quality expectations
- 2026-09-14: add before/after-action maintenance directive to prevent documentation drift
- 2026-09-14: correct workflow diagram merge semantics, trigger labeling, and lint-output expectation
- 2026-09-14: clarify that workflow execution and protected-merge enforcement are separate controls
- 2026-09-14: require post-action tandem review of MAINTENANCE.md and ROADMAP.md
-->
