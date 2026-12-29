# Criteria for Inclusion

Projects listed in awesome-agent-trust must meet the following criteria.
These gates keep the list focused on active, relevant, and trustworthy
projects in the agent identity and governance ecosystem.

## Relevance

The project must directly address one of these domains:

- Agent naming & discovery
- Agent identity & cryptographic identity (DIDs, Ed25519, zero-trust)
- Governance & policy enforcement (policy-as-code, execution sandboxing, approval gates)
- Permissions & authorization (tool-level auth, delegation, OAuth for agents)
- Trust registries, verification & attestation
- Agent reputation & scoring
- Audit trails & observability
- Security & scanning (vulnerability detection, supply chain, red-teaming)
- Skills curation & trusted marketplaces
- Agent-to-agent protocols & trust infrastructure
- Attestation & confidential computing

## Quality Gates

Projects listed on this index are checked by the repo validation script
(`.github/scripts/validate-repos.py`). On pull requests, live GitHub checks
cover added or changed entries and newly linked GitHub repositories. Scheduled,
main-branch, and default local runs check the full list. Ordering and state-file
configuration remain list-wide. An unreadable PR base fails closed. Two
severity levels exist:

| Level            | Trigger                                                                   | Effect                                                                         |
| ---------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| **Hard failure** | Repository is missing, non-public or archived, or validation cannot complete reliably | CI fails — fix the entry or rerun after the infrastructure problem is resolved |
| **Soft flag**    | Below star threshold, missing or unidentified license, inactive, or weak description  | Advisory signal for human review — never blocks a pull request                 |

| Gate                       | Threshold                                                                 | Severity                                                                       |
| -------------------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| Public repository          | GitHub returns 200 with public visibility and `private: false`             | **Hard failure**                                                               |
| Not archived               | `archived: false` in API response                                         | **Hard failure**                                                               |
| License detection          | GitHub detects a license, or a documented specification exception applies | Missing or inconclusive detection is advisory. Reviewers verify software licensing manually. |
| Star count                 | Below five stars                                                          | Advisory observation only. Never blocks inclusion or replaces reviewer judgment. |
| Recent activity            | Repository push within the last 12 months                                 | Advisory soft flag; `pushed_at` is only a maintenance proxy                    |
| Meaningful description     | ≥15 characters describing what it does                                    | Soft flag                                                                      |
| List entry format          | `- [Name](url) - Description` (must include description after link)       | Soft flag                                                                      |
| Entry code host            | Entry links a recognized non-GitHub code host (GitLab, Codeberg, sr.ht, Bitbucket, or similar) | Advisory soft flag; existence, license, and activity are not machine-validated the way GitHub entries are |
| External or unsupported link | Website, unrecognized host or GitHub entry without a usable repository path | Advisory flag requiring manual destination review |
| Category ordering          | Display names are alphabetical within each category                       | **Hard failure**                                                               |

**Hard failures** in the PR's validation scope must be fixed before it can
merge. Full scans also report existing list debt for maintainers to address.
If a repository is confirmed deleted, non-public or archived, remove it or
replace it with a verified successor. API, authentication and network failures
also block validation. Confirm the repository's status before removing it.

**License detection.** Reviewers [verify the license](#software-licensing)
for every software entry, even when GitHub supplies a license label.
A null or empty license object in GitHub metadata triggers
`NO_LICENSE`. A populated object with a null, blank or `NOASSERTION` SPDX
identifier triggers `UNKNOWN_LICENSE`. Both prompt manual review. If the
populated object omits the identifier field or supplies an invalid type,
validation reports an API error. This says nothing about eligibility.

**Soft flags** do not block pull requests. They identify projects that may be
early-stage, dormant, underspecified, or missing machine-detectable licensing.
Human review may retain a project when stronger evidence exists, such as a
recognized specification process, independent interoperability verification,
documented adoption, or foundation governance. Stars alone never establish
quality or trustworthiness. Star counts are advisory discovery metadata
only — a sub-five-star repository is a secondary advisory signal for
reviewers, not an eligibility rule or an exception request. Contributors
may provide adoption, governance, interoperability, or maintenance
evidence when useful to help reviewers assess an entry. See
`contributing.md` for details.

Entries that link a recognized non-GitHub code host or another external
destination are surfaced as advisory soft flags, so the destination is
reviewed instead of silently skipping validation.

The dated `.github/advisory-baseline.json` records already-observed soft flags
so scheduled runs emphasize new and resolved signals. It is derived monitoring
state, not an approval or exception. `.github/repo-exceptions.json` is the only
place where a reviewed signal may be waived.

The [validation workflow](.github/workflows/validate.yml) reports live
repository advisory drift on full scans. The [freshness workflow](.github/workflows/dependency-freshness.yml)
reports pinned Action revisions, non-GitHub README links, baseline counts
and exception review dates. These freshness and advisory reports are non-blocking and do not
replace Dependabot review or maintainer decisions.

## Software licensing

The functionality described in a software entry must be available under an
[OSI-approved license](https://opensource.org/licenses). Use the
[SPDX License List](https://spdx.org/licenses/) to identify the exact terms
and version. SPDX also identifies licenses that lack OSI approval.

These examples link to the publisher or OSI license text. Other OSI-approved
licenses qualify on the same terms. Check the actual grant for the component
described. For GNU licenses, preserve the distinction between `-only` and
`-or-later` in the project's notice.

| Family | Example SPDX identifiers and license texts |
| --- | --- |
| Permissive | [ISC](https://opensource.org/license/isc), [MIT](https://opensource.org/license/mit), [BSD-2-Clause](https://opensource.org/license/bsd-2-clause), [BSD-3-Clause](https://opensource.org/license/bsd-3-clause), [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0), [Zlib](https://opensource.org/license/zlib) |
| Weak copyleft | [MPL-2.0](https://www.mozilla.org/en-US/MPL/2.0/), [LGPL-2.1-only](https://opensource.org/license/lgpl-2-1), [LGPL-3.0-only](https://opensource.org/license/lgpl-3-0), [EPL-2.0](https://www.eclipse.org/legal/epl-2.0/) |
| Strong copyleft | [GPL-2.0-only](https://opensource.org/license/gpl-2-0), [GPL-3.0-only](https://opensource.org/license/gpl-3-0) |
| Network copyleft | [AGPL-3.0-only](https://opensource.org/license/agpl-v3) |

ISC qualifies without an exception. It permits commercial use and
modification and requires copies to retain the copyright and permission
notices. A project may also sell proprietary products. Describe only what
the qualifying open-source component provides.

Publicly readable code alone is insufficient. If the applicable terms are
unclear, follow the [license review procedure](docs/MAINTENANCE.md#verify-software-licensing)
before deciding. The separate provision for standards and specifications
covers the specification itself, not an unlicensed implementation.

## Assessing evidence

Describe capabilities available in the linked project today. Identify the
version and scope of supporting evidence. A reported fixture replay supports
the behavior exercised by that fixture. It cannot establish production adoption,
general security or certification. Inclusion is not an endorsement.

## Categorization Rules

- **One project, one category.** List the project in its primary
  function category. Avoid listing the same project in multiple
  sections.
- **Cross-cutting projects** go in whichever category best describes
  their primary purpose.
- **Alphabetical ordering** is case-insensitive by displayed project name
  within each category. Position does not represent rank or endorsement.
- **Standards and specifications** may receive narrowly documented exceptions
  in `.github/repo-exceptions.json`. Repository-name keywords are not evidence
  of standards status or foundation affiliation. Standards published on a
  website rather than a code host (for example W3C or EIP documents) surface as
  external-link advisories; after a maintainer review, those known flags can be
  recorded in `.github/advisory-baseline.json`.
- **Exceptions are evidence records, not automatic acceptance.** Each one must
  name the repository, the exact checks waived, the reason, and a review date.

## Exclusion Criteria

Projects are excluded if they:

- Do not relate to agent identity, trust, governance, or security
- Are tutorials, samples, hackathon demos, or workshop materials, unless the
  artifact is the canonical implementation of an included specification
- Have no public source repository on a recognized code host, or be software
  without an OSI-approved license (landing pages and documentation sites alone
  do not qualify unless the entry is a standard or specification)
- Are purely commercial products without an open-source component
- Are duplicates of another listed project with the same scope

## Ongoing Review

See the [review index](docs/reviews/README.md) for dated findings and
subsequent decisions. Inclusion is not permanent.
Remove or update an entry when current evidence
shows that it no longer meets these criteria, its destination has become
unsafe, or a repository has moved. Contested removals should cite evidence and,
unless the destination is clearly unsafe or gone, allow the affected maintainer
a reasonable opportunity to respond.

Changes to the category taxonomy require prior issue discussion and maintainer
approval. A new category should describe a distinct reader need and contain at
least three qualifying entries.

## What This List Is Not

This is not a general catalog of "AI agent tools" or "agent
frameworks." It is specifically focused on the **trust and identity
infrastructure** layer: how agents prove who they are, how they are
governed, how they are verified, and how they build and maintain
trust.
