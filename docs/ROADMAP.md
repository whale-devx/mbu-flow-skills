# MBUFlow roadmap and truthful capability status

The phases below preserve the user-supplied Blueprint. Completing one phase does not imply
all later capabilities exist. Work is grouped into independent units only after interfaces
are baselined; roadmap rows are not falsely advertised as immediately parallel tasks.

| Phase | Target | Current state |
| --- | --- | --- |
| MVP | Portable skill, adaptive PRD/design, independent unit planning, autonomous GitHub ticket creation | Alpha implementation; helper tests are offline; live acceptance remains separate |
| V1 | Executable contract validation, ownership enforcement against diffs, Projects V2, semantic duplicate review, richer retrieval | Committed-diff path checks, static plan validation, offline Projects V2 item matching with exported status, title-overlap review preserving Unicode combining marks, exact dedup and lexical search implemented; remainder planned |
| V2 | Durable runtime, parallel agent dispatch, worktrees, PR/CI synchronization, distributed recovery | Planned |
| V3 | Jira, conflict-aware bidirectional sync, Obsidian Bases/Canvas, change impact analysis | Planned |
| V4 | More tracker/harness adapters, governance, observability, production hardening | Planned |

## Next acceptance work

V1 knowledge retrieval can now return a [numbered source passage](../skills/mbu-flow/references/KNOWLEDGE.md)
around a lexical match for citation in plans. Use `search --document` to retrieve a passage from a particular project README or another named Markdown source.

The [Windows project installation and host checks](HOST-TESTS.md) cover the public package, both helper copies and project discovery. Extend the live host matrix and run a controlled
live GitHub create/repeat/timeout scenario in a disposable repository with explicit authority.
The [independence cases](../tests/fixtures/independence.json) exercise declared dependencies,
write overlap and spec/fixture ownership through the CLI and compare project files before and after.
The [record example](../examples/independent-units/README.md) exercises a frozen executable
contract with a provider, consumer and archive in isolation. Two integration checks exercise their real JSON Lines handoff and a corrupted record. The original archive fixture missed a field-dropping mutation; the revised isolated round-trip check catches it. Each unit's preview now carries its specific checked behavior. A [two-case semantic planning trial](HOST-TESTS.md#contract-readiness-in-a-planning-only-work-breakdown) checks parallel readiness against approved and unresolved contracts. A follow-up tests unspecified framing and an explicit array transport with the same JSON Lines fixtures. The [local OpenCode trial](HOST-TESTS.md#planning-a-csv-handoff-on-opencode-and-local-qwen3) checks a CSV handoff on a separate inference runtime. A [paired follow-up](HOST-TESTS.md#follow-up-on-expected-records-and-the-draft-handoff) elicited both expected reader records for the accepted contract. A [template retest](HOST-TESTS.md#retest-after-the-readiness-and-digest-edit) produced both readiness decisions without fabricated digests. The accepted plan omitted a producer record, and the draft still lacked a concrete future transfer.

## Future independent boundaries

After freezing adapter interfaces, Projects and Jira adapters can own separate modules and
fake contract fixtures. Documentation/knowledge retrieval can own separate paths. Runtime
work must not be claimed independent of an unfinished shared contract or state store.
Consolidate inseparable changes rather than inventing empty dependency lists.

## Product guardrails

Do not add empty runtime packages, claim every provider is supported, or advertise an
end-to-end autonomous production workflow before corresponding live tests exist. Preserve
planning-only and offline modes throughout. Keep code execution, ticket creation, protected
branch merging and production deployment as separate capabilities and grants.
