# License replies and ODAP Gateway review

On 2026-12-30 we checked the five open PRs and 12 linked upstream threads
against [main at fe8c1fa](https://github.com/CodeSigils/awesome-agent-trust/tree/fe8c1fa4bcc30b9408954eeb1ff04e4534d09053).
The advisory baseline was dated 2026-12-29. Three discussions added evidence
to the [previous license review](2026-12-29-license-review.md#five-new-high-priority-findings).
[PR #142](https://github.com/CodeSigils/awesome-agent-trust/pull/142) proposed one new entry.

The [January 1 recheck](2027-01-01-release-recheck.md) covers the three
projects' releases and the current status of the Cordum discussion.

## Findings

All four cases concern the [software licensing criterion](../../CRITERIA.md#software-licensing).
The three existing projects still point to the revisions reviewed on December 29.
Their discussions are upstream. None has a listing PR in this repository.

### Grantex

[Xyvara Labs](https://github.com/mishrasanjeev/grantex/discussions/2452#discussioncomment-20898899)
identified the SDK and platform split. Repository owner
[Sanjeev Kumar](https://github.com/mishrasanjeev/grantex/discussions/2452#discussioncomment-20898967)
confirmed that the clients are free. The [Go](https://github.com/mishrasanjeev/grantex/blob/4573afc0ae5f0d9ba0c56f5586a967e01bc61c0d/packages/go-sdk/LICENSE#L120-L125),
[Python](https://github.com/mishrasanjeev/grantex/blob/4573afc0ae5f0d9ba0c56f5586a967e01bc61c0d/packages/sdk-py/LICENSE#L120-L125)
and [TypeScript](https://github.com/mishrasanjeev/grantex/blob/4573afc0ae5f0d9ba0c56f5586a967e01bc61c0d/packages/sdk-ts/LICENSE#L120-L125)
license files have identical Git blob IDs. Section 4 still substitutes language
about rights to contributions for the [Apache redistribution condition](https://www.apache.org/licenses/LICENSE-2.0.txt).

[Asked @mishrasanjeev](https://github.com/mishrasanjeev/grantex/discussions/2452#discussioncomment-20907001)
to confirm the applicable grant. Verify it before proposing a client-only
entry for grants and audit. The hosted service remains outside that scope.

### Cordum

[Vishit Jiwane](https://github.com/cordum-io/cordum/discussions/628#discussioncomment-20881328)
reported checking historical tags. We independently verified the current
[root](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/LICENSE#L1-L31),
[Python](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/sdk/python/LICENSE)
and [TypeScript](https://github.com/cordum-io/cordum/blob/962c8eb90304796bcfe70e1fceb57b8fa55933d7/sdk/typescript/LICENSE)
terms. All three contain the BUSL-1.1 competitive offering restriction.
Apache conversion uses the earlier of 2029-01-01 and four years from the
specific version’s first public distribution under these terms.

[Thanked @vishit18](https://github.com/cordum-io/cordum/discussions/628#discussioncomment-20907005)
for the community evidence. The [discussion](https://github.com/cordum-io/cordum/discussions/628)
remains open with this answer marked as accepted. We did not independently
audit every tag. At the January review, check whether the maintainers
identified a qualifying control-plane release and verify its effective date
before deciding on the listing.

### SkillFortify

[Vishit Jiwane](https://github.com/qualixar/skillfortify/discussions/18#discussioncomment-20881326)
identified [0.3.3 scanner source](https://github.com/qualixar/skillfortify/blob/2de4caea2d891f918def5f1d0e6e460f994ac39b/src/skillfortify/cli/scan.py)
under [MIT](https://github.com/qualixar/skillfortify/blob/2de4caea2d891f918def5f1d0e6e460f994ac39b/LICENSE).
We checked both wheels and both source archives against PyPI’s SHA-256
digests and inspected the scanner paths and license files without running
the packages. [0.3.3](https://pypi.org/project/skillfortify/0.3.3/#files)
ships the scanner under MIT. [0.6.1](https://pypi.org/project/skillfortify/0.6.1/#files)
ships it under [Elastic-2.0](https://github.com/qualixar/skillfortify/blob/5d7ac6cd9c12490005f77e8a6d5abc53b793bef2/LICENSE#L16-L28).
The separate MIT file in the 0.6.1 source archive covers benchmarks.

[Confirmed the finding with @vishit18](https://github.com/qualixar/skillfortify/discussions/18#discussioncomment-20907006).
The [historical release question](https://github.com/qualixar/skillfortify/discussions/18)
is answered. Review whether 0.3.3 remains useful and maintainable before
proposing a version-specific entry. Its terms cannot establish eligibility
for the current unversioned listing.

### ODAP Gateway

The [submission author](https://github.com/CodeSigils/awesome-agent-trust/pull/142)
also authored the [reviewed gateway revision](https://github.com/open-data-agent-platform/odap-gateway/commit/ed31df9a8d609fc2a70b3bd21b541cfba3d056a0).
The [revocation test](https://github.com/open-data-agent-platform/odap-gateway/blob/ed31df9a8d609fc2a70b3bd21b541cfba3d056a0/integrations/postgresql/connector.integration.ts#L635-L644)
supports the PostgreSQL claim. We inspected the test and [upstream run](https://github.com/open-data-agent-platform/odap-gateway/actions/runs/50752854973)
without running the gateway. The [package](https://github.com/open-data-agent-platform/odap-gateway/blob/ed31df9a8d609fc2a70b3bd21b541cfba3d056a0/package.json#L78)
declares Apache-2.0. Compared with the [standard text](https://www.apache.org/licenses/LICENSE-2.0.txt),
the [license](https://github.com/open-data-agent-platform/odap-gateway/blob/ed31df9a8d609fc2a70b3bd21b541cfba3d056a0/LICENSE#L117-L133)
omits the separate-agreement sentence in section 5 and the contributor
language in section 7. [Requested evidence from @bestchatgpt8](https://github.com/CodeSigils/awesome-agent-trust/pull/142#pullrequestreview-6558952627)
of the applicable grant before approval.

## Reconciliation and follow-up

For the one-line README change at `462dcbdf9`, local lint, 144 tests and
relative links passed. The PR-scoped validator against `fe8c1fa` found
zero hard failures and two new advisories, low stars and unknown license.
[All three required checks passed](https://github.com/CodeSigils/awesome-agent-trust/actions/runs/52709531961).
No full inventory scan, listing edits, exceptions or baseline changes.

We used GitHub PR and discussion records to verify the sender, parent
comment, text and rendered mentions of the four follow-ups. Seven other
active eligibility questions and the separate skills tracker issue still
had no replies. Recheck ODAP on revision and use the [eligibility register](README.md#eligibility-register)
for each high-priority case. Keep the [January 5 and 12 review dates](README.md#december-2026-findings).
Only consider reminders for useful outstanding questions. Record decisions
in the [follow-up log](README.md#follow-up-log) after verification on main.
