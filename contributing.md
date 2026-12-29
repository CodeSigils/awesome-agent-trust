# Contributing

Contributions are welcome! This is a community-curated list of projects
concerned with AI agent identity, trust, governance, and security.
Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Guidelines

- **One project per listing pull request is required.** Unrelated additions or cleanup
  should use separate pull requests so each project can be reviewed on its own
  evidence.
- **Format:** `- [Project Name](url) - Description of what it does.`
- **Description** should be one sentence explaining what the project does
  and why it is useful or distinctive for agent trust, identity, or governance.
  Use independently checkable facts rather than copying marketing claims.
- **No star counts** in the description. If a project is notable for its
  adoption, mention it qualitatively.
- **Categories** are organized by function. If a project spans multiple
  categories, list it once under its primary function.
- **Ordering** is alphabetical by displayed project name within each category,
  case-insensitively. Do not use position to imply ranking.
- **No commercial products** unless they have a meaningful open-source
  component or are an open standard.
- **Software entries require public source on a recognized code host and
  an [OSI-approved license](CRITERIA.md#software-licensing).** ISC, MIT,
  Apache-2.0 and copyleft licenses such as AGPL-3.0-only are examples.
  Standards, protocols and specifications may qualify separately when
  their terms permit public review and implementation.
- **Check for duplicates** before submitting.

## Pre-Submission Checklist

For maintenance-only work, use the [Maintenance section](.github/pull_request_template.md#maintenance)
instead of the listing checklist. Explain the change, risks, checks and any
affected guidance. For a listing, identify the component and link its license
at a specific revision if available. Mention any required remote service.
You can ask for help with unclear terms.

Before proposing a listing, confirm each applicable item:

- [ ] The project is relevant to agent identity, trust, governance,
      security, permissions, attestation, or reputation
- [ ] The listed software has public source and an OSI-approved license,
      or the entry qualifies separately as a standard or specification
- [ ] The project is maintained, or the submission explains why an inactive
      specification remains authoritative
- [ ] If the repository has fewer than **5 stars**, the pull request may
      provide supporting evidence such as independent verification, documented
      adoption, foundation governance, or a recognized standards process.
      This is a secondary advisory signal for reviewers, not a requirement,
      and it does not require an exception request
- [ ] The description is a single sentence explaining what the project
      does — not marketing language
- [ ] The entry is in the **correct category** (see CRITERIA.md for
      definitions)
- [ ] The entry is in alphabetical order within that category
- [ ] No duplicate entry exists in the list already
- [ ] `npm ci` completes from the committed lockfile
- [ ] `npm run lint` passes locally
- [ ] `npm test` passes locally
- [ ] `python3 .github/scripts/check-markdown-links.py` passes locally
- [ ] `python3 .github/scripts/validate-repos.py --pr-base <base-sha>` passes locally

Replace `<base-sha>` with the commit your branch started from. For example,
if `upstream/main` tracks this repository and is current, use
`git merge-base HEAD upstream/main` to find that commit. If a check cannot
run, tell us which one and why. Never post credentials or sensitive logs.

## Showing which license applies

Link the license covering the code you describe, especially if GitHub
cannot identify it or the repository contains multiple components. For a
dual-licensed project, point to the open-source option. For an open-core
project, identify which features are available in the public component.
If the package metadata and license file disagree, explain the difference
and link the relevant version so reviewers can check it.

## Quality criteria

Projects must meet the relevance and exclusion rules in `CRITERIA.md`. The
following are positive quality signals, not interchangeable automatic gates:

1. Has a public repository with meaningful activity (GitHub or another
   recognized code host)
2. Is an open standard or specification (W3C, IETF, EIP, etc.)
3. Is a Linux Foundation or similarly governed open-source project
4. Has documented real-world usage or adoption

Star counts are advisory discovery metadata only. They do not determine
eligibility or require an exception: a sub-five-star repository is a
secondary advisory signal for reviewers, not a gate. Contributors may
provide adoption, governance, interoperability, or maintenance evidence —
such as package-registry downloads, an active specification process,
foundation governance, or documented real-world adoption — when useful to
help reviewers assess an entry. The separate advisory baseline only
reduces repeated CI noise; it does not grandfather a project or override
these criteria.

New advisory signals do not automatically reject a submission. Address the
signal in the pull request when useful context exists; the maintainer will
decide whether the project belongs. Do not edit
`.github/advisory-baseline.json` or `.github/repo-exceptions.json` unless a
maintainer explicitly requests that change. Those files record maintainer
review state, not contributor assertions.

See [CRITERIA.md](CRITERIA.md) for the full inclusion requirements,
categorization rules, and quality gates applied by CI.

## CI Checks

Pull requests targeting `main` run three CI jobs:

**awesome-lint** — checks list format compliance:
- Badge presence after the main heading
- List item format (`- [Name](url) - Description`)
- No trailing slashes on URLs
- No duplicate links
- Valid table of contents
- Repository-relative Markdown links resolve

**validate-repos** — checks added or changed entries and newly linked
GitHub repositories on pull requests. Scheduled, main-branch, and default local runs
check every listed GitHub repository. Ordering and configuration are always
checked for the entire list:
- Is public, exists and is not archived (hard failure — blocks merge)
- Missing or unidentified licenses prompt manual review without blocking CI
- Fewer than five stars triggers an advisory only
- Has a meaningful description (soft flag)
- List entry in README includes a description after the link (soft flag)
- Repository pushed to within the last 12 months (advisory soft flag;
  GitHub's `pushed_at` value is a maintenance proxy)
- Link directly to the repository. A GitHub profile or organization URL
  alone triggers manual review because it does not identify a repository.
- Non-GitHub entry links surface as advisory soft flags instead of passing
  silently: a recognized code host (GitLab, Codeberg, sr.ht, Bitbucket) is
  flagged for minimal manual validation, and any other external destination is
  flagged for maintainer review

**secret-scan** — scans pushes to `main` and pull requests targeting `main`
for accidentally committed secrets:
- Runs gitleaks (SHA-pinned action, read-only `contents` scope)
- Fails the check when a secret is detected. Push scans happen after commits
  reach GitHub; exposed credentials must be revoked or rotated. This job is a
  required branch-protection check on `main` (alongside `awesome-lint` and
  `validate-repos`), enforced for administrators as well.

Use Python 3.11 or newer. CI uses Node.js 24. For a
fork with the original repository configured as `upstream`, run the following
from the repository root. Substitute your base remote if it has another name.

```bash
git fetch upstream main
npm ci
npm run lint
npm test
python3 .github/scripts/check-markdown-links.py
python3 .github/scripts/validate-repos.py --pr-base "$(git merge-base HEAD upstream/main)"
```

This checks changes since the common ancestor locally. CI uses the exact PR
base commit and the combined checkout. Omit `--pr-base` for a full scan.

If `npm run lint` reports an invalid Git repository, check the remote and
branch tracking with `git remote -v` and `git branch -vv`. You can
[run lint on an unpublished branch](docs/MAINTENANCE.md#git-workflow-hygiene).

If your change touches the test suite or a measured script, read
[docs/CODE-COVERAGE.md](docs/CODE-COVERAGE.md) first: it records the
research-first rule, the measured coverage baseline, and the official guidance
behind each test-quality decision. Review it together with
[docs/MAINTENANCE.md](docs/MAINTENANCE.md).

## Submission process

1. Fork this repository and create a focused branch.
2. Add one project to the appropriate `README.md` category.
3. Complete the pull request template with relevance and quality evidence.
4. Explain any requested exception and share useful advisory context if
   available. Leave the maintainer-owned baseline and exception registry
   unchanged.
5. Submit the pull request and resolve review conversations. All required CI
   jobs must pass before merge — format checks (awesome-lint), repository
   validation (validate-repos), and secret scanning (secret-scan).

## What to expect during review

You can submit your own project or one you use. Sharing your relationship
to the project or any AI assistance is optional. The same criteria apply
to every entry. Please verify the claims and links you submit.

We check the public source, license, current capabilities, category and
overlap with existing entries. A maintainer may need to approve a fork's
workflow before checks start. Passing CI leaves the editorial review open.

We use **Request changes** for required corrections, **Comment** for
questions or optional suggestions and **Approve** when the entry is ready.
Reply in the PR conversation and push revisions to the same branch. If you
disagree, link the relevant evidence so we can revisit the decision.
You needn't sync just because `main` advanced. We'll explain if a conflict
or a change affecting validation makes an update necessary.

## Reconsidering a decision

Reply in the original thread with the disputed claim, relevant criterion
and evidence that could change the decision. If the thread is locked,
open an issue linking it. A maintainer can reconsider a factual error
or new evidence and link any correction in the original discussion.
If the deciding maintainer has a material personal or financial interest,
follow the [conflict procedure](docs/MAINTENANCE.md#conflicts-and-reconsideration).
Contributor disclosures remain optional.

Keep personal reports out of public discussions. See the
[conduct policy](CODE_OF_CONDUCT.md#enforcement) for conduct concerns and
[security policy](SECURITY.md#reporting-a-vulnerability) for vulnerabilities.

## Reassessment after inclusion

Maintainers periodically reassess listed projects and revisit changes in
ownership, licensing or scope. The [review index](docs/reviews/README.md)
links dated findings and follow-up decisions. A proposed correction or
removal is open for discussion. If a finding affects your project, reply on
the linked issue or PR, or open an issue referencing the review and entry.
A link to a specific release, license file or implementation helps us check
the claim. Use the [reporting guidance above](#reconsidering-a-decision)
for sensitive matters.

## Removing or Replacing an Entry

A removal pull request should identify the exact criterion no longer met and
link to current evidence, such as an archived repository, missing license,
abandonment, changed scope, or a verified successor. Remove only one project
per pull request. When a project moved or was renamed, replace its URL and
description instead of deleting useful history.

Except for an unequivocal deletion, archive, or malicious destination, allow
the project maintainer a reasonable opportunity to clarify the evidence before
merging a contested removal. Inclusion is not permanent; retained entries must
continue to meet `CRITERIA.md`.

## Changing Categories or List Structure

Moving one existing entry to a better-fitting category may be proposed in a
focused pull request. Creating, renaming, merging, or splitting categories is a
maintainer decision because it changes the list's taxonomy. Propose structural
changes in an issue first and explain:

- the reader need the change addresses;
- which existing entries would move;
- why the current categories are insufficient; and
- how the change avoids overlap or duplicate listings.

New categories should contain at least three qualifying entries. Entries remain
alphabetical after any move.

Thanks for contributing!
