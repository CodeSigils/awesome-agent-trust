# SkillFortify, Grantex and Cordum release review

On 2027-01-01 we revisited the [December 30 discussions](2026-12-30-license-follow-up.md)
and three high-priority [software licensing questions](README.md#new-license-questions)
on [main at 9b614e4](https://github.com/CodeSigils/awesome-agent-trust/tree/9b614e4f721337e391a1766cee3abf2edda7355c).
The advisory baseline was dated 2026-12-29. None of the three threads
had a new reply or edit. All three listings remain under review.

## SkillFortify

**Decline the 0.3.3 pin.** The [community reply](https://github.com/qualixar/skillfortify/discussions/18#discussioncomment-20881326)
identified a genuine [MIT release](https://github.com/qualixar/skillfortify/blob/2de4caea2d891f918def5f1d0e6e460f994ac39b/LICENSE).
Its [directory scanner](https://github.com/qualixar/skillfortify/blob/2de4caea2d891f918def5f1d0e6e460f994ac39b/src/skillfortify/cli/scan.py#L99-L129)
performs local [static checks](https://github.com/qualixar/skillfortify/blob/2de4caea2d891f918def5f1d0e6e460f994ac39b/src/skillfortify/core/analyzer/engine.py#L56-L75).
The [CLI tests](https://github.com/qualixar/skillfortify/blob/2de4caea2d891f918def5f1d0e6e460f994ac39b/tests/cli/test_scan.py#L59-L104)
cover clean examples and reported findings.

The [support table](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/SECURITY.md#L3-L9)
still names 0.1.x, but the stated policy limits security updates to the
latest minor release. Neither covers 0.3.3. The [0.6.1 changes](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/CHANGELOG.md#L9-L40)
include checks for compiled code, companion scripts and dependencies.
We found no 0.3.x maintenance branch or backport covering those changes.
The gap matters for a listing that promises supply chain scanning.

The [0.6.1 scanner](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/pyproject.toml#L6-L11)
uses [Elastic-2.0](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/LICENSE#L16-L28),
which restricts managed services. The [MIT grant for benchmarks](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/benchmarks/LICENSE)
does not establish eligibility for the scanner. Reconsider a pin if a
maintained scanner has a qualifying grant and documented coverage.

## Grantex

**Keep the client question open.** The [owner confirmed free use](https://github.com/mishrasanjeev/grantex/discussions/2452#discussioncomment-20898967).
The [redistribution question](https://github.com/mishrasanjeev/grantex/discussions/2452#discussioncomment-20907001)
remains unanswered. The [December 31 release record](https://github.com/mishrasanjeev/grantex/blob/d7faf4704995d28c91cd9ac1f8920adaa76a6eaa/release-status.json#L26-L28)
names [Python 0.10.2](https://pypi.org/project/grantex/0.10.2/#files),
[TypeScript 0.11.0](https://www.npmjs.com/package/@grantex/sdk/v/0.11.0)
and [Go v0.7.1](https://github.com/mishrasanjeev/grantex-go/blob/318c54046dba673cbeb4ce3965af45292c4de7c6/LICENSE#L120-L125).
All three ship identical license files. Despite the [Apache-2.0 notice](https://github.com/mishrasanjeev/grantex/blob/d7faf4704995d28c91cd9ac1f8920adaa76a6eaa/packages/go-sdk/NOTICE#L9-L14),
the [SDK text](https://github.com/mishrasanjeev/grantex/blob/d7faf4704995d28c91cd9ac1f8920adaa76a6eaa/packages/go-sdk/LICENSE#L120-L125)
still replaces the closing redistribution condition in
[Apache section 4](https://www.apache.org/licenses/LICENSE-2.0.txt) with language about contribution rights.

The separate Go repository has an earlier option. Twelve tags through
[v0.2.1](https://github.com/mishrasanjeev/grantex-go/blob/35e7cd49d64dafe62f4d617116a1da5bf4492a07/LICENSE)
carry the standard Apache text. The license changed at
[v0.3.0](https://github.com/mishrasanjeev/grantex-go/commit/1f6806670e908cb5470379c5e370eaff260bb829).
The v0.2.1 [grant](https://github.com/mishrasanjeev/grantex-go/blob/35e7cd49d64dafe62f4d617116a1da5bf4492a07/grants.go#L13-L20)
and [audit](https://github.com/mishrasanjeev/grantex-go/blob/35e7cd49d64dafe62f4d617116a1da5bf4492a07/audit.go#L10-L17)
methods call a [separately licensed service](https://github.com/mishrasanjeev/grantex/blob/d7faf4704995d28c91cd9ac1f8920adaa76a6eaa/LICENSING.md#L5-L12).
The [support table](https://github.com/mishrasanjeev/grantex/blob/d7faf4704995d28c91cd9ac1f8920adaa76a6eaa/SECURITY.md#L11-L22)
lags the release record and excludes v0.2.1. We found the same section 4
discrepancy in the listed Go v0.4.x, Python 0.7.x and TypeScript 0.8.x lines.
Defer a client-only listing pending clear terms for a maintained version.

## Cordum

**No qualifying control-plane release identified.** [The December reply](https://github.com/cordum-io/cordum/discussions/628#discussioncomment-20881328)
came from a community member. The earlier review recorded an accepted answer.
On January 1 GitHub returned an open discussion with no accepted answer.
We found no new maintainer clarification.

All 20 tags, including [v0.9.1](https://github.com/cordum-io/cordum/blob/f27637051f34d959892cff97859e79a7561f74d8/LICENSE)
and [v1.3.3](https://github.com/cordum-io/cordum/blob/4322a996fa953c693a1104bbf1dd7616d39437b8/LICENSE),
have the same root terms after normalizing line endings. The
[current BUSL-1.1 grant](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/LICENSE#L5-L30)
restricts competitive offerings. Apache-2.0 conversion occurs on the earlier
of 2029-01-01 and four years after that version's first public distribution
under these terms. No reviewed version has reached conversion.

The [project's license table](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/README.md#L648-L658)
separates the Apache-licensed CAP protocol from Cordum's
[policy](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/core/controlplane/gateway/handlers_policy.go#L16-L30)
and [approval](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/core/controlplane/gateway/handlers_approvals.go)
services. Both Cordum SDK license files match the root terms. The
[Python 0.1.0 artifacts](https://pypi.org/project/cordum-sdk/0.1.0/#files)
agree. npm returned 404 for `@cordum/sdk`, so we could verify only the
[TypeScript source declaration](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/sdk/typescript/package.json#L45)
and [license](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/sdk/typescript/LICENSE).

## Reconciliation and follow-up

We checked tags, current trees, discussion replies and package metadata.
For [SkillFortify 0.3.3](https://pypi.org/project/skillfortify/0.3.3/#files)
and [0.6.1](https://pypi.org/project/skillfortify/0.6.1/#files), the scanner,
analyzer and license matched their tags in both wheels and source archives.
We verified PyPI SHA-256 digests, npm integrity values and Go module
checksums for v0.2.1 and v0.7.1 without running upstream code.

Three listings reviewed, three open questions and one [declined pin](README.md#follow-up-log).
No full-list scan, baseline changes or exceptions in this review.
Use the [January 5 and 12 review points](README.md#december-2026-findings)
to consider useful follow-ups and check any new grants or releases
before deciding on individual listing changes.
