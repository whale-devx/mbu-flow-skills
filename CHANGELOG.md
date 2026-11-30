# Changelog

## 0.1.0-alpha.1 — Unreleased

- Report disabled ticket writes or a repository outside the allowlist before retrieving live credentials.

- Search a selected project Markdown document with numbered source passages using `search --document`.

- Distinguish planned handoff steps, readiness and unverified digests in the integration-plan scaffold.
- Scaffold the producer-to-consumer handoff, expected result and pending evidence in integration plans.
- Preserve combining marks, including Thai tone marks, when comparing issue titles.
- Match canonically equivalent Unicode in local knowledge search and preserve physical Markdown lines in excerpts.

- Report the exported board status of matched project issues and reject duplicate issue identities in a board snapshot.
- Review similar open and closed issue titles from a local GitHub CLI export.
- Compare planned ticket markers against a local GitHub Projects V2 item export.
- Ask for both the readiness decision and an integration check with the expected example values.
- Retrieve a numbered source passage from Markdown search results with `search --context-lines`.

- Reject non-finite numbers in the example archive before emitting JSON Lines and cover Unicode line separators in its isolated round-trip test.

- Check staged paths against unit ownership before committing with `check-changes --staged`.
- Distinguish test-fixture encoding from approved production transport in unit plans.
- Close GitHub HTTP error responses immediately and omit the upstream reason from exception tracebacks.
- Check the committed Git paths of a unit against its reviewed ownership declarations.
- Include the repository license in the installable skill directory.
- Introduce MBUFlow / mbu-flow branding and portable skill distribution.
- Add adaptive draft documentation templates and non-overwriting project initialization.
- Add strict YAML policy/plan validation, independent-unit declarations, literal ownership,
  contract digests, local fixture checks and bounded planning batches.
- Add create-only GitHub issue preview/reconciliation with stable multi-ticket identities,
  local journal, cumulative local quota and uncertain-outcome protection.
- Add local lexical Markdown retrieval, offline regression tests and CI definition.
- Resolve equivalent project paths consistently when searching notes on Windows.
- Preserve full product roadmap; no distributed runtime, Jira/Projects sync or production claim.
