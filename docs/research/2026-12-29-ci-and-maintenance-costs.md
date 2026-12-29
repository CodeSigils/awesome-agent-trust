# CI waiting time and maintenance costs

29 December 2026 · [Source snapshot](https://github.com/CodeSigils/awesome-agent-trust/tree/3fe714a4202579e6c4ee4b21cee5b47c962e1793) · [Initial assessment](2026-12-29-maintenance-architecture-and-sustainability.md)

**Keep default CodeQL, the existing review procedure and the current toolchain.**
The strongest case for reducing wait time would be a reviewer repeatedly
blocked on a completed editorial review. The available timestamps cannot
establish that. The linter supplies distinct checks and the latest licensing
change required only three lines of production Python.

## Thirty-day retrospective

The [merged PR search](https://github.com/CodeSigils/awesome-agent-trust/pulls?q=is%3Apr+is%3Amerged+merged%3A2026-11-30..2026-12-29)
returned 48 PRs through #130, including the original twelve. The final day
was still in progress. Seven heads (#72, #81, #92, #93, #95, #97 and #99)
lacked a complete analysis pair in the rollup. Missing checks do not imply
a zero-second scan or establish why a job was absent.

On [#79](https://github.com/CodeSigils/awesome-agent-trust/pull/79/checks)
both analyses finished at 17:41:46 UTC on December 2. Required checks
finished at 07:51:54 UTC the next day. Exclude that cross-day comparison
from the table. Including its negative gap leaves the overall median at 32 s.

| Files changed | Comparable PRs | Median gap | 90th percentile | Range |
| --- | ---: | ---: | ---: | ---: |
| Only under `docs/` | 11 | 31 s | 38 s | 14–41 s |
| Other Markdown-only changes | 16 | 32.5 s | 49 s | 9–54 s |
| Any Python file, including tests | 12 | 30 s | 44 s | 24–56 s |
| Baseline and documentation | 1 | 25 s | — | 25 s |
| All comparable PRs | 40 | 32 s | 43 s | 9–56 s |

All five measured jobs succeeded on those 40 heads. Ten merged before
the later analysis completed. Twenty-seven of the 40 merged on December 29.
There is too little evidence to infer a trend, assign a cause to the
runtime or estimate the effect of replacing Python.

### Simulating an earlier merge

For each candidate, count only the time between the last required check
and the earlier of merge or final analysis. Floor negative intervals at zero.
This assumes a reviewer was ready immediately and no other blockers existed.

| PR under docs only | Gap in seconds | Potential wait in seconds |
| --- | ---: | ---: |
| #82 | 34 | 34 |
| #85 | 23 | 11 |
| #87 | 36 | 5 |
| #89 | 38 | 4 |
| #94 | 26 | 26 |
| #109 | 18 | 18 |
| #116 | 32 | 32 |
| #122 | 14 | 14 |
| #123 | 18 | 18 |
| #124 | 41 | 41 |
| #127 | 31 | 31 |

Even treating all eleven as eligible gives an upper bound of **234 seconds**
across the sample. Actual savings could be zero. These paths include
maintenance instructions. A prose-only policy would require individual diff
review. Scanning costs and post-merge follow-up would remain.

Keep the [existing procedure](../MAINTENANCE.md#merge-and-follow-through).
If delays recur, record reviewer readiness and queue time during normal
reviews before considering a trial. Check [GitHub merge protection](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/manage-your-configuration/set-merge-protection)
and [analysis troubleshooting](https://docs.github.com/en/code-security/reference/code-scanning/troubleshoot-analysis-errors/analysis-takes-too-long)
before changing the setup. The evidence supports neither larger runners
nor a new scheduled workflow.

### Reproduce the sample

```bash
gh pr list --repo CodeSigils/awesome-agent-trust --state merged \
  --search 'merged:2026-11-30..2026-12-29' --limit 200 \
  --json number,mergedAt,files,headRefOid,statusCheckRollup \
  --jq '[.[] | select(.number <= 130 and .mergedAt <= "2026-12-29T14:45:00Z")]'
```

Check the returned IDs against the groups below and the eight exclusions.
Use the [job names and completion formula](2026-12-29-maintenance-architecture-and-sustainability.md#pull-request-timing-data).
Group in table order. Sort each group of gaps and take the value at
one-based rank `ceil(0.9 × count)` for the 90th percentile. Retain the
snapshot if later reruns change the rollup.

- The eleven documentation PRs are listed above.
- Other Markdown changes included #86, #100–102, #106–108, #111, #115,
  #118, #119, #121, #126 and #128–130.
- Python changes included #80, #83, #84, #88, #90, #91, #96, #103–105,
  #110 and #117.
- The remaining change was #125.

<details>
<summary>Final heads, run IDs and completion gaps</summary>

Use the run IDs in the [Actions history](https://github.com/CodeSigils/awesome-agent-trust/actions)
or with `gh run view RUN_ID`. Times are in seconds.

```text
PR head validation-run CodeQL-run gap
80 4d16ca5 47061621912 47061613597 26
82 37b4612 47062687311 47062674322 34
83 366ce11 47286656388 47286652989 39
84 9517ab3 47547665874 47547662943 24
85 ea9aafd 47548187995 47548187250 23
86 618ccbd 47550981252 47550979159 32
87 5d14f3a 47552824384 47552821825 36
88 4cb2c5b 47554851655 47554849526 24
89 f69142b 47557215381 47557213784 38
90 ebf7439 47557598935 47557597478 32
91 de69517 47558729659 47558727167 28
94 74f8d5c 48993303222 48993300875 26
96 2efdebf 50477262356 50477259273 27
100 e3c7be9 52520876401 52520869770 32
101 c94e32f 52524398080 52524394034 9
102 4b2c953 52525049110 52525045717 36
103 913fe27 52527922702 52527915500 56
104 a25351c 52528221041 52528215976 38
105 e9c3bf2 52528498458 52528491926 44
106 f8bc1be 52531839019 52531829829 33
107 feb7180 52531729867 52531728003 14
108 012ff34 52531801662 52531795968 43
109 ebc5521 52532496557 52532490901 18
110 38a86c2 52533167689 52533165463 27
111 7d9bff0 52533507997 52533502348 32
115 20e3c72 52533879417 52533873653 28
116 544f175 52535151825 52535150568 32
117 678e84e 52535479021 52535476718 39
118 ad9f90b 52535739335 52535739586 36
119 a8ef1f3 52535788266 52535783210 26
121 213dd31 52536998633 52536990966 54
122 e695065 52536078485 52536075690 14
123 535a51b 52537355390 52537350183 18
124 5afa0dd 52538701490 52538695547 41
125 a50c548 52539037527 52539033695 25
126 5b82786 52540521470 52540516917 27
127 e4b376a 52540784622 52540777418 31
128 8bc6867 52541674704 52541669567 34
129 8b5c7be 52542826022 52542821722 39
130 eef0b11 52543436188 52543429902 49
```

</details>

## Dependency review

The [Dependabot configuration](../../.github/dependabot.yml) already groups
weekly routine minor and patch updates separately for Actions and npm.
The [six observed updates](2026-12-29-maintenance-architecture-and-sustainability.md#runtime-and-dependency-sustainability)
give no reason to widen the groups or delay security fixes.
Keep major changes individually reviewable.

After installing from the [lockfile](../../package-lock.json), inspect
`npm explain cross-spawn` and `npm explain http-cache-semantics`.
The first path reaches awesome-lint through execa. The second runs through
cacheable-request and got. Neither path passes through the Python validator.
Of 71 direct dependencies in awesome-lint 2.3.0, 42 have the
`remark-lint-` prefix. These counts describe the linter's own manifest.

In memory, run the installed remark configuration on a fresh copy of the
README for each change. The original produced no messages. The probes used the README at
[the assessment merge](https://github.com/CodeSigils/awesome-agent-trust/tree/bcb32ef07710d64879842b97cd6db676817331cc).

| Single change | Observed rule |
| --- | --- |
| Remove the Awesome badge | `awesome-badge` |
| Swap the first two contents links | `awesome-toc` |
| Append an undefined reference link | `no-undefined-references` |
| Add a period to the Contents heading | `no-heading-punctuation` and `awesome-list-item` |

These probes exercise the Markdown rules only. The Python link and ordering
checks do not cover the whole table. A replacement needs the same probes,
a replay of historical failures and a comparison of maintenance effort
before retiring the existing check.

## Workflow review on 29 December 2026

On [9b43978](https://github.com/CodeSigils/awesome-agent-trust/commit/9b43978),
[CodeQL](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52555647997)
ran Actions (38 s) and Python (44 s) in parallel. Python finished 30 s after
[required validation](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52555649171).
That gap is close to the 32 s median above. GitHub's [performance guide](https://docs.github.com/en/code-security/reference/code-scanning/troubleshoot-analysis-errors/analysis-takes-too-long)
supports parallel analysis and the default query suite. Keep both languages
and PR coverage. This sample gives no reason to pay for larger runners.

On [30 November](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/46496746030),
a failed drift check skipped two independent reports. That check has since
moved out of the reporting job. Use [status checks](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions#status-check-functions)
to preserve later reports if another step fails. Follow [GitHub's least privilege guidance](https://docs.github.com/en/actions/reference/security/secure-use)
and [disable stored checkout credentials](https://github.com/actions/checkout#usage)
where later steps need only local Git history.

## Weekly schedule trial

The following scheduled validation runs used Monday 06:00 UTC. Delay is the
time until GitHub created the run, rounded down to whole minutes. It excludes
runner execution and is unrelated to CodeQL duration.

| Monday (UTC) | Run created (UTC) | Delay |
| --- | --- | --- |
| [30 Nov](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/46485485542) | 30 Nov 18:32 | 12 h 32 min |
| [7 Dec](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/47892997362) | 7 Dec 18:38 | 12 h 38 min |
| [14 Dec](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/49432131674) | 15 Dec 00:46 | 18 h 46 min |
| [21 Dec](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/50822049882) | 21 Dec 14:26 | 8 h 26 min |
| [28 Dec](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52328905784) | 28 Dec 15:43 | 9 h 43 min |

GitHub [recommends avoiding the start of the hour](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
Try Monday 06:17 UTC for validation. The 06:30 freshness runs also saw delays,
so the cause remains uncertain. Use the [weekly review](../MAINTENANCE.md#check-scheduled-runs)
for four Mondays after merge. Append both workflows' creation delays and
flag missing events separately. Compare validation's median with 12 h 32 min
and check whether freshness moved similarly. If punctuality worsens, restore
06:00 UTC. Four observations cannot establish causation.

## Validator change review

[PR #117](https://github.com/CodeSigils/awesome-agent-trust/pull/117/files)
changed nine files. Three additions in the [validator](../../.github/scripts/validate-repos.py)
registered `UNKNOWN_LICENSE` in `REPO_ADVISORIES` and classified
`NOASSERTION` in `check_repo`. Existing `compare_advisories` logic handled
the new key. The [tests](../../tests/test_validate_repos.py) added 25 lines
for metadata classification and baseline behavior. The remaining seven
files communicated the policy.

Keep the existing functions. Extract metadata classification if a future
change must duplicate it across callers or cannot be tested independently
of transport. Keep eligibility judgments in the [review process](../reviews/README.md).
Reconsider language or tooling changes at the [six-month review](../ROADMAP.md#review-cadence)
if repeated defects or measured support costs justify a trial.
