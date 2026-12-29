# Listing reviews

Use this directory to find past assessments and track what happened next.
A review records evidence as of its date. Check the [current list](../../README.md),
[criteria](../../CRITERIA.md) and follow-ups before relying on an old finding.

## Review index

| Date | Scope | Status and next step |
| --- | --- | --- |
| [2026-12-29](2026-12-29-advisory-review.md) | 73 active signals across 57 repositories and four standards, plus one unlisted record | Open. Two standards descriptions corrected. Review the [remaining proposals](2026-12-29-advisory-review.md#proposed-actions) before reconciling the baseline. |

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
   that a project lacks permission to reuse the software.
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
  [community review conventions](../MAINTENANCE.md#give-a-decision-in-the-pr-conversation).
- Give maintainers a reasonable opportunity to respond before a contested
  removal. Apply the [removal procedure](../../contributing.md#removing-or-replacing-an-entry)
  for exceptions. Silence alone does not confirm a finding.
- Track each follow-up below with the review date, project, date of action,
  status, decision and evidence link. Use **open**, **awaiting response**,
  **resolved** or **superseded**. Record a decision to retain an entry too.
  Verify merged changes on `main` before marking them resolved.
- Keep the dated assessment intact. For new evidence or a mistake, link
  a dated correction or subsequent review here and add a pointer from the
  original. Explain what changed. Correct the original public thread when
  authorized. Update the index when the review closes.

### Follow-up log

The following decisions address [standards entries in the December review](2026-12-29-advisory-review.md#four-external-standards-entries).

| Action date | Entry | Status | Decision and evidence |
| --- | --- | --- | --- |
| 2026-12-29 | W3C Decentralized Identifiers | Resolved | [PR #107](https://github.com/CodeSigils/awesome-agent-trust/pull/107) [updated the listing](https://github.com/CodeSigils/awesome-agent-trust/commit/35236c07307d6347389fb0be8cbc5171488baf36) to distinguish the subject from the controller under [DID Core B.9.2](https://www.w3.org/TR/did-core/#set-2-the-did-subject-is-not-the-did-controller). |
| 2026-12-29 | ERC-8004 Registry | Resolved | [PR #108](https://github.com/CodeSigils/awesome-agent-trust/pull/108) [updated the listing](https://github.com/CodeSigils/awesome-agent-trust/commit/d4898c2c72ced63e5b77c31cefe7ac5a48697ed4) to identify the [draft](https://eips.ethereum.org/EIPS/eip-8004) and its three registries. |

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

Link to the follow-up log, next review and any dated corrections.
```
