# Four license questions and the skills tracker

On 2027-01-01 we rechecked five listings on [main at d411057](https://github.com/CodeSigils/awesome-agent-trust/tree/d4110576908371acbb81467206cd9b7ddbe1c39b)
against the December 29 [license review](2026-12-29-license-review.md) and
[editorial assessment](2026-12-29-editorial-reassessment.md#awesome-agent-skills).
All five default branch tips were unchanged. The four license requests and
the third-party tracker question were open with no replies.

## Findings

We found no release that establishes [software eligibility](../../CRITERIA.md#software-licensing)
for any of the four listed implementations. All four high-priority questions
remain open in the [register](README.md#eligibility-register).

### AgentSeal

The [npm 0.1.0 package](https://registry.npmjs.org/agentseal/0.1.0)
includes an MIT license and declares MIT. It contains an earlier validator.
The [skill scanner](https://github.com/getagentseal/agentseal/commit/faef114cf2eb597b96a161859d948ec6e9089f4e)
and [MCP scan command](https://github.com/getagentseal/agentseal/commit/3f27ea9de9a9daf12cf63b027572ab4a0bf7025a)
arrived later. Pinning 0.1.0 would lose the listed functionality.

All four Git tags carry the same [competing-use restriction](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/LICENSE#L30-L44).
The [JavaScript](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/js/package.json#L53) and
[Python](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/python/pyproject.toml#L6-L11) packages declare FSL.
The [0.10.0 Python distributions](https://pypi.org/project/agentseal/0.10.0/#files)
contain both scanners. The [future grant](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/LICENSE#L87-L119)
refers to the second anniversary and gives February 26, 2028 as the latest
change date. The earliest PyPI release we found was in March 2026.
Upload dates alone cannot establish first distribution. Check
[issue #42](https://github.com/getagentseal/agentseal/issues/42) for a
currently qualifying grant covering both scanners.

### Swarm Hedera

The only revision contains [identity verification](https://github.com/SwarmProtocol-fun/swarm-hedera/blob/fca8c2a66571b64f129272aa392b4e546d91843c/src/lib/hedera-agent-identity-verification.ts#L1-L20)
and an [HCS client](https://github.com/SwarmProtocol-fun/swarm-hedera/blob/fca8c2a66571b64f129272aa392b4e546d91843c/src/lib/hedera-hcs-client.ts#L1-L20).
The [custom terms](https://github.com/SwarmProtocol-fun/swarm-hedera/blob/fca8c2a66571b64f129272aa392b4e546d91843c/LICENSE#L9-L69) address IP transfers
and explicitly allow non-exclusive commercial licensing and services.
The [contribution guide](https://github.com/SwarmProtocol-fun/swarm-hedera/blob/fca8c2a66571b64f129272aa392b4e546d91843c/CONTRIBUTING.md#L8-L21) references
the same license. There were no tags, releases or separate component grants.
[Issue #1](https://github.com/SwarmProtocol-fun/swarm-hedera/issues/1)
asks which OSI-approved license covers the implementation.

### PermitRail

The [core package](https://github.com/chokonaira/permitrail/blob/b35d2c238bd7370c064330bfa1e7a3bc0dc332a0/packages/core/package.json#L2-L6)
declares Apache-2.0 for code that includes [policy checks](https://github.com/chokonaira/permitrail/blob/b35d2c238bd7370c064330bfa1e7a3bc0dc332a0/packages/core/src/policy.ts#L18-L29)
and [proofs](https://github.com/chokonaira/permitrail/blob/b35d2c238bd7370c064330bfa1e7a3bc0dc332a0/packages/core/src/proofs.ts#L116).
All three tags share the current root license. Six nested copies and
the six published 0.1.0 packages, including [core](https://registry.npmjs.org/@permitrail/core/0.1.0),
match that text. [Section 3](https://github.com/chokonaira/permitrail/blob/b35d2c238bd7370c064330bfa1e7a3bc0dc332a0/packages/core/LICENSE#L68-L79)
omits “except as stated in this section” after “irrevocable” while retaining
the patent termination clause. Check [issue #20](https://github.com/chokonaira/permitrail/issues/20)
for clarification and compare any corrected source and package copies with
[Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0.txt).

### Veldt KYA

The [default branch](https://github.com/veldtlabs/veldt-kya/blob/edafd9d1f2392e7a6c0ecf39a472f78b25ec4c64/pyproject.toml#L7-L18) identifies 0.5.12.
The [v0.5.13 package](https://github.com/veldtlabs/veldt-kya/blob/53f0a392d1bc8ab18ce3d4f56935aff4fed17e3f/pyproject.toml#L7-L18) declares Apache-2.0
and includes the [policy evaluator interface](https://github.com/veldtlabs/veldt-kya/blob/53f0a392d1bc8ab18ce3d4f56935aff4fed17e3f/kya/policy_evaluator.py#L104)
and [evidence module](https://github.com/veldtlabs/veldt-kya/blob/53f0a392d1bc8ab18ce3d4f56935aff4fed17e3f/kya/evidence.py). All 68 tags share the
same license text. The wheels and source archives for [0.1.0](https://pypi.org/project/veldt-kya/0.1.0/#files)
and [0.5.13](https://pypi.org/project/veldt-kya/0.5.13/#files) match it.

[Section 6](https://github.com/veldtlabs/veldt-kya/blob/53f0a392d1bc8ab18ce3d4f56935aff4fed17e3f/LICENSE#L138-L141) omits “reasonable and customary use in”.
[Section 9](https://github.com/veldtlabs/veldt-kya/blob/53f0a392d1bc8ab18ce3d4f56935aff4fed17e3f/LICENSE#L165-L173) omits the standard option to offer
and charge a fee for support. This difference alone does not establish a
fee prohibition. Check [discussion #140](https://github.com/veldtlabs/veldt-kya/discussions/140)
for the applicable grant before relying on the package label.

### Skills tracker

The [scheduled workflow](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/.github/workflows/update.yml#L31-L51)
publishes the results of a [topic search sorted by update time](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/tracker.py#L34-L64).
Comparing repository IDs in the [previous data](https://github.com/linny006/awesome-agent-skills/blob/1481a2fd55e32cf06bbab3f46e9f4ff56b379dfd/data/items.json)
and the [November 2 update](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/data/items.json) showed that
94 of 100 entries changed. The [bot commit](https://github.com/linny006/awesome-agent-skills/commit/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa)
had no linked PR. The [table generator](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/tracker.py#L85-L95)
displays popularity and activity. We found no quality ratings or selection
step in that publication path.

[Issue #1](https://github.com/linny006/awesome-agent-skills/issues/1)
mentions ratings. The [proposed guide](https://github.com/linny006/awesome-agent-skills/pull/4)
remains unmerged. Neither demonstrates a review applied to the published
entries. The [MIT reference](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/README.md#L191-L193)
still points to a file absent from both the default branch and
[v0.1.0](https://github.com/linny006/awesome-agent-skills/tree/755c86a82e1318183f8638c9945b1c634cae3f3a).

[Draft #120](https://github.com/CodeSigils/awesome-agent-trust/pull/120)
corrects the description but leaves [category fit](../../CRITERIA.md#relevance)
unresolved. [Draft #148](https://github.com/CodeSigils/awesome-agent-trust/pull/148)
proposes removal on that basis. Keep both alternatives open pending
clarification. Recheck [upstream #11](https://github.com/linny006/awesome-agent-skills/issues/11),
a concrete selection decision and the applicable terms. Allow the maintainer
a reasonable opportunity to respond before deciding.

Later on January 1, [CodeSigils asked the repository owner](https://github.com/linny006/awesome-agent-skills/issues/11#issuecomment-8275716057)
for an example of how the tracker applies its selection criteria and a link
to the applicable license. Both drafts link to the request. See the
[follow-up log](README.md#follow-up-log) for the January 12 review.

## Reconciliation and follow-up

We compared GitHub threads, tags, license files and package metadata.
We checked registry digests before inspecting selected npm and PyPI archives
without running upstream code. For Apache comparisons we normalized whitespace
and compared the numbered terms. All five repositories were public and
unarchived. This was a targeted recheck, with no full inventory scan.

The [December 29 baseline](../../.github/advisory-baseline.json) records
low stars for Swarm, PermitRail and Veldt KYA and a missing license for
the tracker. AgentSeal has no baseline row. No finding was resolved,
no entry was removed and no exception or baseline changed.

On January 5 consider whether an authorized reminder would help. Recheck
the [license requests](README.md#eligibility-register) on January 12 or
when evidence changes. Track the [two alternatives](README.md#follow-up-log)
at monthly triage. Silence alone never decides eligibility.
