# Editorial reassessment of three open proposals

On 2026-12-29 we revisited two [December findings](2026-12-29-advisory-review.md#proposed-actions)
and one contributor submission against [main at 383ace3](https://github.com/CodeSigils/awesome-agent-trust/tree/383ace33be2f6cc07646241bf857071e96650b97).
The question was whether each description and category matched the
[available evidence](../../CRITERIA.md#assessing-evidence).

## Findings

### Binance Skills Hub

**Retain with narrower wording.** The [contribution rules](https://github.com/binance/binance-skills-hub/blob/3e13cce63e11233006ebc6f2bbaa3a24fb5a62e3/CONTRIBUTING.md#L14-L36)
cover code readability, privileges, dependencies and license metadata.
A different account [approved the Binance skill release](https://github.com/binance/binance-skills-hub/pull/362#pullrequestreview-5584391068).
That supports listing a catalog with submission rules in Skills Curation
& Trusted Marketplaces. A single approval cannot establish independent
verification of the entire catalog.

The [MIT license](https://github.com/binance/binance-skills-hub/blob/3e13cce63e11233006ebc6f2bbaa3a24fb5a62e3/skills/binance/binance/LICENSE.md)
covers the named skill. Its [confirmation instruction](https://github.com/binance/binance-skills-hub/blob/3e13cce63e11233006ebc6f2bbaa3a24fb5a62e3/skills/binance/binance/SKILL.md#L99)
describes what an agent should ask a user. It provides no evidence of a
runtime enforcement mechanism. [PR #121](https://github.com/CodeSigils/awesome-agent-trust/pull/121)
retains the catalog link and limits the licensing and confirmation claims to that skill.

### awesome-agent-skills

**Defer [draft #120](https://github.com/CodeSigils/awesome-agent-trust/pull/120).**
The [update workflow](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/.github/workflows/update.yml#L31-L35)
runs a [topic search](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/tracker.py#L34-L64).
The [table generator](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/tracker.py#L85-L95)
displays popularity and activity. We found no selection rubric or scoring
step in that path. The draft accurately describes the tracker but leaves
its [category fit](../../CRITERIA.md#categorization-rules) unresolved.

The [README](https://github.com/linny006/awesome-agent-skills/blob/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa/README.md#L191-L193)
names MIT and points to a file missing from the [reviewed tree](https://github.com/linny006/awesome-agent-skills/tree/d99f15862c104e8bc8f9ad7dd756330bd4bdd9aa).
A third party raised the curation question in [upstream issue #11](https://github.com/linny006/awesome-agent-skills/issues/11).
Check that thread and any published rubric or license text at monthly triage.
If the evidence remains insufficient, give the maintainer an opportunity to
clarify before considering a [separate removal](../../contributing.md#removing-or-replacing-an-entry).

The [January 1 follow-up](2027-01-01-eligibility-review.md#skills-tracker)
compares two published snapshots and records the separate removal draft.

### Soloknuckle

**Await the [requested corrections](https://github.com/CodeSigils/awesome-agent-trust/pull/98#issuecomment-8185741724).**
The contributor and project owner share GitHub account ID 178480331.
At [a90b36e](https://github.com/CodeSigils/awesome-agent-trust/pull/98/commits/a90b36ec12c41db701c4a778e493e1cfa2bf4423),
the submission still said MIT. The [license](https://github.com/z99wE/soloknuckle/blob/ac37aef58275479dadede19b90d5307602fc7a3e/LICENSE)
and [package](https://github.com/z99wE/soloknuckle/blob/ac37aef58275479dadede19b90d5307602fc7a3e/package.json#L65)
agree on ISC, which [qualifies](../../CRITERIA.md#software-licensing).
The [MCP implementation](https://github.com/z99wE/soloknuckle/blob/ac37aef58275479dadede19b90d5307602fc7a3e/cli/mcp-server.ts#L139-L185)
scores the project separately from scanning a diff for secrets.
The [optional command guard](https://github.com/z99wE/soloknuckle/blob/ac37aef58275479dadede19b90d5307602fc7a3e/cli/shell-guard.ts#L9-L20)
supports the governance category. Recheck both the PR body and entry on revision.

## Validation and follow-up

Applied each README diff separately to a disposable checkout of the base
above, including both the original and revised Binance proposal. Ran
`npm run lint`, `npm test` (142 tests), `check-markdown-links.py` and
`validate-repos.py` with and without `--pr-base` set to the base SHA.
All passed. No upstream software was executed.

Both catalog projects retained known repository-level `NO_LICENSE` signals.
Soloknuckle added only `LOW_STARS` in scoped validation. Full scans reported
63 known signals and 25 new ones, or 26 with Soloknuckle. No waiver is needed
for low stars. This targeted review did not reconcile the baseline, exceptions
or unlisted record. Track decisions in the [follow-up log](README.md#follow-up-log).
