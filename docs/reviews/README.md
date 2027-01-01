# Listing reviews

Use this directory to find past assessments and track what happened next.
A review records evidence as of its date. Check the [current list](../../README.md),
[criteria](../../CRITERIA.md) and follow-ups before relying on an old finding.

## Review index

| Date | Scope | Status and next step |
| --- | --- | --- |
| [2027-01-01](2027-01-01-eligibility-review.md) | AgentSeal, Swarm Hedera, PermitRail, Veldt KYA and the skills tracker | Four license questions remain open. [Draft #148](https://github.com/CodeSigils/awesome-agent-trust/pull/148) proposes removing the tracker. |
| [2027-01-01](2027-01-01-release-recheck.md) | SkillFortify, Grantex and Cordum releases | Declined the SkillFortify 0.3.3 pin. All three current listings remain [under review](#new-license-questions). |
| [2027-01-01](2027-01-01-dos-kernel-release.md) | dos-kernel release evidence and four open PRs | [Verified the pinned v0.30.0 listing](#follow-up-log). The four reviewed PRs still need evidence. |
| [2026-12-30](2026-12-30-license-follow-up.md) | Three upstream discussions and ODAP Gateway PR #142 | See the [January release review](2027-01-01-release-recheck.md) and [ODAP request](#pending-submissions). |
| [2026-12-29](2026-12-29-advisory-review.md) | 73 active signals across 57 repositories and four standards, plus one unlisted record | Open. Two standards descriptions corrected. See the [eligibility register](#eligibility-register). Review the [remaining proposals](2026-12-29-advisory-review.md#proposed-actions) before reconciling the baseline. |
| [2026-12-29](2026-12-29-editorial-reassessment.md) | Binance Skills Hub, awesome-agent-skills and Soloknuckle | Binance wording corrected. Tracker eligibility and Soloknuckle wording remain open in the [follow-up log](#follow-up-log). |
| [2026-12-29](2026-12-29-license-review.md) | All 15 unidentified licenses and a separate skills tracker check | Nine license questions opened or carried forward across the [new](#new-license-questions) and [earlier](#december-2026-findings) threads. Five entries retained and [ops0 corrected](#follow-up-log). |

### 2026-12-29 reconciliation

The full scan of [3fe714a](https://github.com/CodeSigils/awesome-agent-trust/tree/3fe714a4202579e6c4ee4b21cee5b47c962e1793)
covered 143 GitHub repositories with zero hard failures, 63 known flags
and 25 flags outside the baseline. All 25 default-branch tips matched
the revisions cited in the linked reviews. Reuse those component and
license checks while the reviewed revisions and claims remain unchanged.

| Signals | Disposition | Next action |
| --- | --- | --- |
| [Nine low-star projects](2026-12-29-advisory-review.md#new-signals) | All still below five stars. Retain all nine. | Recheck counts at baseline review. |
| [One inactive collection](2026-12-29-advisory-review.md#new-signals) | The [A2A catalog](https://github.com/isekOS/awesome-a2a-agents/blob/2651bc92a674fd7376e424a30366891ec63efde9/README.md) includes CrewAI and LangGraph examples alongside A2A resources. Last push 2025-09-27. | Keep the historical scope. Require project-level evidence before claiming protocol support throughout. |
| [15 unidentified licenses](2026-12-29-license-review.md) | Five scoped entries retained, [ops0 corrected](#follow-up-log), [five new](#new-license-questions) and [four earlier](2026-12-29-license-review.md#six-previously-reviewed-projects) requests unresolved. | Recheck the affected components and grants on reply or revision. |

All nine license threads were open with zero comments. The separate
Preventra, foundation profile and skills tracker threads were also open
without replies. On [PR #98](https://github.com/CodeSigils/awesome-agent-trust/pull/98)
the latest conversation comment remained the maintainer request.
Keep the [January review dates](#december-2026-findings). No baseline
or exception changes follow from this reconciliation.

## When to review

Follow the [review calendar](../ROADMAP.md#review-cadence). Check automated
reports weekly and revisit open findings monthly. Reconcile all advisory
signals and exceptions quarterly. Review all listings annually, including
ones that have never raised an advisory. Recheck affected entries promptly
after ownership changes, relicensing, archival, destination changes or
credible complaints. These are maintainer reviews. No new CI job is implied.

Use a dated record for a substantive review. Routine checks with no new
evidence can stay in their existing workflow or PR. Search this directory
for the project name, previous owners and URLs before starting.

## Evidence and decisions

1. Record the date, list commit, baseline date, scope, commands or run links
   and any incomplete lookups. Follow the [operating procedure](../MAINTENANCE.md#listing-reviews).
   Count signals separately from unique projects. Distinguish an unlisted
   project from a verified improvement. Never infer eligibility from stars.
2. Check the actual owner, destination, history and relevant component.
   Link to the exact commit and file, release or dated standard where possible.
   Record what you inspected, what you ran and what remains unverified.
   A public project may accept third-party submissions.
3. For software, [verify the license](../MAINTENANCE.md#verify-software-licensing)
   of the feature described. Compare its text, headers and package declarations
   with the [official references](../../CRITERIA.md#software-licensing).
   Look for component-specific terms. Missing metadata alone cannot establish
   that a project lacks permission to reuse the software. Conversely,
   GitHub can return a license object with `spdx_id` set to `NOASSERTION`.
   The validator reports this as `UNKNOWN_LICENSE` and an empty license
   field as `NO_LICENSE`. Inspect the grant for the exact component even
   when neither advisory appears.
4. Separate the observed fact from the open question and recommendation.
   Cite the relevant criterion. Use the priority guide below to plan follow-up.
   Keep [sensitive reports](../../SECURITY.md#reporting-a-vulnerability) private.

| Priority | What warrants attention | Next step |
| --- | --- | --- |
| High | Evidence conflicts with a core eligibility requirement or the destination is unsafe | Check promptly. Seek clarification, a qualifying component or a replacement. |
| Medium | Ambiguous terms, unclear ownership or an unsupported capability claim | Identify the missing evidence and propose a precise correction. |
| Routine | Low stars, older activity or a valid external specification without contrary evidence | Keep under review and record the signal at reconciliation. |

Priorities guide editorial review. Only the [validation rules](../../CRITERIA.md#quality-gates)
determine CI failures.

## Follow-up and corrections

- Publication alone changes no listing, baseline or waiver. In an authorized
  public follow-up, thank the contributor, identify the exact entry and link
  the evidence. Ask the person who can clarify it a specific question. Follow
  [upstream clarification steps](../MAINTENANCE.md#clarify-an-upstream-finding)
  for project questions and [PR conventions](../MAINTENANCE.md#give-a-decision-in-the-pr-conversation)
  for submission corrections.
- On a reply or license change, [recheck the affected release](../MAINTENANCE.md#recheck-replies-and-license-changes).
  Link the response and current grant beside the earlier evidence. Record
  unresolved differences even if the label or comment count stayed the same.
- Give maintainers a reasonable opportunity to respond before a contested
  removal. Apply the [removal procedure](../../contributing.md#removing-or-replacing-an-entry)
  for exceptions. Silence alone does not confirm a finding.
- Use the [eligibility register](#eligibility-register) for high-priority
  questions and the [follow-up log](#follow-up-log) for other decisions.
  Record the review and action dates, project, status, evidence and next step,
  including a decision to retain a listing. Apply the same status definitions.
- Keep the dated assessment intact. For new evidence or a mistake, link
  a dated correction or subsequent review here and add a pointer from the
  original. Explain what changed. Correct the original public thread when
  authorized. Update the index when the review closes.

### Follow-up log

These entries track the [December review recommendations](2026-12-29-advisory-review.md#proposed-actions),
including the [standards entries](2026-12-29-advisory-review.md#four-external-standards-entries).

| Action date | Entry | Status | Decision and evidence |
| --- | --- | --- | --- |
| 2026-12-29 | W3C Decentralized Identifiers | Resolved | [PR #107](https://github.com/CodeSigils/awesome-agent-trust/pull/107) [updated the listing](https://github.com/CodeSigils/awesome-agent-trust/commit/35236c07307d6347389fb0be8cbc5171488baf36) to distinguish the subject from the controller under [DID Core B.9.2](https://www.w3.org/TR/did-core/#set-2-the-did-subject-is-not-the-did-controller). |
| 2026-12-29 | ERC-8004 Registry | Resolved | [PR #108](https://github.com/CodeSigils/awesome-agent-trust/pull/108) [updated the listing](https://github.com/CodeSigils/awesome-agent-trust/commit/d4898c2c72ced63e5b77c31cefe7ac5a48697ed4) to identify the [draft](https://eips.ethereum.org/EIPS/eip-8004) and its three registries. |
| 2026-12-29 | Jean-Claw-Van-Damme | Resolved | [PR #118](https://github.com/CodeSigils/awesome-agent-trust/pull/118) describes the [permission instructions](https://github.com/agenticpoa/jean-claw-van-damme/blob/8d29497dc6801eaafee2524d6baed36c8f97b47e/SKILL.md) and scripts. Require evidence of enforcement before describing a mandatory runtime gate. |
| 2026-12-29 | Fides Protocol | Resolved | [PR #119](https://github.com/CodeSigils/awesome-agent-trust/pull/119) links the [MIT-designated protocol layer](https://github.com/edwang2006/fides_protocol/blob/9f19a7393015aae29c98672af917453b46a2ed68/README.md#license) and describes its [SDK checks](https://github.com/edwang2006/fides_protocol/blob/9f19a7393015aae29c98672af917453b46a2ed68/protocol/sdk/src/intent.rs). The listing makes no claim about the proxy or universal interception. |
| 2026-12-29 | awesome-agent-skills | Open | [Draft #120](https://github.com/CodeSigils/awesome-agent-trust/pull/120) describes the tracker accurately. Recheck [upstream #11](https://github.com/linny006/awesome-agent-skills/issues/11), selection criteria and [release evidence](2026-12-29-license-review.md#skills-tracker) at monthly triage. |
| 2026-12-29 | Binance Skills Hub | Resolved | [PR #121](https://github.com/CodeSigils/awesome-agent-trust/pull/121) [corrected the listing](https://github.com/CodeSigils/awesome-agent-trust/commit/8099f40021820d709219136fc514ba4ad0bbac4a). The [catalog rules and release approval](2026-12-29-editorial-reassessment.md#binance-skills-hub) support the category. Only the named skill carries the MIT claim. |
| 2026-12-29 | Soloknuckle | Awaiting response | [Requested corrections](https://github.com/CodeSigils/awesome-agent-trust/pull/98#issuecomment-8185741724) remain open. On revision, [verify ISC attribution and the distinction between diff scanning and project checks](2026-12-29-editorial-reassessment.md#soloknuckle). |
| 2027-01-01 | Soloknuckle | Awaiting response | [PR and destination unavailable](2027-01-01-dos-kernel-release.md#soloknuckle-follow-up). No revision on the PR head. Verify the destination as well as both corrections if the submission returns. |
| 2027-01-01 | dos-kernel | Resolved | [PR #145](https://github.com/CodeSigils/awesome-agent-trust/pull/145) pinned the MIT-licensed v0.30.0 commit auditor. Verified [one entry under Audit Trails & Observability](https://github.com/CodeSigils/awesome-agent-trust/blob/d982a7d43c39e6691a0859fa56c7b645e56cbfe3/README.md#L184) on main. [Recheck support and terms](2027-01-01-dos-kernel-release.md#listing-decision) on the next release. |
| 2027-01-01 | SkillFortify 0.3.3 pin | Declined | [The MIT release falls outside security support](2027-01-01-release-recheck.md#skillfortify). The [current listing](#new-license-questions) remains open for review. |
| 2027-01-01 | awesome-agent-skills | Open | [Publication history](2027-01-01-eligibility-review.md#skills-tracker) shows automated selection. Compare [removal #148](https://github.com/CodeSigils/awesome-agent-trust/pull/148) with [wording #120](https://github.com/CodeSigils/awesome-agent-trust/pull/120) after checking for evidence of curation and allowing clarification. |
| 2027-01-01 | linny006/awesome-agent-skills | Awaiting response | [Asked the owner](https://github.com/linny006/awesome-agent-skills/issues/11#issuecomment-8275716057) how the tracker selects and rates entries and which license covers the code. Both drafts link to the same conversation. Recheck on January 12 or when evidence changes. |
| 2026-12-29 | ops0 CLI | Resolved | [PR #126](https://github.com/CodeSigils/awesome-agent-trust/pull/126) [updated the listing](https://github.com/CodeSigils/awesome-agent-trust/commit/6a4f1df88bc8c8d51dffeffed99b75ed5971ff05) to describe file submission and reporting. The [validation service](2026-12-29-license-review.md#other-newly-assessed-projects) performs the checks. |
| 2026-12-29 | SecOpsAgentKit, Awesome AI Agents Security, Ratify Protocol | Resolved | Retain the [reviewed scopes](2026-12-29-license-review.md#other-newly-assessed-projects) on list revision 92328e3. Recheck on changes to the code, directory or specification terms. |
| 2026-12-29 | Mimir and Cullis SDK | Resolved | [Confirmed existing scope](2026-12-29-license-review.md#six-previously-reviewed-projects) on list revision 92328e3. Keep gateway licensing and scoring limits explicit. |
| 2026-12-29 | Xucion/TEE-backed-Private-Memory-Layer-for-Agents | Resolved | [PR #100](https://github.com/CodeSigils/awesome-agent-trust/pull/100) removed the listing. Retired its [unlisted LOW_STARS row](2026-12-29-advisory-review.md#unlisted-baseline-record) after rechecking the [successor design](https://github.com/Xucion/Memory_Vault/blob/cad1cbbe50e8e66c932c48dfadeb7522e3f03a15/docs/DESIGN.md). No star gain or replacement was inferred. |
| 2026-12-29 | Agentic AI Foundation profile | Resolved | Verified [PR #112](https://github.com/CodeSigils/awesome-agent-trust/pull/112) on main at 33c53db. The [listing](https://github.com/CodeSigils/awesome-agent-trust/blob/33c53db9cf2a808fda49c8100f61aab2e5158751/README.md#L242) links to MCP authorization. The [baseline](https://github.com/CodeSigils/awesome-agent-trust/blob/33c53db9cf2a808fda49c8100f61aab2e5158751/.github/advisory-baseline.json#L39-L45) records the reviewed external link and drops both directory flags. See [Kin Lane’s clarification](#foundation-profile-correction). |

## Eligibility register

Track one row for every high-priority finding, even before a PR exists.
Identify the reviewed repository and component, date, current status,
evidence and next action. Recheck on resubmission, rename, ownership
transfer or new evidence. Link the original and successor rows when a
decision changes. Preserve closed rows so a reviewer can trace the outcome.

Use **Open** while investigating or drafting. Use **Awaiting response**
only after a question has actually been sent and linked. Use **Resolved**
after verifying the decision on `main`, **Declined** for a documented
decision against the proposed action, or **Superseded** with a link to the
replacement finding. Closing a PR alone does not close an eligibility question.

### Pending submissions

| Project | Status | Evidence and next action |
| --- | --- | --- |
| open-data-agent-platform/odap-gateway | Awaiting response | [PR #142 review, 2026-12-30](https://github.com/CodeSigils/awesome-agent-trust/pull/142#pullrequestreview-6558952627). Verify the [PostgreSQL gateway grant](2026-12-30-license-follow-up.md#odap-gateway) on reply or revision. CI passed. |

### New license questions

The [2026-12-29 license review](2026-12-29-license-review.md#five-new-high-priority-findings)
records pinned terms and component evidence. Each name links to the
license commit used to verify the contact. The [December 30 follow-up](2026-12-30-license-follow-up.md)
records evidence from three discussions. Check the linked threads on the
[review dates](#december-2026-findings).
A contact’s commit history does not establish authority to change the license.

| Project | Status | Evidence and next action |
| --- | --- | --- |
| anthony-chaudhary/dos-kernel | Resolved | [Asked Anthony Chaudhary on 2026-12-29](https://github.com/anthony-chaudhary/dos-kernel/discussions/290). [Community reply](https://github.com/anthony-chaudhary/dos-kernel/discussions/290#discussioncomment-20959239) and [verification on 2027-01-01](https://github.com/anthony-chaudhary/dos-kernel/discussions/290#discussioncomment-20973795). The [verified listing](#follow-up-log) covers only the tagged release. The [later restrictions](https://github.com/anthony-chaudhary/dos-kernel/blob/c50a0a4b6ed11889666ffc297c40921ff657c9a6/LICENSE#L23-L46) still apply to the reviewed default branch. |
| cordum-io/cordum | Open | [Asked 2026-12-29](https://github.com/cordum-io/cordum/discussions/628) · [Yaron (@yaront1111)](https://github.com/cordum-io/cordum/commit/14cb44110254a153ea6932ee2c8dd942fb9b5b40). [Community answer](https://github.com/cordum-io/cordum/discussions/628#discussioncomment-20881328) and [acknowledgment, 2026-12-30](https://github.com/cordum-io/cordum/discussions/628#discussioncomment-20907005). [All 20 tags](2027-01-01-release-recheck.md#cordum) carry BUSL-1.1. Recheck for a qualifying control-plane grant on January 12. |
| getagentseal/agentseal | Awaiting response | [Asked 2026-12-29](https://github.com/getagentseal/agentseal/issues/42) · [Resham Joshi (@iamtoruk)](https://github.com/getagentseal/agentseal/commit/9c441c52c4793fff05a9aaca565485b699c64ccc). [Terms](https://github.com/getagentseal/agentseal/blob/7c2a22891465ac4c00bd45f4a50c742aa4651275/LICENSE). Which scanner version, if any, has a current open-source grant? [January 1](2027-01-01-eligibility-review.md#agentseal) · The MIT release predates both scanners. |
| mishrasanjeev/grantex | Awaiting response | [Asked 2026-12-29](https://github.com/mishrasanjeev/grantex/discussions/2452) · [Sanjeev Kumar (@mishrasanjeev)](https://github.com/mishrasanjeev/grantex/commit/29c707d5c88d01bdaf6e347e089941eb0b57c380). [Owner confirmed free clients](https://github.com/mishrasanjeev/grantex/discussions/2452#discussioncomment-20898967). [Follow-up, 2026-12-30](https://github.com/mishrasanjeev/grantex/discussions/2452#discussioncomment-20907001) asks which terms govern redistribution. [Current SDKs still differ from Apache-2.0](2027-01-01-release-recheck.md#grantex). The standard text in Go v0.2.1 predates the supported line. Await clarification for a maintained client. |
| qualixar/skillfortify | Open | [Asked 2026-12-29](https://github.com/qualixar/skillfortify/discussions/18) · [Varun Pratap Bhardwaj (@varun369)](https://github.com/qualixar/skillfortify/commit/0fac8a953f19ea2c4294bfd1ccad06f3cb43b47a). [Community evidence](https://github.com/qualixar/skillfortify/discussions/18#discussioncomment-20881326) and [verification reply, 2026-12-30](https://github.com/qualixar/skillfortify/discussions/18#discussioncomment-20907006). [Declined the 0.3.3 pin](2027-01-01-release-recheck.md#skillfortify) on January 1. Check for a maintained, qualifying scanner before deciding the current listing. |

### December 2026 findings

All seven [priority findings](2026-12-29-advisory-review.md#proposed-actions)
were rechecked on 2026-12-29 against the same upstream revisions.
Five returned `NOASSERTION` and two had no GitHub license object. These
observations alone settle none of the seven cases.

Check replies as they arrive. On 2027-01-05, consider a reminder in the
original thread if authorized and still useful. On 2027-01-12, recheck
each unresolved entry against current upstream files and any replies.
Record the evidence and next step even if the question remains open.
These dates are review points. Silence alone never triggers removal.

For the January review, start with the [five new license questions](#new-license-questions)
and the five unanswered requests below. At the earlier December 29 recheck all eleven
threads and the [skills tracker request](https://github.com/linny006/awesome-agent-skills/issues/11)
were open without comments. All twelve project tips matched the reviewed
revisions. [Kin Lane later replied](#foundation-profile-correction). The remaining drafts need the following evidence.

| Draft | Question for the next review |
| --- | --- |
| [#113](https://github.com/CodeSigils/awesome-agent-trust/pull/113) | Which grant covers the AgentDNAI implementation? |
| [#114](https://github.com/CodeSigils/awesome-agent-trust/pull/114) | Is there now working Preventra code or an implementable specification? |
| [#120](https://github.com/CodeSigils/awesome-agent-trust/pull/120) | Do selection and release records support the skills curation category? Check at monthly triage. [Revision 20fbffc](https://github.com/CodeSigils/awesome-agent-trust/blob/20fbffc65804c3e9147c36451defec5b1c6f9d4f/README.md) preserves the adjacent [Binance correction](https://github.com/CodeSigils/awesome-agent-trust/pull/121). |
| [#148](https://github.com/CodeSigils/awesome-agent-trust/pull/148) | Alternative to #120. Does any reply to the [January 1 request](https://github.com/linny006/awesome-agent-skills/issues/11#issuecomment-8275716057) or new evidence demonstrate curation in the [published tracker](2027-01-01-eligibility-review.md#skills-tracker)? |

[Soloknuckle #98](2026-12-29-editorial-reassessment.md#soloknuckle) is
separate. Recheck the license attribution and the distinction between diff
scanning and project checks when the contributor revises the submission.

| Project | Status | Evidence and next action |
| --- | --- | --- |
| smouj/agentdnai | Awaiting response | [Asked 2026-12-29](https://github.com/smouj/agentdnai/issues/48). [Root restrictions](https://github.com/smouj/agentdnai/blob/1056acdd1e58d8fb5d2bb5a3fd115a52a9e0f893/LICENSE#L1-L32) and [package declaration](https://github.com/smouj/agentdnai/blob/1056acdd1e58d8fb5d2bb5a3fd115a52a9e0f893/package.json#L6) conflict with software eligibility. [PR #113](https://github.com/CodeSigils/awesome-agent-trust/pull/113) proposes removal. Verify any qualifying grant for the identity and audit components before deciding. |
| Preventra/preventra | Awaiting response | [Asked 2026-12-29](https://github.com/Preventra/preventra/issues/1). [Project status](https://github.com/Preventra/preventra/blob/8d7db0771fdeebb54eb5d1d31c389f62cb2f24c7/README.md#L56-L62) describes work preceding code. [PR #114](https://github.com/CodeSigils/awesome-agent-trust/pull/114) proposes removal. Check for working infrastructure or an implementable public specification. |
| api-evangelist/agentic-ai-foundation | Resolved | [Kin Lane replied](https://github.com/api-evangelist/agentic-ai-foundation/issues/1#issuecomment-8191072173) on 2026-12-29. [PR #112](https://github.com/CodeSigils/awesome-agent-trust/pull/112) replaces the independent directory with a [primary specification](#foundation-profile-correction). [Verified on main](#follow-up-log) at 33c53db. |
| cullis-security/cullis | Resolved | [PR #111](https://github.com/CodeSigils/awesome-agent-trust/pull/111) [narrowed the entry](https://github.com/CodeSigils/awesome-agent-trust/commit/124aa6eee6343698e2a0ebd7c1b654ac9b62272c) to the [Python client](https://github.com/cullis-security/cullis/blob/7adce695606f9309127c81337138fc20fe78b1af/cullis_sdk/README.md). The [SDK grant](https://github.com/cullis-security/cullis/blob/7adce695606f9309127c81337138fc20fe78b1af/cullis_sdk/LICENSE) and [upstream packaging decision](https://github.com/cullis-security/cullis/pull/1075) identify Apache-2.0 separately from the [gateway terms](https://github.com/cullis-security/cullis/blob/7adce695606f9309127c81337138fc20fe78b1af/LICENSE). Verified on `main`. |
| SwarmProtocol-fun/swarm-hedera | Awaiting response | [Asked 2026-12-29](https://github.com/SwarmProtocol-fun/swarm-hedera/issues/1). The [custom license](https://github.com/SwarmProtocol-fun/swarm-hedera/blob/fca8c2a66571b64f129272aa392b4e546d91843c/LICENSE#L26-L70) addresses IP transfers and expressly permits non-exclusive commercial licensing. Verify which OSI-approved grant covers the implementation. Do not equate this clause with a general commercial ban. [January 1](2027-01-01-eligibility-review.md#swarm-hedera) · No alternative release found. |
| chokonaira/permitrail | Awaiting response | [Asked 2026-12-29](https://github.com/chokonaira/permitrail/issues/20). [Package metadata](https://github.com/chokonaira/permitrail/blob/b35d2c238bd7370c064330bfa1e7a3bc0dc332a0/package.json#L7) says Apache-2.0. The [root](https://github.com/chokonaira/permitrail/blob/b35d2c238bd7370c064330bfa1e7a3bc0dc332a0/LICENSE#L68-L78) and [core](https://github.com/chokonaira/permitrail/blob/b35d2c238bd7370c064330bfa1e7a3bc0dc332a0/packages/core/LICENSE#L68-L78) texts omit the patent grant qualification in [section 3](https://www.apache.org/licenses/LICENSE-2.0.html#patent). Compare any corrected copies with the standard text. [January 1](2027-01-01-eligibility-review.md#permitrail) · Six packages carry the same text. |
| veldtlabs/veldt-kya | Awaiting response | [Asked 2026-12-29](https://github.com/veldtlabs/veldt-kya/discussions/140). [Package metadata](https://github.com/veldtlabs/veldt-kya/blob/edafd9d1f2392e7a6c0ecf39a472f78b25ec4c64/pyproject.toml#L17) says Apache-2.0. The [license](https://github.com/veldtlabs/veldt-kya/blob/edafd9d1f2392e7a6c0ecf39a472f78b25ec4c64/LICENSE#L138-L173) differs in sections 6 and 9, including language about fees for support. Verify which grant applies to the listed package. [January 1](2027-01-01-eligibility-review.md#veldt-kya) · All 68 tags carry the same text. |
| linny006/awesome-agent-skills | Awaiting response | [Asked @linny006 on 2027-01-01](https://github.com/linny006/awesome-agent-skills/issues/11#issuecomment-8275716057). GitHub identifies the [author of issue #1](https://github.com/linny006/awesome-agent-skills/issues/1) as the repository owner. Verified the rendered mention. On January 12 check for a selection rule, an example of its use and the tracker license before deciding between [#120](https://github.com/CodeSigils/awesome-agent-trust/pull/120) and [#148](https://github.com/CodeSigils/awesome-agent-trust/pull/148). |

### Clarification contact check on 29 December 2026

We checked 12 upstream threads and four related drafts. After the API Evangelist
greeting correction, 10 of the 11 requests written by CodeSigils contain a rendered
individual mention. All 12 threads were open without replies. This
records visible text only. Keep the [January review dates](#december-2026-findings).

| Case | Contact evidence and disposition |
| --- | --- |
| Preventra | The [founder-steward statement](https://github.com/Preventra/preventra/blob/8d7db0771fdeebb54eb5d1d31c389f62cb2f24c7/README.md#L17) and [linked commit](https://github.com/Preventra/preventra/commit/8d7db0771fdeebb54eb5d1d31c389f62cb2f24c7) identify Patrick Boudreau. Verified the rendered @fixcoreai-cloud mention in the edited [issue](https://github.com/Preventra/preventra/issues/1) and [draft #114](https://github.com/CodeSigils/awesome-agent-trust/pull/114). A reply upstream is sufficient. |
| API Evangelist | [Kin Lane](https://github.com/kinlane) authored the [index revision](https://github.com/api-evangelist/agentic-ai-foundation/commit/d67fb381179ecd1a78e7448ffca0fbbbb8e06f19). On 29 December we edited the greeting in [issue #1](https://github.com/api-evangelist/agentic-ai-foundation/issues/1) and verified the rendered @kinlane mention. Keep replies upstream and [draft #112](https://github.com/CodeSigils/awesome-agent-trust/pull/112) open. Authorship of the index does not establish authority to speak for the foundation. |
| Swarm | [Issue #1](https://github.com/SwarmProtocol-fun/swarm-hedera/issues/1) addresses maintainers. The [commit](https://github.com/SwarmProtocol-fun/swarm-hedera/commit/fca8c2a66571b64f129272aa392b4e546d91843c) has no linked author account. Retain the role greeting until a contact can be verified. |
| AgentDNAI | [Issue #48](https://github.com/smouj/agentdnai/issues/48) already mentions the repository owner. No duplicate mention needed in [draft #113](https://github.com/CodeSigils/awesome-agent-trust/pull/113). |
| Skills tracker | [Issue #11](https://github.com/linny006/awesome-agent-skills/issues/11) was opened by a third party. Leave it intact. [Draft #120](https://github.com/CodeSigils/awesome-agent-trust/pull/120) records our assessment. |

### Foundation profile correction

On 2026-12-29 we rechecked the [profile](https://github.com/api-evangelist/agentic-ai-foundation/blob/d67fb381179ecd1a78e7448ffca0fbbbb8e06f19/README.md#L65-L100).
The initial removal recommendation gave too much weight to repository size.
The README indexes externally hosted project and schema material. We verified
the [MCP profile](https://apis.io/apis/agentic-ai-foundation/model-context-protocol/)
and [authentication page](https://apis.io/security/agentic-ai-foundation/agentic-ai-foundation-authentication/).
That supports describing a third-party index. It does not establish that the
foundation maintains the index or that every linked artifact is current.
The following clarification settles the [scope question](../../CRITERIA.md#exclusion-criteria).

On 2026-12-29, [Kin Lane](https://github.com/api-evangelist/agentic-ai-foundation/issues/1#issuecomment-8191072173), author of the
[index revision](https://github.com/api-evangelist/agentic-ai-foundation/commit/d67fb381179ecd1a78e7448ffca0fbbbb8e06f19),
confirmed that API Evangelist independently maintains the directory.
[We thanked him](https://github.com/api-evangelist/agentic-ai-foundation/issues/1#issuecomment-8192222405).
Use the [foundation website](https://aaif.io/) for its projects and the
[API Evangelist directory](https://github.com/api-evangelist/agentic-ai-foundation)
for third-party profiles. For implementers, the [MCP authorization specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)
describes how clients obtain and present access tokens for protected HTTP
resources. We reviewed that destination and recorded its external-link flag
in place of the directory's low-star and missing-license flags. No exception
is required.

## Review template

Save as `YYYY-MM-DD-topic.md` and add it to the index. Use a short topic
such as `advisory-review` or `licensing-review`.

```markdown
# Review title

Review date and trigger
List revision, baseline date and previous review links
Scope, commands, workflow runs and limits

## Findings

| Project and signal | Priority | Observed evidence and revision | Criterion and open question | Proposed action |
| --- | --- | --- | --- | --- |

## Reconciliation

Unique entries, new and known signals, resolved and unlisted records,
unavailable lookups, exceptions and review dates

## Follow-up

Link each high-priority row to the register. Include the follow-up log,
next review and any dated corrections.
```
