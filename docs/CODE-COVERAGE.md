# Code Coverage and Test Quality

This file is the evidence-backed register for test coverage, test-quality
issues, and the official guidance behind each decision. Read it together with
[docs/MAINTENANCE.md](MAINTENANCE.md) (operations and commands) and
[docs/ROADMAP.md](ROADMAP.md) (dated decisions). MAINTENANCE remains
authoritative for how the repository is operated; this file is authoritative
for why coverage is measured the way it is and what evidence supports each
test-quality decision.

## Research-first rule

Before changing a test, a coverage number, or a workaround:

1. Reproduce the behavior with the smallest command that exercises the real
   code path.
2. Find official guidance from GitHub, Python, coverage.py, or the relevant
   upstream project. Prefer primary documentation over blog posts.
3. Record the link and state what it establishes. A link without a claim is
   not evidence.
4. If no official source exists, label the statement **Local observation** and
   say what was measured. Never present a local workaround as upstream policy.
5. Add or update an entry in the issue register below, including the decision
   and how it was verified.
6. Review this file with MAINTENANCE and ROADMAP in the same change, then add a
   dated revision-history row.

## Policy

Coverage is a maintainer diagnostic, not a CI gate. CI runs the test suite
through `npm test`; it does not install `coverage` and does not enforce a
percentage. That matches the existing policy for Ruff and type checkers in
MAINTENANCE: the runtime scripts use only the standard library, and a
measurement tool would add a third-party dependency, a version pin, and a
failure mode that is not a product failure. The behavioral gate remains the
regression suite, the live validator, and the exit-code contract.

Branch coverage is the primary signal because most scripts here are decision
tables: a line can execute while the failing side of an `if` never does.
coverage.py records both destinations of a conditional and marks a partial
branch when only one was taken
([branch coverage](https://coverage.readthedocs.io/en/latest/branch.html),
[how coverage.py works](https://coverage.readthedocs.io/en/latest/howitworks.html)).
A coverage drop is a prompt to inspect the changed branch, not an automatic
failure. Do not add a hard threshold without an explicit review of its version
pin and maintenance cost.

The [engineering assessment](research/2026-12-29-maintenance-architecture-and-sustainability.md#historical-progression)
compares suite growth with implementation size and measured runtime.
Use this register for coverage measurements and test decisions.

## Reproduce

Run the suite with branch measurement, without adding a repository dependency:

```bash
uvx --from coverage coverage run --branch \
  --data-file=/tmp/awesome-agent-trust.coverage \
  -m unittest discover -s tests
uvx --from coverage coverage report \
  --data-file=/tmp/awesome-agent-trust.coverage \
  --include='.github/scripts/*' -m
```

`uvx` resolves coverage.py into an isolated environment and `--data-file`
keeps the working tree clean; the options are documented under
[`coverage run`](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html).
The test command is the discovery form documented by `unittest`
([test discovery](https://docs.python.org/3/library/unittest.html#test-discovery)).
For line-only coverage, rerun without `--branch`.

## Baseline: 2026-10-30

At that date, 109 tests passed. This historical measurement predates the
PR-scope module and does not measure its newer tests. Branch-mode measurement:

| Script                          | Statements | Missed | Branches | Partial | Cover (branch mode) |
| :------------------------------ | ---------: | -----: | -------: | ------: | ------------------: |
| `check-markdown-links.py`       |         36 |      1 |       22 |       2 |                 95% |
| `gh_api.py`                     |         41 |      0 |       12 |       0 |                100% |
| `report-action-freshness.py`    |         54 |      1 |       22 |       1 |                 97% |
| `report-advisory-triage.py`     |         68 |      1 |       22 |       1 |                 98% |
| `report-external-links.py`      |         84 |      1 |       14 |       1 |                 98% |
| `validate-repos.py`             |        342 |      1 |      162 |       2 |                 99% |
| `verify-repository-settings.py` |         46 |      1 |       14 |       1 |                 97% |
| **Total**                       |    **671** |  **6** |  **268** |   **8** |              **99%** |

Line-only coverage is also 99% (665 of 671 statements). The six unexecuted
statements are the `raise SystemExit(main())` entry points listed below. The
eight partial branches are loop-exit and defensive paths; they are not hidden
product failures.

## PR-scope measurement: 2026-12-02

The branch-mode command above passed 117 tests and measured 716 statements,
8 missed statements, 284 branches, 10 partial branches, and 98% overall. The
new `pr_scope.py` measured 29 statements, none missed, 10 branches, one partial
branch, and 97%; `validate-repos.py` measured 358 statements, three missed,
168 branches, three partial branches, and 99%. The older table remains the
historical baseline; this measurement is not a CI coverage threshold.

## Validation review measurement: 2026-12-29

The branch-mode command above passed 144 tests across eight scripts.
The percentage combines statements and branches.

| Script | Statements | Missed | Branches | Partial | Cover (branch mode) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `check-markdown-links.py` | 36 | 1 | 22 | 2 | 95% |
| `gh_api.py` | 41 | 0 | 12 | 0 | 100% |
| `report-action-freshness.py` | 60 | 1 | 24 | 1 | 98% |
| `report-advisory-triage.py` | 85 | 1 | 30 | 1 | 98% |
| `report-external-links.py` | 90 | 1 | 16 | 1 | 98% |
| `pr_scope.py` | 42 | 0 | 14 | 0 | 100% |
| `validate-repos.py` | 412 | 1 | 194 | 2 | 99% |
| `verify-repository-settings.py` | 50 | 1 | 18 | 1 | 97% |
| **All scripts** | **816** | **6** | **330** | **8** | **99%** |

## Remaining gaps and why

- **Entry-point lines are outside in-process coverage.** The final
  `raise SystemExit(main())` / `sys.exit(main())` lines in
  six CLI scripts run during direct invocation, outside the unittest
  imports. The settings verifier is a manual check. coverage.py
  does not trace a plain subprocess unless it is started with coverage
  ([subprocess measurement](https://coverage.readthedocs.io/en/latest/subprocess.html)).
  The link checker and advisory triage have subprocess smoke tests. Exercise
  other entry points via the documented maintainer commands or their workflows.
- **Defensive branches stay intentionally narrow.** Unreadable files, retry
  exhaustion, summary writes, and malformed JSON are covered where a test can
  create the condition deterministically. Do not contort a unit test to reach
  an environment-only path; add a subprocess or integration test when the
  behavior matters.
- **No percentage threshold.** A high number is not proof of correctness. The
  issue register is where a real risk gets a named test and a named source.

## Issue register

Copy this row shape for a new entry:

| Field | Content |
| :--- | :--- |
| ID | `CC-NNN` |
| Issue | One sentence describing the risk. |
| Evidence | Official link and the specific claim it establishes. If none exists, write **Local observation** and the measurement. |
| Decision | The recommended solution and why it is preferred over the workaround. |
| Status | `open`, `implemented YYYY-MM-DD`, or `superseded`. |
| Verification | Test name or command that proves the decision. |

Current entries:

| ID | Issue | Evidence | Decision | Status | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| CC-001 | Pinned Actions need an immutable reference, and the local freshness regex also needs a version comment. | GitHub's secure-use reference says a workflow dependency lockfile supersedes SHA pinning for adopters; otherwise pin to a full-length commit SHA because tags are mutable ([secure use](https://docs.github.com/en/actions/reference/security/secure-use)). CodeQL's unpinned-tag guidance shows the full-SHA plus trailing `# vN` convention ([CodeQL](https://codeql.github.com/codeql-query-help/actions/actions-unpinned-tag/)). | Keep full-length SHA pins. The trailing comment is required by this repository's `PINNED` regex, not by GitHub; the fixture uses the real `actions/checkout` SHA and asserts the parsed major. Anchor the regex to action step lines so comments and `run:` text do not match. | implemented 2026-10-30 | `ActionFreshnessReportTests` (current/stale/unknown, real SHA, `v7` row, commented-out pin ignored). |
| CC-002 | Line coverage can hide an untested branch in decision-table code. | coverage.py documents branch measurement and partial branches ([branch coverage](https://coverage.readthedocs.io/en/latest/branch.html)). | Measure in branch mode and record both statement and branch figures. | active | Baseline table above. |
| CC-003 | The test command must discover the suite the same way CI does. | Python documents `python -m unittest discover` and its import rules ([test discovery](https://docs.python.org/3/library/unittest.html#test-discovery)). | Use the discovery form in local commands and `npm test`; do not hand-list test modules. | active | `npm test`; commands above. |
| CC-004 | A test that relies on import-time `NOW` becomes a time bomb. | Python documents timezone-aware datetimes and their comparison semantics ([datetime](https://docs.python.org/3/library/datetime.html)). **Local observation:** `check_repo` defaults to import-time `NOW`, so a fixture dated 2026-09-01 would trip `INACTIVE` after 2027-09-01. | Pass an explicit `now=` in tests that assert a non-INACTIVE result. | implemented 2026-10-30 | `test_token_scoped_404_retries_without_credentials`. |
| CC-005 | A mocked call can pass while the real request contract is wrong. | Python documents `assert_called_once_with` and call inspection on mocks ([unittest.mock](https://docs.python.org/3/library/unittest.mock.html)). | Assert request URLs, token/timeout arguments, and retry counts where the contract matters. | implemented 2026-10-30 | `GhApiTests`, `ActionFreshnessReportTests.latest_sha_*`. |
| CC-006 | Entry-point `SystemExit` lines are not traced by in-process tests. | coverage.py documents subprocess measurement as a separate mode ([subprocess](https://coverage.readthedocs.io/en/latest/subprocess.html)). | Do not fake an entry point in-process. Use a subprocess smoke test where it is safe, and document the remaining lines as a measurement boundary. | active | Link-checker and triage subprocess tests; baseline notes. |
| CC-007 | A set-based inventory test does not fail on duplicate mentions. | **Local observation:** `documented` is a set, so duplicates collapse; the real failure is a backticked `.github/scripts/<name>` that is not on disk. | Keep the set comparison and document its actual failure mode; do not claim duplicates fail. | implemented 2026-10-30 | `ScriptInventoryTests`. |
| CC-008 | An unanchored `uses:` search can report commented-out or `run:` text. | GitHub's workflow syntax defines `uses` as a step key ([workflow syntax](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions#jobsjob_idstepsuses)). **Local observation:** `re.search` matched any line containing the pattern. | Anchor `PINNED` to a step line (`^\s*(?:-\s*)?uses:`) and keep a regression test for comments and `run:` text. | implemented 2026-10-30 | `test_main_ignores_pins_that_are_not_action_step_lines`. |
| CC-009 | Full-list live validation lets unrelated broken entries block contributor PRs. | **Local observation:** the scheduled validator reported an existing `NOT_FOUND`; GitHub documents that PR workflows normally test a merge commit ([events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request)). | Compare the checked-out README to the exact event base SHA; fail closed if the base is unavailable. Keep full scans on main and schedules. | implemented 2026-12-02 | `tests/test_pr_scope.py`; scoped CLI smoke check. |
| CC-010 | Query strings and fragments were included in repository identities, breaking exception matching. | **Local reproduction:** adding `#readme` to an excepted repository caused a false unlisted-exception configuration error. | Parse URL paths consistently in full and PR-scoped scans. | implemented 2026-12-04 | `tests/test_pr_scope.py`; fragment and query regression cases. |
| CC-011 | HTTP and mixed-case GitHub links escaped validation while our contributor graph generated a star advisory. | [Python URL parsing](https://docs.python.org/3/library/urllib.parse.html#urllib.parse.urlsplit) separates the host, path, query and fragment. **Local observation:** the old case-sensitive matcher missed links the host classifier accepted. | Share repository parsing, flag unsupported entry destinations and exclude the administrative graph in prose. | implemented 2026-12-29 | `test_full_and_changed_scope_agree_on_github_links` and `test_unsupported_destinations_are_visible_to_reviewers`. |
| CC-012 | Disappearing entries could look like quality improvements. | **Local observation:** the removed Xucion entry appeared resolved in the full scan and unavailable in the star audit. | Compare repository signals with current README membership. Skip unlisted lookups and suppress false resolutions for unavailable projects. | implemented 2026-12-29 | Full, scoped, missing-input and star audit tests. Both live reports classified Xucion as `UNLISTED`. |
| CC-013 | Protection checks missed disabled linear history and conversation resolution. | [GitHub branch protection](https://docs.github.com/en/rest/branches/branch-protection#get-branch-protection) returns separate enabled flags. **Local observation:** a fixture with both disabled previously passed. | Verify each independently without modifying protection. | implemented 2026-12-29 | `test_linear_history_and_resolution_are_required_independently` and the read-only live check. |
| CC-014 | Authenticated access could admit non-public projects or score malformed metadata. | [GitHub repository fields](https://docs.github.com/en/rest/repos/repos#get-a-repository) and local private and incomplete fixtures. | Require public visibility and check field types before scoring. | implemented 2026-12-29 | `test_non_public_repositories_fail_even_when_authenticated` and `test_malformed_metadata_fails_without_quality_signals`. |
| CC-015 | Case changes could duplicate requests or falsely clear a baseline signal. | [GitHub repository parameters](https://docs.github.com/en/rest/repos/repos#get-a-repository) ignore case. | Normalize repository comparisons and retain link labels. | implemented 2026-12-29 | `test_case_only_changes_preserve_repository_signals_but_not_link_labels`. |
| CC-016 | Malformed protection contexts raised a type error. | Local fixture with an object in the context array. | Report drift without crashing. | implemented 2026-12-29 | `test_malformed_check_names_report_drift_without_crashing`. |
| CC-017 | Malformed HTTP destinations could abort the weekly report. | [Python URL parsing](https://docs.python.org/3/library/urllib.parse.html#urllib.parse.urlsplit) documents unmatched brackets raising ValueError. Local reproduction stopped extraction before checking a valid sibling. | Report unknown and continue without requesting the invalid host. | implemented 2026-12-29 | `test_malformed_http_targets_do_not_interrupt_valid_checks` |
| CC-018 | A malformed Action tag could crash the report or imply a stale pin. | GitHub [references](https://docs.github.com/en/rest/git/refs#get-a-reference) and [annotated tags](https://docs.github.com/en/rest/git/tags#get-a-tag) identify the target by object type and SHA. A local null target raised TypeError. | Validate both responses before comparing pins. Report unknown on invalid targets. | implemented 2026-12-29 | `test_malformed_tag_responses_do_not_suggest_an_update` and `test_main_reports_unknown_for_every_lookup_failure_it_catches` |
| CC-019 | A populated license object with `NOASSERTION` produced no advisory in a local `check_repo` reproduction. | GitHub’s [repository response](https://docs.github.com/en/rest/repos/repos#get-a-repository) includes `license.spdx_id`. Five [priority findings](reviews/README.md#december-2026-findings) returned this value despite differing terms. | Report `UNKNOWN_LICENSE` separately from missing metadata and leave eligibility to manual review. | implemented 2026-12-29 | `test_license_detection_distinguishes_noassertion_from_absence` and `test_unknown_license_is_nonblocking_and_has_its_own_baseline` |
| CC-020 | Populated license records with null or blank IDs passed silently. | The [GitHub REST schema](https://github.com/github/rest-api-description/blob/969698b2f8d0d511d3ed208a3868d0772d4f5df6/descriptions/api.github.com/api.github.com.json) requires `spdx_id` in `nullable-license-simple` and permits null. | Flag null, blank and trimmed `NOASSERTION` as unknown. Missing or non-string, non-null fields in populated objects fail metadata validation. | implemented 2026-12-29 | Eight failing subcases passed after the fix in `test_nullable_and_blank_spdx_ids_need_manual_review` and `test_malformed_spdx_field_fails_before_scoring`. |
| CC-021 | The external-link fixture failed after the MCP specification replaced a GitHub directory. | [mdast-util-from-markdown](https://github.com/syntax-tree/mdast-util-from-markdown#syntax) parses CommonMark independently of the Python extractor. | Regenerate the expected destinations from parsed links and definitions. | updated 2026-12-29 | Version 2.0.3 identified eight distinct external destinations. Only the MCP URL was new. Recheck with the external-link module and full suite. |

## Review protocol

- Update the baseline table and the revision history whenever the test suite or
  a measured script changes materially.
- Re-read MAINTENANCE's Python quality expectations and ROADMAP's open items in
  the same pass. If the files disagree, resolve the drift before closing the
  change.
- Add a dated ROADMAP revision row for a policy change, not for a routine test
  count refresh.
- Keep the register short and evidence-backed. Delete a superseded entry only
  after its replacement is recorded.

## Revision history

- 2026-12-29: record CC-021 and refresh the expected links without changing test count or extractor behavior.
- 2026-12-29: add CC-020 and refresh branch coverage after 144 tests.

- 2026-12-29: link the engineering assessment without changing the coverage baseline.

- 2026-12-29: add CC-019 and refresh branch coverage after 142 tests.

- 2026-12-29: add CC-017 and CC-018. Record all eight scripts after 140 tests.
- 2026-12-29: verified all 138 test names and bodies across eight modules
  after the split. [Unittest discovery](https://docs.python.org/3/library/unittest.html#test-discovery)
  and branch-mode coverage remained unchanged.
- 2026-12-29: reran the 138 tests after UTC and fixture cleanup on Python
  3.11 and 3.14. Branch-mode totals remained unchanged.
- 2026-12-29: add CC-011 through CC-016 and measure URL, advisory and
  branch-protection regression coverage across 138 tests.
- 2026-12-04: record URL identity regression coverage for full and PR scans.
- 2026-12-02: record PR-scoped validation and the 117-test, 98% branch-mode
  measurement; retain the earlier measurement as a historical baseline.
- 2026-10-30: create this register; move the coverage rationale out of
  MAINTENANCE; record the 109-test, 99% branch-mode baseline; add the
  research-first rule and issue register; link it from MAINTENANCE, AGENTS, and
  contributing.
