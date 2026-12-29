# Maintenance architecture, complexity growth and long-term sustainability

**Engineering assessment · 2026-12-29 · For discussion**

| Record | Scope |
| --- | --- |
| Baseline | [CodeSigils/awesome-agent-trust at 3fe714a](https://github.com/CodeSigils/awesome-agent-trust/tree/3fe714a4202579e6c4ee4b21cee5b47c962e1793) |
| Decision sought | How can a community list keep reliable checks while limiting maintainer time, toolchain churn and the impact of changes? |
| Current position | Python remains in use. Go is under investigation. No migration, new gate, schedule change or merge exception has been approved. |
| Next review | 2027-06-29, or earlier on a [material change](#reassessment) |

[CodeQL timings](#codeql-and-merge-latency) · [Go feasibility](#go-feasibility) ·
[Risk register](#risk-register) · [Research priorities](#research-priorities) ·
[Reproduce the measurements](#evidence-and-reproduction)

## Executive summary

**Keep the standard-library Python implementation.** The immediate costs are
concentrated in the validator, the npm dependency tree and time spent waiting
for CI. A Go port would leave the npm tree and the dependencies behind all six
observed Dependabot PRs in place.

1. Measure the effect of waiting for both CodeQL analyses. The last analysis
   finished a median **32.5 seconds after the three required checks** in the
   sample. Preserve scanning. Evaluate a narrower waiting policy for low-risk
   documentation only after agreeing who handles subsequent failures.
2. Keep the validator focused. Its 564 lines account for nearly half the Python
   implementation. On the next cross-cutting change, check whether separating
   pure advisory decisions from API and CLI handling reduces the affected scope.
3. Investigate the cost of the single npm tool before changing languages.
   Dependabot volume so far is modest. Preserve security updates and require
   evidence that a replacement catches the list defects that matter.

## Scope and method

This assessment covers maintenance tooling, tests, dependency updates and CI.
It excludes the security of listed projects. It uses repository history,
GitHub PR and check metadata, live configuration and primary documentation
checked on 2026-12-29. The [evidence appendix](#evidence-and-reproduction)
identifies the revisions, samples and calculations.

The history includes a concentrated remediation effort on December 29.
There is no longitudinal record of maintainer hours or defects avoided.
File counts measure change exposure. They cannot establish how many hours
a change cost or how many failures it caused.

## Historical progression

Physical Python lines include comments and blank lines. Implementation
includes helper modules. Tests include shared fixtures. The last column
counts Markdown bullets with GitHub destinations, a consistent proxy that
can include repeated repositories and excludes other hosts.

| Snapshot | Revision | Implementation files | Implementation lines | Test lines | GitHub bullets |
| --- | --- | ---: | ---: | ---: | ---: |
| Jul 31 | `e3d38e9` | 1 | 204 | 0 | 138 |
| Aug 31 | `2662aa8` | 3 | 426 | 197 | 136 |
| Sep 30 | `4bc59a8` | 7 | 960 | 976 | 134 |
| Oct 31 | `10b8b49` | 7 | 970 | 1,505 | 138 |
| Nov 30 | `64feec5` | 7 | 970 | 1,506 | 140 |
| Dec 28 | `3de32af` | 8 | 1,070 | 1,743 | 141 |
| Dec 29 | `3fe714a` | 8 | 1,187 | 2,038 | 143 |

Implementation grew 482% from a small July base while GitHub bullets grew
3.6%. November was flat. The December 29 change alone added 117 net
implementation lines and 295 net test lines. Extending that day's rate
would greatly exaggerate likely growth.

The [coverage record](../CODE-COVERAGE.md#validation-review-measurement-2026-12-29)
shows 109 tests on October 30, 117 on December 2 and 142 on December 29.
Combined statement and branch coverage was 99%, 98% and 99% respectively.
The [latest validation job](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52543675035/job/162567701835)
reported 0.317 seconds inside unittest. Reviewing and maintaining fixtures may take
more effort than running the suite. Prefer tests of observable decisions, failure modes
and exit codes over tests that mirror internal control flow.

## Architecture and blast radius

Of 54 commits after October 31, ten touched Python implementation files.
Seven of those touched the validator. All ten also changed tests and seven
changed documentation under `docs/`. They touched a median of 5.5 files
each, including documentation. The observed range was 2–12 files. A file
changed in the same commit is evidence of coordination, not necessarily
a runtime dependency.

| Component | Lines | What a mistake affects | Boundary to preserve |
| --- | ---: | --- | --- |
| [validate-repos.py](../../.github/scripts/validate-repos.py) | 564 | Required checks, live metadata, exception handling and reports | Keep hard failures, advisories and incomplete runs distinct |
| [gh_api.py](../../.github/scripts/gh_api.py) | 77 | Validator, Action freshness and settings reads | Test authentication, failure handling and redaction across callers |
| [pr_scope.py](../../.github/scripts/pr_scope.py) | 64 | Selection of changed PR repositories | Require the exact base and test renames, removals and changed URLs |
| [check-markdown-links.py](../../.github/scripts/check-markdown-links.py) | 56 | Required local link check | Preserve offline use and state the limits of fragment checking |
| [report-external-links.py](../../.github/scripts/report-external-links.py) | 139 | Weekly external link results | Separate a remote failure from a report that did not run |
| [report-advisory-triage.py](../../.github/scripts/report-advisory-triage.py) | 126 | Exception deadlines and advisory counts | Keep state read-only |
| [report-action-freshness.py](../../.github/scripts/report-action-freshness.py) | 90 | Action pin reviews | Preserve unknown results on failed lookups |
| [verify-repository-settings.py](../../.github/scripts/verify-repository-settings.py) | 71 | Maintainer assurance about branch protection | Retain read-only access and distinguish drift from unreadable settings |

The validator's [102-line main function](https://github.com/CodeSigils/awesome-agent-trust/blob/3fe714a4202579e6c4ee4b21cee5b47c962e1793/.github/scripts/validate-repos.py#L459-L560)
selects scope, loads state, coordinates network calls and builds results.
A waiver mistake could hide a signal on every run. A scope mistake could
omit a changed entry while PR checks look healthy. Preserve the independent
full scan. Consider extracting a pure decision function when another feature
needs the same rules. Avoid a package split driven solely by line count.

## Runtime and dependency sustainability

**Python.** Six executable scripts and two helpers use the standard library.
The documented minimum is 3.11. CI uses the runner's `python3` with no
version matrix or package installation. The runner image label does not
pin a Python patch. The [quality guide](../MAINTENANCE.md#python-quality-expectations)
keeps Ruff and coverage.py optional. The documented `uvx` commands are
ways to run isolated audits. Neither uv nor a type checker is required.

Keep a single primary CI interpreter while compatibility incidents remain
rare. Exercise the minimum version on compatibility-sensitive changes and
at reassessment. Consult the [Python lifecycle](https://devguide.python.org/versions/)
before raising the floor. If invalid result shapes cause repeated defects,
first narrow the typed boundary after JSON validation. Compare an optional,
version-recorded type audit with targeted tests before introducing a gate.

**Node.js.** [Validation](../../.github/workflows/validate.yml) selects Node
**24** for linting. The [sampled runner](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52543675035/job/162567702260)
and local environment reported Node **24.24.0** and npm **11.21.3**.
The patch is an observation. The separate validator job invokes `npm test`
using runner tooling, which delegates to Python. It does not run setup-node.
Review the [Node release lifecycle](https://nodejs.org/en/about/previous-releases)
independently of the pinned setup action.

[package.json](../../package.json) declares only `awesome-lint` 2.3.0.
The [lockfile](../../package-lock.json) contains 327 non-root package paths
and 301 distinct package names. Those counts describe the locked graph,
not a vulnerability count. Replacing the npm test alias alone would leave
the lint dependency tree intact.

**Update workload.** From inception through this snapshot, Dependabot opened
six PRs. Four updated Actions ([#2](https://github.com/CodeSigils/awesome-agent-trust/pull/2),
[#3](https://github.com/CodeSigils/awesome-agent-trust/pull/3),
[#51](https://github.com/CodeSigils/awesome-agent-trust/pull/51),
[#92](https://github.com/CodeSigils/awesome-agent-trust/pull/92)).
The two npm PRs were security fixes
([#53](https://github.com/CodeSigils/awesome-agent-trust/pull/53),
[#81](https://github.com/CodeSigils/awesome-agent-trust/pull/81)).
A maintainer handled another npm alert in
[#59](https://github.com/CodeSigils/awesome-agent-trust/pull/59).
None arose from Python dependencies.

Keep [existing weekly grouping](../../.github/dependabot.yml) for now.
It already batches minor and patch version updates per ecosystem.
[GitHub distinguishes version and security groups](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference#groups).
A monthly version schedule would not have prevented those two security PRs.
If routine reviews repeatedly displace editorial work, trial monthly version
updates for one ecosystem and compare review time and update age. A smaller
open-PR limit constrains simultaneous work but can leave updates waiting.
Keep security fixes independent and timely.

## CodeQL and merge latency

### What the checks actually require

On December 29, GitHub reported [default CodeQL setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configure-code-scanning)
for Python and GitHub Actions, with the default query suite and weekly scans.
The [branch protection check](../MAINTENANCE.md#verify-repository-settingspy)
reported three required checks on `main` — `awesome-lint`, `validate-repos`
and `secret-scan`. Administrators were included, strict branch freshness
was off, and the repository ruleset query returned no rulesets.

GitHub distinguishes [required status checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-status-checks)
from [code scanning merge protection](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/manage-your-configuration/set-merge-protection).
Neither mechanism required CodeQL here at the snapshot. Waiting for all the
analysis jobs was a delivery practice. The current [merge procedure](../MAINTENANCE.md#merge-and-follow-through)
also calls for verifying validation and CodeQL on the merged revision.

### What the timings show

All twelve final PR heads in the [sample](#pull-request-timing-data)
had successful checks. Eleven changed Markdown only, including agent
instructions and the list itself. One changed advisory state and docs.
All merged on December 29. No Python implementation PR was in this sample.

| Metric in seconds | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| Python analysis job | 37 | 45.5 | 66 |
| Actions analysis job | 26 | 33 | 41 |
| Required validate-repos job | 4 | 6 | 8 |
| Last analysis completion minus last required completion | 14 | 32.5 | 54 |

The two analysis jobs overlapped. Adding their durations would overstate
elapsed time. The median completion gap for the eleven Markdown-only changes
was 34 seconds. Across all twelve PRs the gaps totalled 394 seconds.
This is potential waiting time if a reviewer was ready at that instant.
It does not measure active labor or billed minutes. The sample cannot show
that a recent speedup is durable or that source growth caused slower scans.

On the [main push after PR #130](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52543673668/job/162567707018),
the Python job took 51 seconds, including 11 seconds to initialize CodeQL
and 33 seconds in the analysis step. Even if Python tests took no time,
those separate steps would remain. A language rewrite has no demonstrated
benefit for this delay.

### Options and recommendation

| Option | Expected effect | Risk and recommendation |
| --- | --- | --- |
| Keep default setup and collect more data | Preserves current scanning and provides a better estimate across weeks | Preferred now. Track queue delay, job durations and actual reviewer wait separately. |
| Change when maintainers wait | May reduce pre-merge delay on selected documentation PRs. CI usage is unchanged. | First experiment if delays matter. An alert might arrive after merge. Keep a named reviewer responsible for the result. |
| Use advanced setup with path filters | Can avoid some jobs on selected paths | Defer. GitHub's [workflow options](https://docs.github.com/en/code-security/reference/code-scanning/workflow-configuration-options) distinguish trigger filters from analysis scope. A skipped [required workflow may remain pending](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onpushpull_requestpull_request_targetpathspaths-ignore). Review branch rules, workflow permissions, pins and fork behavior before any trial. |
| Larger runners or query changes | Could help if resource pressure or query cost dominates | No evidence of saturation. Follow [GitHub's performance guidance](https://docs.github.com/en/code-security/reference/code-scanning/troubleshoot-analysis-errors/analysis-takes-too-long) to inspect logs and parallelism before adding cost or changing coverage. |
| Schedule-only scanning or disabling a language | Removes some immediate analysis work | Reject for this use case. It delays feedback on code and workflow changes, including changes from contributors. |

**Proposed experiment, subject to approval.** Over at least four weeks,
collect 30 PR heads if volume permits. Stratify by prose, listing, policy,
code and workflows. Record the base and head, runner, queue time, last
required completion, last analysis completion, review-ready time and merge
time. Report sample sizes and median and 90th percentile gaps. Include
failed, skipped and cancelled runs separately. If the sample is small,
extend collection instead of extrapolating.

Only four sampled PRs (#122, #123, #124 and #127) changed files exclusively
under `docs/`. Their median completion gap was 24.5 seconds. File paths alone
cannot establish whether any of these changes would qualify as prose-only.

If reviewers are regularly waiting, first simulate proceeding on **prose-only**
edits under `docs/`. Exclude executable examples, agent instructions,
README listings used as validator input, state files, dependencies, tests,
workflows, security policy and any ambiguous change. Do not waive a required
check, an unresolved discussion or editorial review. Recheck live protection
before any pilot. Keep the existing wait for higher-risk changes.

A maintainer could then approve a limited trial with normal scanning enabled.
Verify the exact PR head and follow both post-merge runs. Stop the trial on
missed follow-up, a late actionable finding, misclassification or changed
protection. Restore the previous waiting practice. Even a successful pilot
would shorten the pre-merge wait only. A handoff that waits for post-merge
CI still incurs that second wait.

## Technology alternatives

| Option | Maintenance and dependencies | Evidence needed |
| --- | --- | --- |
| Keep Python and current linting | Lowest transition cost. Existing fixtures, workflow names and CLI contracts stay intact. | Track real compatibility failures, toil and dependency PRs. |
| Python with selective typing | Clarifies result shapes. A mandatory checker adds version and configuration work. | Identify defects a checker catches beyond runtime validation and tests. |
| Replace npm linting with Python | Could remove the locked npm tree if all npm use is retired. A custom Markdown lint engine transfers rule maintenance to the project. | Compare with awesome-lint on real README revisions and deliberately invalid examples. Preserve community conventions and check names. |
| Go standard-library CLI | Static types and standard tooling. Requires a second implementation during transition and a toolchain update plan. | Demonstrate equivalent output, failure handling and lower total maintenance effort. |
| JavaScript or TypeScript consolidation | Could reuse the Node environment and lint ecosystem. TypeScript adds a build or type-checking choice. | Show a smaller dependency and contributor burden than the existing standard-library scripts. |
| Rust or shell | Rust brings a new build and dependency surface. Shell makes structured API data and error contracts difficult to test. | Reconsider only for a new distribution or deployment constraint. |

### Go feasibility

Go provides [formatting](https://pkg.go.dev/cmd/gofmt) and
[coverage tooling](https://go.dev/doc/build-cover) with a
[Go 1 compatibility commitment](https://go.dev/doc/go1compat).
Its [release policy](https://go.dev/doc/devel/release) still requires
toolchain upgrades. Check [CodeQL build behavior for compiled languages](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/manage-your-configuration/codeql-for-compiled-languages)
before estimating CI cost. No Go version was benchmarked here.

If the need emerges, prototype one read-only operation outside production
CI. Start with advisory comparison on frozen JSON, then changed-entry
selection and recorded HTTP responses. Use the same input corpus on both
implementations. Cover malformed data, case folding, inaccessible base
commits, missing licenses, token redaction, API errors, partial comparisons
and the existing [exit-code contract](../MAINTENANCE.md#exit-code-contract).
Run no live mutations and keep secrets out of fixtures.

Compare cold and warm execution, runner setup, CodeQL time, dependency count,
update volume, reviewer effort for the same change and installation steps.
Count the work of maintaining ports and rewriting tests. An equivalent result
on frozen data alone cannot demonstrate lower operational cost.

**Migration decision.** Advance only if a recurring problem survives a
smaller Python change, the pilot preserves all decision-critical fixtures,
a maintainer can own the toolchain and measured savings justify transition
and rollback costs. If promoted, switch one command at a time behind its
existing interface. Keep the Python path available until verified. Stop
on unexplained differences or a net increase in upkeep. Decide npm removal
separately. A Go port alone removes none of today's npm dependencies.

## Growth scenarios

These are illustrative twelve-month planning ranges through December 2027.
They are conditional on what maintainers choose to build. The recent
two-month increase was 217 implementation lines and 533 test lines.
Repeating those increments six times gives about 2,500 and 5,200 lines,
respectively. Repeating a remediation cycle is a stress case.

| Scenario | Implementation lines | Test lines | What drives the change |
| --- | ---: | ---: | --- |
| Maintenance only | 1,300–1,600 | 2,200–2,800 | A few focused fixes and fixtures, no new services |
| Continued expansion | 2,000–3,000 | 3,500–5,500 | Repeated scope, reporting and validation work at roughly the recent pace |
| New automation infrastructure | 3,500–5,500+ | 6,000–9,000+ | Persistent license monitoring, editorial state, retries and notification logic |

The range endpoints are judgment calls, not statistical bounds. A new
persistent service also adds credentials, availability and recovery duties
that line counts miss. The most useful predictor is the number of systems
a routine change must touch.

## Risk register

Likelihood and impact are qualitative judgments for the next year under
continued feature growth. They estimate review priorities, not incident rates.

| Exposure | Likelihood | Impact | Mitigation and signal to revisit |
| --- | --- | --- | --- |
| Scope or waiver regression | Medium | High | Test PR and full-scan decisions together when shared logic changes. Investigate false passes immediately. |
| License drift hidden by stable metadata | High | High | Keep [component checks and author follow-up](../MAINTENANCE.md#recheck-replies-and-license-changes). Review changed terms and release evidence. |
| API failures or exhausted quotas | Medium | High | Reuse pinned evidence, preserve [bounded recovery](../MAINTENANCE.md#github-api-limits-during-review) and track incomplete runs. |
| Transitive npm updates consume review time | Medium | Medium | Separate security fixes from routine updates. Track alert age and maintainer minutes. |
| Python version or type regressions | Low | Medium | Check the supported floor when introducing new syntax or APIs. Record reproducible failures. |
| Maintenance and test drift | Medium | High | Keep operational guidance in one place. Track how many callers and fixtures must change together. |
| Delayed scanning feedback | Medium | High for executable changes | Keep both analyses and post-merge ownership. Review late findings and cancellation rates before changing waits. |

## Proposed complexity budget

These are prompts for discussion. They introduce no automated thresholds.

- Preserve zero required third-party Python packages unless a concrete
  failure justifies one. Account for updates, credentials and recovery
  before adding a service, new registry, workflow or required check.
- Keep one primary Python CI runtime. Evaluate a second only after a
  reproducible support gap. Keep coverage and lint experiments optional.
- Inspect cohesion near 700–800 lines in one module or 2,000 implementation
  lines overall. Review earlier if the same decision changes several callers.
  Split only when that isolates a specific source of failures.
- Favor replacing or simplifying an existing step before adding another
  maintenance loop. Record what can be removed, who owns the change and
  how to revert it.

## Research priorities

| Order | Question | Deliverable before a decision |
| --- | --- | --- |
| 1 | Is waiting for CodeQL consuming reviewer time? | Multi-week timing sample and a simulated prose-only waiting policy |
| 2 | Which npm costs are avoidable? | Separate routine and security PR effort. Compare lint rule parity on historical failures, ordering, links, badges and formatting. Retain the current linter on unexplained differences. |
| 3 | Can the validator change more locally? | Trace the next policy change through callers and tests. Compare a pure function extraction with leaving it in place. |
| 4 | Would a runtime change pay for itself? | First test Python compatibility and optional typing against actual defects. Consider the [Go pilot](#go-feasibility) only if a recurring cost remains. |

## Reassessment

The next maintainer review is **2027-06-29**. Revisit sooner for a proposed
migration, new runtime dependency, repeated support failures, changes to
merge protection, persistent CI delays, missed security updates or an
expansion trigger above. Compare like-for-like snapshots, list exceptions
and record which proposals were adopted, declined or deferred. Preserve
this baseline and link the next dated report from the [research index](README.md).

## Evidence and reproduction

### Repository snapshots

Run from the root of a full clone. The commands read historical objects
without checking out old revisions. The fixed revisions, rather than a
moving date filter, define the snapshot boundaries.

```bash
python3 - <<'PY'
import json
import subprocess

def git(*args):
    return subprocess.check_output(["git", *args], text=True)

for rev in "e3d38e9 2662aa8 4bc59a8 10b8b49 64feec5 3de32af 3fe714a".split():
    print(rev, end=" ")
    for folder in (".github/scripts", "tests"):
        paths = git("ls-tree", "-r", "--name-only", rev, folder).splitlines()
        files = [p for p in paths if p.endswith(".py")]
        print(len(files), sum(len(git("show", f"{rev}:{p}").splitlines())
                              for p in files), end=" ")
    rows = git("show", f"{rev}:README.md").splitlines()
    print(sum(r.startswith("- [") and "](https://github.com/" in r for r in rows))

packages = json.loads(git("show", "3fe714a:package-lock.json"))["packages"]
paths = [p for p in packages if p]
print(len(paths), len({p.rsplit("node_modules/", 1)[-1] for p in paths}))
PY
```

For the change-impact sample, use the same revision interval and count
all changed paths for each implementation commit. The interval contains
linear history. Inspect names for test and documentation changes.

```bash
git log --format='%h' 10b8b49..3fe714a -- .github/scripts
git log --format='%h' 10b8b49..3fe714a -- .github/scripts/validate-repos.py
git rev-list 10b8b49..3fe714a -- .github/scripts | while read -r rev; do
  git diff-tree --no-commit-id --name-only -r "$rev" | wc -l
done
```

For dependencies, filter [all PRs by Dependabot](https://github.com/CodeSigils/awesome-agent-trust/pulls?q=is%3Apr+author%3Aapp%2Fdependabot+created%3A%3C%3D2026-12-29)
through the snapshot. Confirm the author and update category from the PR
body, then check lockfile history for manual fixes. Reproduce the test
measurement with the [coverage procedure](../CODE-COVERAGE.md#reproduce).
Keep measurement tools outside required CI.

### Pull request timing data

The sample uses the twelve most recently updated merged PRs at the snapshot,
sorted below by number. Values are seconds. Python links to the CodeQL run
containing both analyses. Validator links to the run with all required jobs.
Only #125 included a non-Markdown file.

| PR | Head | Python | Actions | Validator | Completion gap |
| --- | --- | ---: | ---: | ---: | ---: |
| [#118](https://github.com/CodeSigils/awesome-agent-trust/pull/118) | `ad9f90b` | [45](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52535739586) | 32 | [7](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52535739335) | 36 |
| [#119](https://github.com/CodeSigils/awesome-agent-trust/pull/119) | `a8ef1f3` | [44](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52535783210) | 37 | [4](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52535788266) | 26 |
| [#121](https://github.com/CodeSigils/awesome-agent-trust/pull/121) | `213dd31` | [66](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52536990966) | 41 | [4](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52536998633) | 54 |
| [#122](https://github.com/CodeSigils/awesome-agent-trust/pull/122) | `e695065` | [37](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52536075690) | 34 | [5](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52536078485) | 14 |
| [#123](https://github.com/CodeSigils/awesome-agent-trust/pull/123) | `535a51b` | [43](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52537350183) | 30 | [4](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52537355390) | 18 |
| [#124](https://github.com/CodeSigils/awesome-agent-trust/pull/124) | `5afa0dd` | [43](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52538695547) | 30 | [6](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52538701490) | 41 |
| [#125](https://github.com/CodeSigils/awesome-agent-trust/pull/125) | `a50c548` | [44](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52539033695) | 29 | [7](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52539037527) | 25 |
| [#126](https://github.com/CodeSigils/awesome-agent-trust/pull/126) | `5b82786` | [48](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52540516917) | 26 | [7](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52540521470) | 27 |
| [#127](https://github.com/CodeSigils/awesome-agent-trust/pull/127) | `e4b376a` | [48](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52540777418) | 38 | [6](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52540784622) | 31 |
| [#128](https://github.com/CodeSigils/awesome-agent-trust/pull/128) | `8bc6867` | [48](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52541669567) | 36 | [5](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52541674704) | 34 |
| [#129](https://github.com/CodeSigils/awesome-agent-trust/pull/129) | `8b5c7be` | [46](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52542821722) | 34 | [6](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52542826022) | 39 |
| [#130](https://github.com/CodeSigils/awesome-agent-trust/pull/130) | `eef0b11` | [55](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52543429902) | 32 | [8](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52543436188) | 49 |

Inspect each PR using authenticated GitHub CLI. For example:

```bash
gh pr view 130 --repo CodeSigils/awesome-agent-trust \
  --json headRefOid,statusCheckRollup \
  --jq '{head: .headRefOid, jobs: [.statusCheckRollup[] |
    {name, startedAt, completedAt, conclusion, detailsUrl}]}'
```

Match the final head SHA, check names and attempt before calculating.
Subtract `startedAt` from `completedAt` per job. For the gap, take the
later completion time of `Analyze (python)` and `Analyze (actions)` and
subtract the latest completion among `awesome-lint`, `validate-repos` and
`secret-scan`. Exclude the separate short check named `CodeQL` from this
calculation. A negative gap would mean both analyses finished first.
Report the median of the individual differences. Reruns and log expiry may
limit later reproduction. Keep the table as the observation at review time.

To check enforcement again, inspect all three surfaces with appropriate
read access. These commands show current configuration only. A permissions
error leaves the affected setting unverified.

```bash
repo=CodeSigils/awesome-agent-trust
gh api "repos/$repo/code-scanning/default-setup" --jq '{state,languages,query_suite,schedule}'
gh api "repos/$repo/branches/main/protection" --jq '.required_status_checks'
gh api "repos/$repo/rulesets" --paginate --jq '.[] | {name,target,enforcement}'
```

If rulesets are present, inspect applicable rules and bypasses before
drawing conclusions. Consult the [live verification procedure](../MAINTENANCE.md#verify-repository-settingspy)
for the remaining protections.
