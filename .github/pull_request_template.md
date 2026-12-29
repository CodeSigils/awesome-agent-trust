<!-- Keep the applicable section. For a listing, include its checklist.
For tooling, documentation or policy work, keep Maintenance instead.
Never include secrets or sensitive personal reports. -->

## Maintenance

- What changes and why:
- Affected behavior, risks and rollback if applicable:
- Checks run, results and any checks skipped:
- Guidance or tests updated, if applicable:

## Project

- Repository or specification:
- Proposed category:

## Why it belongs

Describe the project's concrete role in agent identity, trust, governance,
authorization, verification, or security. Avoid marketing claims.

## Quality evidence

Provide links or concise evidence for licensing, maintenance, adoption,
independent verification, governance, or a recognized standards process.
Explain any requested exception explicitly.

For software, identify the component that implements the listed feature
and link its license at a release or commit if available. Mention any
required hosted service or uncertainty. For a standard, link the specification
and implementation terms instead.

If you wish, tell us how you are connected to the project and whether you used
AI assistance. Independent submissions are welcome. If citing a test or
reproduction, link the result and say which version and behavior it covers.

## Checklist

For listing changes only. Mark unrelated items as inapplicable when removing an entry.

- [ ] This pull request adds or changes one project.
- [ ] I read `CRITERIA.md` and `contributing.md`.
- [ ] I checked the list for duplicates.
- [ ] The description uses `- [Name](URL) - Description.` format.
- [ ] The entry is alphabetized by displayed name within its category.
- [ ] The description states factual utility rather than copying marketing.
- [ ] The project is not a tutorial, sample, hackathon demo, workshop, or
      closed commercial product.
- [ ] I explained any requested exception and included useful advisory context where available.
- [ ] I did not edit the maintainer-owned advisory baseline or exception
      registry unless a maintainer requested it.
- [ ] `npm ci`, `npm run lint`, `npm test`,
      `python3 .github/scripts/check-markdown-links.py`, and
      `python3 .github/scripts/validate-repos.py --pr-base <base-sha>` pass
      locally. If a check could not run, leave this unchecked and explain why.
