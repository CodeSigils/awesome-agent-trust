# How curated lists handle review and automation

29 December 2026 · [Engineering baseline](2026-12-29-maintenance-architecture-and-sustainability.md) · [Local governance review](2026-12-29-governance-and-maintainer-review.md)

**Keep scoped PR validation, scheduled full scans and manual checks of the licensing
terms for the listed feature.** Selfhosted shows how one license
record can support multiple entries. The strongest local reason to revisit
our process is that one account merged every PR in the window. A faster scanner
cannot cover a maintainer absence.

## Workload across 19 peers

We chose established lists, security and agent directories, and projects with
structured catalogs or substantial tooling. Copilot is a collection of reusable
artifacts and Selfhosted is the source repository behind the published list.
These two illustrate different architectures. This purposive sample cannot
establish an industry norm. The final row is our comparator.

The window runs from November 30 through the December 29 observation
between 15:08 and 15:17 UTC. Opened and merged count separate events, so the two columns cannot
be divided to estimate acceptance. Queue includes older open PRs and drafts.
Bot counts PRs opened by Dependabot. Top is the most frequent merging account's
share of sampled merges. It says nothing about who reviewed the changes.

| Snapshot | KiB | Rows | Opened | Authors | Merged | Queue | Bot | Top |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Awesome](https://github.com/sindresorhus/awesome/tree/bc98e517ddca672f55f9857d714fc3ea3c3540b2) | 1566 | 676 | 0 | 0 | 0 | 86 | 0 | — |
| [Selfhosted data](https://github.com/awesome-selfhosted/awesome-selfhosted-data/tree/5478e13312773502ab63c391b344d27edab045b4) | 90961 | 1366 YAML | 111 | 76+ | 37 | 181 | 0 | 21/37 |
| [Awesome Go](https://github.com/avelino/awesome-go/tree/9cd6b056356545d118f4188dd9779a87399e25a6) | 15858 | 3258 | 116 | 68+ | 89 | 94 | 2 | 69/89 |
| [Awesome Python](https://github.com/vinta/awesome-python/tree/bbd014559ad1aad2199b1aa6a942abc366174e9d) | 7891 | 601 | 50 | 36 | 18 | 12 | 0 | 12/18 |
| [Awesome Security](https://github.com/sbilly/awesome-security/tree/51b613c02b8801d23c0d2b8d9dc7b40d15c1b16e) | 781 | 312 | 102 | 95+ | 0 | 485 | 0 | — |
| [A2A Agents](https://github.com/isekOS/awesome-a2a-agents/tree/2651bc92a674fd7376e424a30366891ec63efde9) | 47 | 323 | 8 | 8 | 0 | 21 | 0 | — |
| [AI Agent Protocols](https://github.com/LineageLabs/awesome-ai-agent-protocols/tree/53ab77a1b9a727c2f92119f491fc771a5dce5733) | 22 | 34 | 2 | 2 | 0 | 6 | 0 | — |
| [AI Agents Security](https://github.com/ProjectRecon/awesome-ai-agents-security/tree/f0252697b78f768233ef01a1f5f58ccd117223d1) | 33 | 25 | 59 | 56 | 0 | 200 | 0 | — |
| [Machine Economy](https://github.com/azeth-protocol/awesome-machine-economy/tree/5305027089b4c2c2c141e79a41cbdb357ba75763) | 25 | 95 | 3 | 3 | 0 | 3 | 0 | — |
| [E2B agents](https://github.com/e2b-dev/awesome-ai-agents/tree/9b6849024f885cc1fc4efbf6033ff19f512c386a) | 117808 | 215 headings | 428 | 99+ | 1 | 1587 | 0 | 1/1 |
| [MCP Servers](https://github.com/punkpeye/awesome-mcp-servers/tree/27d0c81b97dd7de56024be6db7a698ba8188715a) | 681786 | 2899 | 4214 | 93+ | 20 | 9321 | 0 | 20/20 |
| [Sysadmin](https://github.com/awesome-foss/awesome-sysadmin/tree/1a703d922ff536cee32b1e0e39ca9eef1daf21d6) | 1387 | 317 | 1 | 1 | 0 | 0 | 0 | — |
| [Secret Knowledge](https://github.com/trimstray/the-book-of-secret-knowledge/tree/7d37069a361d3fd9f214480755f7969744e866fa) | 1748 | 913 | 10 | 7 | 0 | 190 | 0 | — |
| [Awesome Rust](https://github.com/rust-unofficial/awesome-rust/tree/91c5a0f2b5fc25f616e1304d5daaa54d36af27b9) | 10315 | 2165 | 217 | 90+ | 181 | 7 | 0 | 99/99 |
| [Awesome Copilot](https://github.com/github/awesome-copilot/tree/ea868734db309b254d2aad21a2e6bc04b71f2304) | 150028 | 487 skills | 357 | 72+ | 225 | 40 | 4 | 99/99 |
| [Awesome Claude Code](https://github.com/hesreallyhim/awesome-claude-code/tree/77a901336512b099a2998ddc2a5f25df2fb01966) | 37525 | 240 | 10 | 1 | 10 | 0 | 0 | 10/10 |
| [AWS security tools](https://github.com/toniblyx/my-arsenal-of-aws-security-tools/tree/8a0d26757ddbdfbfaf8cdb171347fb5fade9dfdb) | 401 | 206 | 8 | 8 | 0 | 23 | 0 | — |
| [Awesome Bash](https://github.com/awesome-lists/awesome-bash/tree/8006230b3082b416f34495e957d86fee1a5c3654) | 94 | 106 | 3 | 3 | 0 | 9 | 0 | — |
| [Claude Code Skills](https://github.com/VoltAgent/claude-code-skills/tree/0a51e4a4160c27ff40a5d9c499de9d421cfe01f9) | 2317 | 1466 | 370 | 90+ | 147 | 85 | 0 | 100/100 |
| [Agent Trust](https://github.com/CodeSigils/awesome-agent-trust/tree/9d9b4b0ccb919736f918ba567990ea469cdb20b1) | 978 | 147 | 55 | 7 | 51 | 5 | 2 | 51/51 |

- KiB is GitHub's repository disk usage, including history. Rows approximate
  catalog scale. Count one line per leading linked bullet or first linked table
  cell, including bold links and the HTML links in Secret Knowledge. This misses
  nonstandard entries and includes some navigation and resource links.
  For E2B count linked second-level headings, for Selfhosted count YAML files
  under `software/`, and for Copilot count `skills/*/SKILL.md` only. These
  are different units. Our 147 rows comprise 143 repositories and four
  external entries in the [reconciliation](../reviews/README.md#2026-12-29-reconciliation).
- Authors are distinct visible PR logins including bots among the latest 100
  submissions in the window. A plus marks a lower bound. Top uses the last
  100 merged PRs by update time filtered by merge date. Use the displayed
  denominator for large repositories. Automated mergers, account identities
  and overlapping roles complicate comparisons.
- With 20 merges against 4,214 incoming PRs, MCP Servers illustrates how
  inexpensive automated checks can coexist with a large queue. The counts
  establish neither the reason for the queue nor how long individual reviews take.

## Automation visible from GitHub

| Actions history | Primary language | YAML workflows | Protected | Named checks | CodeQL runs | Sample PR workflows (seconds) |
| --- | --- | ---: | --- | ---: | ---: | --- |
| [Awesome](https://github.com/sindresorhus/awesome/actions) | — | 1 | No | — | 0/30 | [13](https://github.com/sindresorhus/awesome/actions/runs/47655561960), [14](https://github.com/sindresorhus/awesome/actions/runs/46639783409), [12](https://github.com/sindresorhus/awesome/actions/runs/46636264087) |
| [Selfhosted data](https://github.com/awesome-selfhosted/awesome-selfhosted-data/actions) | Makefile | 5 | Yes | — | 0/30 | [31](https://github.com/awesome-selfhosted/awesome-selfhosted-data/actions/runs/52498216813), [35](https://github.com/awesome-selfhosted/awesome-selfhosted-data/actions/runs/52320117026), [39](https://github.com/awesome-selfhosted/awesome-selfhosted-data/actions/runs/52319809013) |
| [Awesome Go](https://github.com/avelino/awesome-go/actions) | Go | 7 | Yes | — | 0/30 | [85](https://github.com/avelino/awesome-go/actions/runs/52528863343), [143](https://github.com/avelino/awesome-go/actions/runs/52528863238), [39](https://github.com/avelino/awesome-go/actions/runs/52505730920) |
| [Awesome Python](https://github.com/vinta/awesome-python/actions) | Python | 2 | Yes | — | 7/30 | [35](https://github.com/vinta/awesome-python/actions/runs/52433870589), [37](https://github.com/vinta/awesome-python/actions/runs/52368969498), [49](https://github.com/vinta/awesome-python/actions/runs/52307509002) |
| [Awesome Security](https://github.com/sbilly/awesome-security/actions) | — | 0 | No | — | 0/6 | — |
| [A2A Agents](https://github.com/isekOS/awesome-a2a-agents/actions) | — | 0 | No | — | — | — |
| [AI Agent Protocols](https://github.com/LineageLabs/awesome-ai-agent-protocols/actions) | — | 0 | No | — | — | — |
| [AI Agents Security](https://github.com/ProjectRecon/awesome-ai-agents-security/actions) | — | 0 | No | — | — | — |
| [Machine Economy](https://github.com/azeth-protocol/awesome-machine-economy/actions) | — | 0 | No | — | — | — |
| [E2B agents](https://github.com/e2b-dev/awesome-ai-agents/actions) | — | 0 | No | — | 0/9 | — |
| [MCP Servers](https://github.com/punkpeye/awesome-mcp-servers/actions) | — | 1 | No | — | 0/30 | [7](https://github.com/punkpeye/awesome-mcp-servers/actions/runs/52546949321), [8](https://github.com/punkpeye/awesome-mcp-servers/actions/runs/52546289267), [10](https://github.com/punkpeye/awesome-mcp-servers/actions/runs/52545700748) |
| [Sysadmin](https://github.com/awesome-foss/awesome-sysadmin/actions) | — | 0 | No | — | — | — |
| [Secret Knowledge](https://github.com/trimstray/the-book-of-secret-knowledge/actions) | — | 0 | Yes | — | — | — |
| [Awesome Rust](https://github.com/rust-unofficial/awesome-rust/actions) | Rust | 4 | Yes | 4 | 0/30 | [22](https://github.com/rust-unofficial/awesome-rust/actions/runs/52545299584), [22](https://github.com/rust-unofficial/awesome-rust/actions/runs/52545299326), [7](https://github.com/rust-unofficial/awesome-rust/actions/runs/52545299313) |
| [Awesome Copilot](https://github.com/github/awesome-copilot/actions) | JavaScript | 56 | Yes | — | 0/30 | [11](https://github.com/github/awesome-copilot/actions/runs/52543978883), [22](https://github.com/github/awesome-copilot/actions/runs/52543978768), [29](https://github.com/github/awesome-copilot/actions/runs/52543978687) |
| [Awesome Claude Code](https://github.com/hesreallyhim/awesome-claude-code/actions) | Python | 5 | Yes | — | 0/30 | — |
| [AWS security tools](https://github.com/toniblyx/my-arsenal-of-aws-security-tools/actions) | Shell | 0 | No | — | — | — |
| [Awesome Bash](https://github.com/awesome-lists/awesome-bash/actions) | Shell | 0 | No | — | 0/2 | [11](https://github.com/awesome-lists/awesome-bash/actions/runs/45779720903) |
| [Claude Code Skills](https://github.com/VoltAgent/claude-code-skills/actions) | — | 0 | No | — | 0/17 | — |
| [Agent Trust](https://github.com/CodeSigils/awesome-agent-trust/actions) | Python | 2 | Yes | 3 | 15/30 | [17](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52547296554), [14](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52547009509), [14](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52546720655) |

Primary language is GitHub's classification. YAML counts include generated
workflows. Protected and named checks come from the default branch response.
A dash means no visible names or no relevant sample. Rulesets, private controls
and external services can affect a merge. Rust exposed build, Markdown,
editorconfig and table-of-contents checks. For our three checks see the
[verified settings](../MAINTENANCE.md#verify-repository-settingspy).

Each linked duration covers the earliest start to latest completion of successful
jobs in one successful PR or PR-target workflow. Take the first three such runs
from the latest 30 runs, where available. Several workflows can belong to one
PR, including comment jobs. These are examples of work performed, not a measure
of total PR delay. CodeQL counts workflow paths containing `codeql` in the same
sample, including dynamic setup. A zero cannot rule out other scanning.

## Related Awesome Lists

The [README group](../../README.md#related-awesome-lists) supplies four
domain peers. AI Agents Security was already in the original 16. Adding
the other three gives 19 distinct peers. These four are particularly useful
for editorial comparisons. Their repositories contained no workflow files,
their public Actions histories returned no runs and GitHub reported no
protected default branches. They offer little evidence about CodeQL speed.

| Contributor guidance | What we can use |
| --- | --- |
| [A2A Agents](https://github.com/isekOS/awesome-a2a-agents/blob/2651bc92a674fd7376e424a30366891ec63efde9/CONTRIBUTING.md) | Ask for a destination, function and category. Grouping by framework alone does not demonstrate protocol support. |
| [AI Agent Protocols](https://github.com/LineageLabs/awesome-ai-agent-protocols/blob/53ab77a1b9a727c2f92119f491fc771a5dce5733/CONTRIBUTING.md) | Accept a specification or implementation as evidence appropriate to the claim. Its six-month activity rule would exclude some standards we evaluate individually. |
| [AI Agents Security](https://github.com/ProjectRecon/awesome-ai-agents-security/blob/f0252697b78f768233ef01a1f5f58ccd117223d1/CONTRIBUTING.md) | Check prior entries and maintenance evidence. Its allowance for some proprietary tools differs from our software eligibility rule. |
| [Machine Economy](https://github.com/azeth-protocol/awesome-machine-economy/blob/5305027089b4c2c2c141e79a41cbdb357ba75763/CONTRIBUTING.md) | Favor short factual descriptions and distinguish working releases from undocumented projects. A free tier alone cannot establish open-source eligibility here. |

Together these lists received 72 PRs and merged zero during the observed
window. AI Agents Security accounted for 59 of the 72. This is a snapshot
of submissions and merges, with no evidence about private review activity
or the causes of the queues. Keep the current activity advisory. Ask
submitters for component-specific evidence, preserve a clear correction
route and keep automation decisions grounded in peers with comparable CI.

## What to borrow

| Practice | Evidence | Application here |
| --- | --- | --- |
| Limit PR work | [Awesome's script](https://github.com/sindresorhus/awesome/blob/bc98e517ddca672f55f9857d714fc3ea3c3540b2/.github/workflows/repo_linter.sh) finds a submitted list and runs awesome-lint against it. [Awesome Go](https://github.com/avelino/awesome-go/blob/9cd6b056356545d118f4188dd9779a87399e25a6/.github/workflows/pr-quality-check.yaml) distinguishes package additions from other changes. | Keep validation scoped to changed GitHub entries while preserving list-wide ordering and configuration checks. |
| Separate slow maintenance | Selfhosted [lints and exports on PRs](https://github.com/awesome-selfhosted/awesome-selfhosted-data/blob/5478e13312773502ab63c391b344d27edab045b4/.github/workflows/pull-request.yml) and checks [dead links](https://github.com/awesome-selfhosted/awesome-selfhosted-data/blob/5478e13312773502ab63c391b344d27edab045b4/.github/workflows/check-dead-links.yml) and [maintenance](https://github.com/awesome-selfhosted/awesome-selfhosted-data/blob/5478e13312773502ab63c391b344d27edab045b4/.github/workflows/check-unmaintained-projects.yml) daily. | Keep the weekly full scan. Increase frequency only if a documented miss justifies it. |
| Use structured records selectively | Selfhosted combines [individual records](https://github.com/awesome-selfhosted/awesome-selfhosted-data/tree/5478e13312773502ab63c391b344d27edab045b4/software) with a [license dictionary](https://github.com/awesome-selfhosted/awesome-selfhosted-data/blob/5478e13312773502ab63c391b344d27edab045b4/licenses.yml). | Keep Markdown as the editing surface. Reconsider a generator if repeated conflicting representations or a second published format create measurable editing errors. |
| Make removal criteria explicit | [Rust](https://github.com/rust-unofficial/awesome-rust/blob/91c5a0f2b5fc25f616e1304d5daaa54d36af27b9/CONTRIBUTING.md) focuses on broken or deprecated entries. [Selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted-data/blob/5478e13312773502ab63c391b344d27edab045b4/CONTRIBUTING.md) considers activity and community support. [Python](https://github.com/vinta/awesome-python/blob/bbd014559ad1aad2199b1aa6a942abc366174e9d/CONTRIBUTING.md) describes discretion over its selection limits. | Preserve the distinction between an inactivity signal and loss of eligibility. Link the evidence, criterion, opportunity to respond and outcome for disputed changes. |

## What licensing checks establish

[Awesome Go](https://github.com/avelino/awesome-go/blob/9cd6b056356545d118f4188dd9779a87399e25a6/CONTRIBUTING.md) includes GitHub recognition of
an open-source license in its automated quality checks. [Awesome Bash](https://github.com/awesome-lists/awesome-bash/blob/8006230b3082b416f34495e957d86fee1a5c3654/contributing.md)
requires a free and open-source license. [Awesome Claude Code](https://github.com/hesreallyhim/awesome-claude-code/blob/77a901336512b099a2998ddc2a5f25df2fb01966/CONTRIBUTING.md)
uses bot discovery and allows some closed projects. [AI Agents Security](https://github.com/ProjectRecon/awesome-ai-agents-security/blob/f0252697b78f768233ef01a1f5f58ccd117223d1/CONTRIBUTING.md)
allows some proprietary tools too. Their admission goals differ.

Selfhosted is the closest precedent for recording license identifiers with
references to terms. In the sampled contributor guides I found no equivalent
that explicitly combines all three of our practices.

1. Check the exact revision and component even when GitHub recognizes a license.
2. Distinguish the client's grant and implemented behavior from a remote service.
3. Keep a dated, public history of contested findings and subsequent corrections.

This comparison covers published instructions only. Other maintainers may
perform equivalent checks privately. [GitHub describes its license matching](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).
Our [15-case review](../reviews/2026-12-29-license-review.md) and
[ops0 correction](https://github.com/CodeSigils/awesome-agent-trust/pull/126)
justify retaining human review. For a repeat finding, start with the prior
revision, affected path, terms and open question. Revisit changed evidence
before asking upstream to repeat an answer.

## Dependency footprint

| Example | Evidence in the snapshot |
| --- | --- |
| Go | [go.mod](https://github.com/avelino/awesome-go/blob/9cd6b056356545d118f4188dd9779a87399e25a6/go.mod) lists six direct and eight indirect modules. |
| Python | [uv.lock](https://github.com/vinta/awesome-python/blob/bbd014559ad1aad2199b1aa6a942abc366174e9d/uv.lock) has 27 package records. [CI](https://github.com/vinta/awesome-python/blob/bbd014559ad1aad2199b1aa6a942abc366174e9d/.github/workflows/ci.yml) also installs Chromium. |
| Rust | [Cargo.lock](https://github.com/rust-unofficial/awesome-rust/blob/91c5a0f2b5fc25f616e1304d5daaa54d36af27b9/Cargo.lock) contains 258 package records. |
| Copilot | The [root npm lock](https://github.com/github/awesome-copilot/blob/ea868734db309b254d2aad21a2e6bc04b71f2304/package-lock.json) records 235 installed paths. Subprojects have additional manifests. |
| Agent Trust | [One npm development dependency](https://github.com/CodeSigils/awesome-agent-trust/blob/9d9b4b0ccb919736f918ba567990ea469cdb20b1/package.json) accounts for [327 installed paths](2026-12-29-maintenance-architecture-and-sustainability.md#runtime-and-dependency-sustainability). Python uses the standard library. |

Package records, modules and paths measure different things. No lockfile count
predicts update frequency. The two Dependabot PRs opened here in this window
and the longer [update history](2026-12-29-ci-and-maintenance-costs.md#dependency-review)
give little reason to change grouping. Zero Dependabot PRs can reflect another
tool, for example [Renovate on MCP Servers](https://github.com/punkpeye/awesome-mcp-servers/blob/27d0c81b97dd7de56024be6db7a698ba8188715a/renovate.json).
A Go rewrite would still leave npm linting in place.

## Does CodeQL take unusually long here?

Only Awesome Python exposed dynamic CodeQL in the peer run sample. For
each project match the ten latest successful CodeQL runs with a successful
push to the same SHA in the latest 100 runs. Use `ci.yml` for Python and
`validate.yml` here. Exclude website deployment. Report medians in seconds.

| Project | Python job | Actions job | Last analysis minus last validation |
| --- | ---: | ---: | ---: |
| Agent Trust | 51 | 36 | 41 |
| Awesome Python | 53.5 | 38.5 | 27.5 |

The individual jobs took similar times. Awesome Python also analyzed
JavaScript/TypeScript and its CI included a browser and site build. The
gap measures when concurrent work finished. A negative value means CI
finished later. The pushes have already landed, so these numbers measure
feedback time. The [PR study](2026-12-29-ci-and-maintenance-costs.md)
measures a different population and found a 32-second median gap.

On [our latest Python job](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52547497723/job/162580913598)
11 seconds went to initialization and 33 to analysis. With ten successful
pairs each, differing runner queues and no controlled experiment, we cannot
predict the result of a language migration. Keep [default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configure-code-scanning).
Revisit if reviewers repeatedly document otherwise-ready changes waiting
on analysis, or if costs increase materially on comparable changes.

<details>
<summary>Paired push evidence in seconds</summary>

| Repository | Head | CodeQL run | CI run | Python | Actions | Gap |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| awesome-agent-trust | `9d9b4b0` | [52547497723](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52547497723) | [52547498475](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52547498475) | 51 | 33 | 39 |
| awesome-agent-trust | `36809ac` | [52547159064](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52547159064) | [52547158757](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52547158757) | 49 | 35 | 38 |
| awesome-agent-trust | `bcb32ef` | [52546875681](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52546875681) | [52546874898](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52546874898) | 53 | 35 | 43 |
| awesome-agent-trust | `3fe714a` | [52543673668](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52543673668) | [52543675035](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52543675035) | 51 | 41 | 51 |
| awesome-agent-trust | `11beb3f` | [52543022142](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52543022142) | [52543023126](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52543023126) | 60 | 36 | 50 |
| awesome-agent-trust | `fbd31ad` | [52541872739](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52541872739) | [52541873751](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52541873751) | 53 | 36 | 47 |
| awesome-agent-trust | `5067779` | [52540984667](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52540984667) | [52540985124](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52540985124) | 49 | 42 | 16 |
| awesome-agent-trust | `6a4f1df` | [52540724664](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52540724664) | [52540726539](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52540726539) | 46 | 36 | 35 |
| awesome-agent-trust | `e00370d` | [52539234003](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52539234003) | [52539235020](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52539235020) | 57 | 37 | 43 |
| awesome-agent-trust | `2e8f0a6` | [52538933880](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52538933880) | [52538934671](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52538934671) | 51 | 33 | 14 |
| awesome-python | `bbd0145` | [52474861827](https://github.com/vinta/awesome-python/actions/runs/52474861827) | [52474863614](https://github.com/vinta/awesome-python/actions/runs/52474863614) | 50 | 38 | 22 |
| awesome-python | `a569187` | [52471545303](https://github.com/vinta/awesome-python/actions/runs/52471545303) | [52471547006](https://github.com/vinta/awesome-python/actions/runs/52471547006) | 63 | 42 | 28 |
| awesome-python | `cd56b3a` | [52466571689](https://github.com/vinta/awesome-python/actions/runs/52466571689) | [52466572675](https://github.com/vinta/awesome-python/actions/runs/52466572675) | 48 | 42 | 31 |
| awesome-python | `6c45898` | [52464642056](https://github.com/vinta/awesome-python/actions/runs/52464642056) | [52464643499](https://github.com/vinta/awesome-python/actions/runs/52464643499) | 59 | 35 | 26 |
| awesome-python | `e222ecc` | [52292654028](https://github.com/vinta/awesome-python/actions/runs/52292654028) | [52292655653](https://github.com/vinta/awesome-python/actions/runs/52292655653) | 62 | 43 | 27 |
| awesome-python | `0a01f0d` | [52291676867](https://github.com/vinta/awesome-python/actions/runs/52291676867) | [52291679073](https://github.com/vinta/awesome-python/actions/runs/52291679073) | 44 | 36 | 28 |
| awesome-python | `1446d7a` | [52287717138](https://github.com/vinta/awesome-python/actions/runs/52287717138) | [52287718001](https://github.com/vinta/awesome-python/actions/runs/52287718001) | 45 | 38 | -17 |
| awesome-python | `569b895` | [52091883644](https://github.com/vinta/awesome-python/actions/runs/52091883644) | [52091883887](https://github.com/vinta/awesome-python/actions/runs/52091883887) | 52 | 43 | 40 |
| awesome-python | `f85165a` | [51996664439](https://github.com/vinta/awesome-python/actions/runs/51996664439) | [51996667678](https://github.com/vinta/awesome-python/actions/runs/51996667678) | 55 | 37 | 22 |
| awesome-python | `2ee0457` | [51905794722](https://github.com/vinta/awesome-python/actions/runs/51905794722) | [51905795398](https://github.com/vinta/awesome-python/actions/runs/51905795398) | 55 | 39 | 34 |

</details>

## Reproduction and limits

1. Follow the pinned repository links above. Inspect the root README,
   any root contributor guide, dependency manifests and `.github/workflows`
   tree at that revision. Count package records using the units specified
   above. Read metadata from GitHub GraphQL `diskUsage`, `primaryLanguage`
   and `defaultBranchRef`. File snapshots are stable. Search and settings
   results can change after the observation.
2. Run the searches below per repository. Use GraphQL `pullRequests`
   with `last: 100`, ascending `CREATED_AT` for author counts and
   ascending `UPDATED_AT` with `states: MERGED` for merge concentration.
   Filter by `createdAt` or `mergedAt` in UTC. Count distinct author logins
   and group by `mergedBy.login`. Retain missing identities in the merge
   denominator. Count all open PRs at observation, regardless of creation.
3. Inspect the default branch and runs. Match the job timestamps from
   `actions/runs/RUN_ID/jobs` using [the original measurement method](2026-12-29-maintenance-architecture-and-sustainability.md#pull-request-timing-data).
   The run tables preserve the observations if logs expire. We did not
   execute peer code, inspect private settings or infer labor hours.

```bash
repo=CodeSigils/awesome-agent-trust
range=2026-11-30..2026-12-29
for filter in "created:$range" "merged:$range" "is:open" "created:$range author:app/dependabot"
do
  gh api -X GET search/issues -f q="repo:$repo is:pr $filter" --jq .total_count
done
branch=$(gh api "repos/$repo" --jq .default_branch)
gh api "repos/$repo/branches/$branch" --jq '[.protected,.protection.required_status_checks.contexts]'
gh api "repos/$repo/actions/runs?per_page=30" --jq '.workflow_runs[] | [.id,.path,.event,.head_sha,.conclusion]'
```

At the [six-month review](../ROADMAP.md#review-cadence), repeat the
comparison for Selfhosted, Go, Python and a security list first. Expand
only if a proposed change needs more evidence. Track human review time
and exceptional cases separately from bot volume.
