# dos-kernel release and PR follow-up

On 2027-01-01 we rechecked the four open PRs and eleven active upstream
threads from the [previous review](2026-12-30-license-follow-up.md) against
[main at 5a65d9c](https://github.com/CodeSigils/awesome-agent-trust/tree/5a65d9caf19d56bacdd1325e35401dfb59ac79c6).
The advisory baseline was dated 2026-12-29.

## Release evidence

[A community reply](https://github.com/anthony-chaudhary/dos-kernel/discussions/290#discussioncomment-20959239)
correctly identified the default branch's MITNC-1.0 exclusions. The
[tagged v0.30.0 checker](https://github.com/anthony-chaudhary/dos-kernel/blob/4c22f35336d0513d68c772eb549df0ec89de404e/src/dos/commit_audit.py#L840-L852)
has a different grant. Its [license](https://github.com/anthony-chaudhary/dos-kernel/blob/4c22f35336d0513d68c772eb549df0ec89de404e/LICENSE)
matches [MIT](https://opensource.org/license/mit), and the
[manifest](https://github.com/anthony-chaudhary/dos-kernel/blob/4c22f35336d0513d68c772eb549df0ec89de404e/pyproject.toml#L21)
agrees. We found no separate terms for the checker at that revision.

We verified all seven [PyPI files](https://pypi.org/project/dos-kernel/0.30.0/#files)
against their published SHA-256 digests without running package code.
The six wheels and source archive each contain the tagged checker and
license byte for byte. All seven declare MIT in their package metadata.
The [later change](https://github.com/anthony-chaudhary/dos-kernel/commit/c50a0a4b6ed11889666ffc297c40921ff657c9a6)
kept [version 0.30.0](https://github.com/anthony-chaudhary/dos-kernel/blob/c50a0a4b6ed11889666ffc297c40921ff657c9a6/pyproject.toml#L11-L22).
The version number alone therefore cannot identify the applicable terms.

We [replied to @yowanda](https://github.com/anthony-chaudhary/dos-kernel/discussions/290#discussioncomment-20973795)
and verified the published reply and mention. The
[eligibility question](README.md#new-license-questions) remained open
until we assessed the tagged checker's usefulness and maintenance status.

## Listing decision

On 2027-01-01 [PR #145](https://github.com/CodeSigils/awesome-agent-trust/pull/145)
pinned the [listing on main](https://github.com/CodeSigils/awesome-agent-trust/blob/d982a7d43c39e6691a0859fa56c7b645e56cbfe3/README.md#L184)
to the latest published release, v0.30.0. Its
[local Git reader](https://github.com/anthony-chaudhary/dos-kernel/blob/4c22f35336d0513d68c772eb549df0ec89de404e/src/dos/commit_audit.py#L808-L850)
and [tests](https://github.com/anthony-chaudhary/dos-kernel/blob/4c22f35336d0513d68c772eb549df0ec89de404e/tests/test_commit_audit.py#L46-L69)
support the documentation-only example. This check helps reviewers spot
discrepancies in agent work. It cannot establish intent or prove a fix works.

[Upstream CI](https://github.com/anthony-chaudhary/dos-kernel/actions/runs/29602076587)
passed on Python 3.11 through 3.13. The tag predates a
[fix for a false positive](https://github.com/anthony-chaudhary/dos-kernel/issues/239)
when a Makefile adds a test command. The project
[guarantees fixes only for its latest release](https://github.com/anthony-chaudhary/dos-kernel/blob/4c22f35336d0513d68c772eb549df0ec89de404e/SECURITY.md#L23-L27).
Recheck support, source and license before changing the pin. The repository
still triggers `UNKNOWN_LICENSE`. The [decision](README.md#follow-up-log)
requires no exception.

## PR decisions

No author added a reply or revision since the December 30 review.

| PR and reviewed head | Evidence still needed |
| --- | --- |
| [#113 · c22f85c](https://github.com/CodeSigils/awesome-agent-trust/pull/113) | [AgentDNAI](https://github.com/smouj/agentdnai/issues/48) needs a qualifying grant for the identity and audit components. |
| [#114 · 128e664](https://github.com/CodeSigils/awesome-agent-trust/pull/114) | [Preventra](https://github.com/Preventra/preventra/issues/1) needs working code or an implementable specification with terms. |
| [#120 · 20fbffc](https://github.com/CodeSigils/awesome-agent-trust/pull/120) | The [skills tracker](https://github.com/linny006/awesome-agent-skills/issues/11) still lacks evidence of vetting and the referenced license file. |
| [#142 · 462dcbd](https://github.com/CodeSigils/awesome-agent-trust/pull/142) | ODAP Gateway advanced to [9f8b44d](https://github.com/open-data-agent-platform/odap-gateway/blob/9f8b44da20a2821394a094a6501b7c9bfd97d2f3/LICENSE#L117-L133). Its license file is byte-identical to the one in the [change request](https://github.com/CodeSigils/awesome-agent-trust/pull/142#pullrequestreview-6558952627). |

All required checks passed. For each diff applied separately to current
main, `npm run lint`, `npm test` (144 tests), local Markdown links and
`validate-repos.py --pr-base` passed. Only ODAP added advisories, for
low stars and unidentified license. No full scan or changes to listings,
baseline or exceptions. Keep the [January review dates](README.md#december-2026-findings).

## Soloknuckle follow-up

[PR #98](https://github.com/CodeSigils/awesome-agent-trust/pull/98) was
absent from the open list. GitHub returned 404 for the PR, the contributor
profile and the submitted repository. Its visible timeline ends with the
[December 29 change request](https://github.com/CodeSigils/awesome-agent-trust/pull/98#pullrequestreview-6547238330).
The head ref still points to [a90b36e](https://github.com/CodeSigils/awesome-agent-trust/commit/a90b36ec12c41db701c4a778e493e1cfa2bf4423).
The test merge ref combines that head with `5a65d9c`. The entry never
appeared on main. These records do not explain why the PR is unavailable.

The npm metadata for [1.3.1](https://registry.npmjs.org/soloknuckle/1.3.1)
and [1.3.3](https://registry.npmjs.org/soloknuckle/1.3.3) links the same
commit to different repositories. The [older repository](https://github.com/soch-ship-it/soloknuckle/tree/a54fbabce7fbe210375c5b3d141480b4982b6b5f)
does not contain the [reviewed revision](2026-12-29-editorial-reassessment.md#soloknuckle).
[1.3.7](https://registry.npmjs.org/soloknuckle/1.3.7) still names the
unavailable destination. Keep the prior decision pending. On resubmission,
verify the current source, license and requested wording before proceeding.
