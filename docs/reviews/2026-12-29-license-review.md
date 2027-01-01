# License review of 15 unidentified GitHub results

On 2026-12-29 we assessed every `UNKNOWN_LICENSE` result on
[list revision 92328e3](https://github.com/CodeSigils/awesome-agent-trust/tree/92328e39c9367d99542617827be2b7e59e54d6ba).
Nine projects were outside the [earlier review](2026-12-29-advisory-review.md).
Six were rechecked at the same revisions. We also revisited the separate
[skills tracker question](2026-12-29-editorial-reassessment.md#awesome-agent-skills).

**Decision.** Open five new eligibility questions. Keep four existing
requests pending. Retain five entries within the scope below and narrow
the ops0 wording in a separate listing PR. No removal follows from a flag.

## Method

Ran `python3 .github/scripts/validate-repos.py` and matched all 15 results
to GitHub repository metadata and default-branch commits. Inspected public
trees, license files and selected package declarations and implementation
paths. We did not run upstream code or exhaustively inspect older releases.
Findings concern [list eligibility](../../CRITERIA.md#software-licensing)
for the described feature. A different version or grant can change them.

We compared relevant terms with the [OSI definition](https://opensource.org/osd),
[Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0),
[MPL 2.0](https://opensource.org/license/MPL-2.0) and
[Elastic License 2.0](https://www.elastic.co/licensing/elastic-license).
For Apache comparisons, collapse whitespace and compare the numbered
terms through section 9 separately from notices and examples. Check
differences in context before drawing a conclusion.

## Five new high-priority findings

The [December 30 follow-up](2026-12-30-license-follow-up.md) records new evidence
for Cordum, Grantex and SkillFortify. The [January 1 follow-up](2027-01-01-dos-kernel-release.md)
checks the dos-kernel release separately from its default branch.
The [January 1 eligibility review](2027-01-01-eligibility-review.md) checks
AgentSeal, Swarm Hedera, PermitRail, Veldt KYA and the skills tracker.
The findings below describe December 29.

| Project | Evidence | What would resolve it |
| --- | --- | --- |
| anthony-chaudhary/dos-kernel | [Section 2](https://github.com/anthony-chaudhary/dos-kernel/blob/c50a0a4b6ed11889666ffc297c40921ff657c9a6/LICENSE#L23-L46) excludes named parties and uses. The [package](https://github.com/anthony-chaudhary/dos-kernel/blob/c50a0a4b6ed11889666ffc297c40921ff657c9a6/pyproject.toml#L21-L22) identifies MITNC-1.0, a custom license. | Seek an alternative grant for the [commit checker](https://github.com/anthony-chaudhary/dos-kernel/blob/c50a0a4b6ed11889666ffc297c40921ff657c9a6/src/dos/commit_audit.py). The name alone cannot establish MIT eligibility. |
| cordum-io/cordum | The [control plane](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/LICENSE#L5-L29) prohibits a competitive offering under BUSL-1.1. The [Python](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/sdk/python/LICENSE) and [TypeScript](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/sdk/typescript/LICENSE) SDKs carry the same restriction. | Identify a qualifying release. Check the earlier of 2029-01-01 or four years from the specific version’s first public distribution under these terms before relying on conversion. |
| getagentseal/agentseal | The [scanner](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/python/agentseal/skill_scanner.py) uses [FSL-1.1](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/LICENSE#L30-L44). Both [Python](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/python/pyproject.toml#L11) and [JavaScript](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/js/package.json#L53) identify it. | Verify any earlier qualifying version. The [change provision](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/LICENSE#L87-L119) cites the earlier of two years from publication and 2028-02-26. Competing use is restricted today. |
| mishrasanjeev/grantex | The [scope table](https://github.com/mishrasanjeev/grantex/blob/4573afc0ae5f0d9ba0c56f5586a967e01bc61c0d/LICENSING.md#L3-L11) separates personal-use applications from client packages. The [Go](https://github.com/mishrasanjeev/grantex/blob/4573afc0ae5f0d9ba0c56f5586a967e01bc61c0d/packages/go-sdk/LICENSE#L117-L126), [Python](https://github.com/mishrasanjeev/grantex/blob/4573afc0ae5f0d9ba0c56f5586a967e01bc61c0d/packages/sdk-py/LICENSE#L117-L126) and [TypeScript](https://github.com/mishrasanjeev/grantex/blob/4573afc0ae5f0d9ba0c56f5586a967e01bc61c0d/packages/sdk-ts/LICENSE#L117-L126) copies match each other but replace the closing condition of Apache section 4 with language about inclusive or exclusive rights. | Confirm the standard grant and reconcile package copies before proposing a narrower [grants](https://github.com/mishrasanjeev/grantex/blob/4573afc0ae5f0d9ba0c56f5586a967e01bc61c0d/packages/go-sdk/grants.go) and [audit](https://github.com/mishrasanjeev/grantex/blob/4573afc0ae5f0d9ba0c56f5586a967e01bc61c0d/packages/go-sdk/audit.go) client entry. No evidence that this covers the hosted service. |
| qualixar/skillfortify | The [scanner](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/src/skillfortify/discovery/system_scanner.py) package [declares Elastic-2.0](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/pyproject.toml#L11). Its [terms](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/LICENSE#L16-L28) restrict hosted or managed offerings. | Request a qualifying scanner grant. The [MIT benchmarks](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/benchmarks/LICENSE) cover a separate component. |

See the [eligibility register](README.md#new-license-questions) for status.
These are open findings. No requests were sent as part of this review.

## Other newly assessed projects

| Project | Evidence and decision |
| --- | --- |
| AgentSecOps/SecOpsAgentKit | Retain. The [license choices](https://github.com/AgentSecOps/SecOpsAgentKit/blob/49182029a702a4a4d0f82e3f7f9df58acdff9159/LICENSE.md#L5-L25) allow MPL 2.0 for code such as the [results parser](https://github.com/AgentSecOps/SecOpsAgentKit/blob/49182029a702a4a4d0f82e3f7f9df58acdff9159/skills/appsec/api-spectral/scripts/parse_spectral_results.py). The documentation has separate CC BY-SA terms. |
| ProjectRecon/awesome-ai-agents-security | Retain as a [resource directory](https://github.com/ProjectRecon/awesome-ai-agents-security/blob/f0252697b78f768233ef01a1f5f58ccd117223d1/README.md#L23-L77) with a [CC0 dedication](https://github.com/ProjectRecon/awesome-ai-agents-security/blob/f0252697b78f768233ef01a1f5f58ccd117223d1/LICENSE). Each linked tool has its own terms. This decision covers the directory only. |
| identities-ai/ratify-protocol | Retain. The [asset breakdown](https://github.com/identities-ai/ratify-protocol/blob/094a3fb73b1eb0e63327c008fb650d5717011b26/docs/LICENSES.md) separates CC BY 4.0 specification text from [source code](https://github.com/identities-ai/ratify-protocol/blob/094a3fb73b1eb0e63327c008fb650d5717011b26/verify.go). The [code license](https://github.com/identities-ai/ratify-protocol/blob/094a3fb73b1eb0e63327c008fb650d5717011b26/LICENSE) matches the numbered Apache terms after whitespace normalization. Trademark language sits outside those terms. |
| ops0-ai/ops0-cli | Medium priority. The [Apache notice](https://github.com/ops0-ai/ops0-cli/blob/f2b8c9eb0a7a7c9d8391fc0ec9a8fecbc361fba8/LICENSE) covers the CLI. Its [client](https://github.com/ops0-ai/ops0-cli/blob/f2b8c9eb0a7a7c9d8391fc0ec9a8fecbc361fba8/internal/api/validate.go#L150-L161) submits plans to a [remote validation service](https://github.com/ops0-ai/ops0-cli/blob/f2b8c9eb0a7a7c9d8391fc0ec9a8fecbc361fba8/README.md#L143-L154). Describe a client that submits plans and reports results. Verify server terms separately before crediting the CLI with local scanning. |

## Six previously reviewed projects

The [December register](README.md#december-2026-findings) contains the original
evidence and correspondence. The four linked requests below had no replies
when checked. Keep each at **Awaiting response**.

| Project | Decision at the reviewed revision |
| --- | --- |
| smouj/agentdnai | [Root restrictions](https://github.com/smouj/agentdnai/blob/1056acdd1e58d8fb5d2bb5a3fd115a52a9e0f893/LICENSE) and [package declaration](https://github.com/smouj/agentdnai/blob/1056acdd1e58d8fb5d2bb5a3fd115a52a9e0f893/package.json#L7) remain unresolved in [issue #48](https://github.com/smouj/agentdnai/issues/48). |
| SwarmProtocol-fun/swarm-hedera | [Custom transfer terms](https://github.com/SwarmProtocol-fun/swarm-hedera/blob/fca8c2a66571b64f129272aa392b4e546d91843c/LICENSE#L26-L70) do not establish an OSI grant. [Issue #1](https://github.com/SwarmProtocol-fun/swarm-hedera/issues/1) seeks the applicable terms. The text permits non-exclusive commercial licensing. |
| chokonaira/permitrail | [Root](https://github.com/chokonaira/permitrail/blob/b35d2c238bd7370c064330bfa1e7a3bc0dc332a0/LICENSE#L68-L78) and [core](https://github.com/chokonaira/permitrail/blob/b35d2c238bd7370c064330bfa1e7a3bc0dc332a0/packages/core/LICENSE#L68-L78) copies match each other. The patent qualification in Apache section 3 remains missing. Follow [issue #20](https://github.com/chokonaira/permitrail/issues/20). |
| veldtlabs/veldt-kya | [Sections 6 and 9](https://github.com/veldtlabs/veldt-kya/blob/edafd9d1f2392e7a6c0ecf39a472f78b25ec4c64/LICENSE#L138-L173) still differ from the standard text. Follow [discussion #140](https://github.com/veldtlabs/veldt-kya/discussions/140). |
| cullis-security/cullis | Retain the Python SDK scope from [PR #111](https://github.com/CodeSigils/awesome-agent-trust/pull/111). The [SDK copy](https://github.com/cullis-security/cullis/blob/7adce695606f9309127c81337138fc20fe78b1af/cullis_sdk/LICENSE#L99-L112) uses “any” in place of “those” for irrelevant notices and omits an appendix pointer in the definition of Work. We found no additional restriction in those differences. The [component notice](https://github.com/cullis-security/cullis/blob/7adce695606f9309127c81337138fc20fe78b1af/NOTICE#L8-L13) and [packaging](https://github.com/cullis-security/cullis/blob/7adce695606f9309127c81337138fc20fe78b1af/packaging/pypi-sdk/pyproject.toml) agree on Apache-2.0 for the SDK. The gateway remains separate. |
| enchanter-ai/mimir | Retain. The [grant](https://github.com/enchanter-ai/mimir/blob/7d6d0383f1b8bb386b195309dd98bc88e7489a77/LICENSE) identifies Apache-2.0 for the [envelope builder](https://github.com/enchanter-ai/mimir/blob/7d6d0383f1b8bb386b195309dd98bc88e7489a77/issuer/envelope/builder.go) and CC0 as an additional option for the specification. [Scoring is informational](https://github.com/enchanter-ai/mimir/blob/7d6d0383f1b8bb386b195309dd98bc88e7489a77/README.md#L137-L139). It does not gate signing. |

## Skills tracker

The separate [draft #120](https://github.com/CodeSigils/awesome-agent-trust/pull/120)
remains open. A third party raised the vetting question in
[issue #11](https://github.com/linny006/awesome-agent-skills/issues/11).
It had no replies on 2026-12-29. The [scheduled job](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/.github/workflows/update.yml#L31-L35)
calls the [topic search](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/tracker.py#L49-L64). The
[renderer](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/tracker.py#L85-L95) displays activity without a
quality rating. We found no rubric in that path. The
[README](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/README.md#L191-L193) identifies MIT but the referenced
file is absent from both the [current tree](https://github.com/linny006/awesome-agent-skills/tree/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa)
and [v0.1.0](https://github.com/linny006/awesome-agent-skills/tree/755c86a82e1318183f8638c9945b1c634cae3f3a).
The release has no attached assets. These observations leave the scope of
the grant and the curation method uncertain. Reuse the existing issue for
any authorized follow-up. Seek both a selection example and the license text.

## Reconciliation and follow-up

With the 2026-10-17 baseline, the full scan reported 25 new and 63 known
flags, zero hard failures, no unavailable lookups and one unlisted Xucion
record. All 15 unidentified licenses were new signals. No baseline entry
was reported resolved. The two CapiscIO waivers remain due for review
by 2027-05-09. Handle Xucion separately and leave other signals visible.

Review replies when received, revisit the four existing threads on
2027-01-05 and 2027-01-12, and recheck other open items at monthly triage.
Record subsequent decisions in the [follow-up log](README.md#follow-up-log)
and the [eligibility register](README.md#eligibility-register).
