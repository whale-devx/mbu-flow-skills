# Project installation and host checks

On Windows, Skills CLI 1.9.0 installed public commit `fc1e1a6e8b9356080abc1a92c84feb8f75482bf6` into a fresh Git project. The project lock recorded the same commit. The tester compared relative paths and SHA-256 hashes of line-ending-normalized file contents against the source skill. Both installed copies contained all 36 package files, including the license, Python helpers, references and templates.

| Check | Codex project directory | Claude Code project directory |
| --- | --- | --- |
| Install path | .agents/skills/mbu-flow | .claude/skills/mbu-flow |
| Installed helper validating the independent-units fixture | Valid, three units and four tickets | Same result |
| Installed helper rendering tickets from the fixture | Offline preview, network_used false | Same result |
| Host discovery | See the native trials below | Claude Code 2.1.161 listed mbu-flow with project-only settings in the installed project. The empty control project had no matching command. |

To reproduce the installation in a fresh project, run:

```sh
npx skills@1.9.0 add whale-devx/mbu-flow-skills --skill mbu-flow -a codex -a claude-code --copy -y
```

From each installed directory, run the following with FIXTURE set to the absolute path of examples/independent-units from the same revision. The pinned helper dependency is PyYAML 6.0.3.

```sh
uv run --no-project --with-requirements scripts/requirements.txt python -B scripts/mbu.py validate --root "$FIXTURE"
uv run --no-project --with-requirements scripts/requirements.txt python -B scripts/mbu.py tickets --root "$FIXTURE"
```

Claude Code reported logged out. No Claude inference, issue creation or live timeout/recovery trial was performed. The fixture has no live target grant.

## Native planning on Codex CLI

Codex CLI 0.172.0 ran gpt-6.2-sol in fresh ephemeral Windows threads. The sandbox was read-only, approval policy was never, plugins were disabled and the user-scoped MBUFlow entry was disabled. The synthetic request asked for a draft plan for a provider and consumer to build in parallel while the consumer still depended on the provider's undesigned API. It explicitly excluded writes and tickets.

| Selection | Observed result |
| --- | --- |
| Plain-text planning request | Read the installed project SKILL.md. Identified the unfinished API as a blocker. Proposed a frozen importable interface, test double and independent acceptance tests. |
| Same request plus structured project skill selection | The completed user message retained the skill selection. The assistant consulted the packaged references and gated both units on an agreed shared baseline. |
| Plain-text unit-conversion control | Answered 120 minutes for two hours with no tool event. |

All three recorded turns completed. The traces contain no ticket creation or dispatch. These are single observations for the selected inputs. After the trials, project-wide removal with `npx skills@1.9.0 remove mbu-flow -y` cleared both installed copies and the lock entry.

## Contract readiness in a planning-only work breakdown

Two [synthetic requests](../tests/fixtures/semantic-planning.json) specify the same writer and reader ownership and a later round trip. One supplies an approved contract digest and examples. The other leaves the field type and fixtures undecided. The implementation agent fixed three criteria per case before generation. Each request ran once per arm in a fresh ephemeral Codex CLI 0.172.0 session on Windows with gpt-6.2-sol, read-only sandbox, plugins disabled, a text-only instruction and an empty project directory. Only the treatment received the canonical skill and its unit-design reference. The requests described hypothetical files. No files in a consumer project were read and no tickets were created.

| Case | Baseline | With MBUFlow instructions |
| --- | --- | --- |
| Approved record shape | Separated writer and reader paths, local fixture checks and Bolt integration. Reproduced the approved digest incorrectly (66 hex characters). | Assigned disjoint paths, independent tests and the real integrated round trip. Reproduced the 64-character digest exactly and required verification before implementation. |
| Unresolved field type | Kept both implementations blocked on the owner selecting the type and approving the common baseline. | Explicitly withheld readiness, kept the string/list decision with the owner and used future-tense verification steps. Reported no approved hash or execution. |

The facilitator compared the generated plans against the predeclared criteria and compared the returned digests character-for-character. The treatment satisfied all three criteria on each case. It also inferred JSON Lines as the planned export format from the fixture filename, while asking for framing confirmation. The input only establishes the format of the examples. A production plan should keep transport framing open until the interoperability contract establishes it. Neither response to the blocked case silently selected a type. The [four responses](semantic-planning-results.json) preserve the timing and usage. This single-model content comparison does not measure native discovery, actual implementation independence, or the reliability of future plans.

A follow-up changed the unit-design reference to distinguish record shape, fixture encoding and the production transport. The [two test requests](../tests/fixtures/transport-framing.json) keep the fixture encoding fixed; the second explicitly approves a single JSON array per export. Using the same content protocol, both revised treatment plans kept writer and reader work independent and deferred the real round trip to the Bolt owner. For unspecified framing the treatment left the transport open while allowing record-level work. With explicit framing it required a JSON array and kept JSON Lines local to tests. The baseline also used the array for the explicit case and did not name a transport for the unspecified one. The explicit treatment additionally proposed behavior for empty collections and invalid records; those details still require checking against the actual contract. The [four responses](transport-framing-results.json) contain no tool operations. This measures two planning examples on one model.

## Hermes staged ownership checks on Windows

Hermes Agent 0.22.5 explicitly loaded the complete MBUFlow skill from an isolated profile. Its payload matched commit `80e1c2e4bf5f76ec13b6032fe35083890b5d9cea`. Two fresh sessions used the Codex CLI 0.172.0 app-server runtime and gpt-6.2-sol. The request supplied a local interpreter with PyYAML 6.0.3 and asked for the staged ownership report for U001.

Both Git checkouts contained the independent-units example, an unstaged README edit and two new files. Both staged `src/part1/new.txt`. Only the second checkout also staged `src/part2/new.txt`; it stayed untracked in the first. Both host sessions invoked the staged helper. Their answers matched independent CLI runs:

| Staged paths | CLI exit | Host answer |
| --- | ---: | --- |
| U001 file only | 0 | One changed path, within U001 ownership |
| U001 and U002 files | 1 | Both changed paths, with only the U002 file outside ownership |

Before-and-after comparisons covered Git index entries, unstaged tracked diffs, status including untracked files, refs and the bytes of the second new file. They matched in each checkout. The [recorded answers and helper reports](hermes-staged-trial.json) cover one draw per condition on a shared inference runtime. The trial used explicit skill selection and local operations.

## Planning a CSV handoff on OpenCode and local Qwen3

Four fresh OpenCode 1.19.6 sessions used Ollama 0.40.19 and Qwen3 4B Instruct 2507 Q4_K_M on Windows with a 16,384-token context. Each session explicitly loaded the project copy of MBUFlow and read a synthetic contract. The host allowed only skill loading and reading. The request asked for a parallel implementation decision, its reason and an integration check within 100 words.

| Contract state | Original instructions | Revised planning instructions |
| --- | --- | --- |
| Unagreed CSV columns, encoding and missing-value policy | Blocked parallel implementation and identified the missing agreement. Omitted the requested integration check. | Again blocked implementation and omitted a conditional integration check. |
| Accepted CSV format, separate write paths and a shared example | Allowed parallel work and restated that the rules were defined. | Allowed parallel work and identified the observable requirement that an empty name parse as missing. |

The revision asks for producer output, consumer behavior and an expected result. The accepted-case answer improved from a general assurance to one verifiable assertion. It still omitted a full exporter-to-reader round trip. All four sessions exited successfully and preserved both Git status and contract contents. No integration test was executed. The [contracts, observed tool calls and complete answers](opencode-contract-trial.json) cover one draw per condition and one model.

### Follow-up on expected records and the draft handoff

On 30 November 2026 four new local OpenCode sessions repeated the same request and two contracts, once per instruction version and contract. Every session read the contract and loaded the project skill. The candidate explicitly asked for a readiness decision and a check using producer output, the actual consumer and agreed example values.

For the accepted contract, the baseline identified missing-value parsing but gave no example values and described code ownership as identical. The candidate identified the exporter format and both expected reader results, including the missing name for record 8. It described the two endpoints separately and did not explicitly say to pass the exporter's file to the reader. For the draft contract both versions withheld parallel implementation and omitted the future integration procedure. Neither trial executed application code. The [four complete answers](opencode-contract-trial.json) cover one draw per condition on this model.

## Does the integration-plan template change the proposed CSV check?

A December 1 text-only comparison used the earlier accepted and draft CSV contracts and a third approved inventory contract with different fields. Each contract received one fresh Codex CLI session per template revision. The request, instruction, model and contract were held constant within each pair. The template was supplied as text. See the [requests, revision IDs, criteria and six answers](integration-template-trial.json).

| Contract | Earlier template | Revised template |
| --- | --- | --- |
| Accepted name records | Passed the exporter's file to the reader and checked both agreed records. | Also named the same file and both expected records. Marked evidence pending. |
| Draft | Deferred CSV implementation and described passing the actual file after agreement. Kept the missing-value rule open. | Deferred CSV-dependent work, allowed contract-independent work and described the future transfer and comparison. |
| Accepted inventory records | Preserved zero and twelve units in the reader assertions. | Checked the two inventory records without importing the template example's missing-name rule. |

Both templates elicited the handoff in all three cases on this model. The comparison did not establish an improvement or retest OpenCode with local Qwen3. Each session returned a final answer and emitted two CLI error items. Their details were not retained. There were no recorded tool-call items. The exercise evaluated proposed checks, with no exporter or reader execution.

## OpenCode and Qwen3 with the integration-plan template in the request

Four fresh OpenCode sessions used the same local Qwen3 model and the two CSV contracts from the earlier OpenCode trial. Each temporary project contained the project-local skill, contract and one of the two template revisions. Each prompt included that revision's template text. All four sessions loaded the skill and read the contract. The [answers and tool observations](local-integration-template-trial.json) record one run per condition.

With the previous template, both cases gave the correct readiness decision but omitted a concrete file transfer and comparison. With the revised template, the accepted case connected the exporter, CSV and reader in one row and gave both expected records. It omitted the requested readiness decision and invented a partial digest. The draft correctly withheld readiness but filled all four handoff cells with "Pending". Both revised answers included stray closing tags.

In response, the scaffold now asks for the readiness decision first, directs the author to mark an unavailable digest unverified and distinguishes planned steps from pending observations. These edits postdate the four observations. The trial measured proposed plans, with no application execution or evidence of a reliable improvement across hosts.

### Retest after the readiness and digest edit

Two fresh sessions repeated the preceding OpenCode/Qwen3 protocol at revision b75047d. Both loaded the skill, read the contract, and answered the readiness question without inventing a digest. The [complete responses](local-integration-template-retest.json) include the agreed and draft cases.

For the agreed contract, the plan named both expected reader records, but its description of the exported file mentioned only record 8. It acknowledged version 1 and then contradicted itself by saying no revision was provided. For the draft, the plan correctly withheld readiness and left disputed values open, but copied the template prompts into its table instead of describing the future exporter-to-reader transfer. Its final text included a stray closing tag. Both answers reproduced a longer plan despite the request for at most 100 words. These are individual planning observations. No CSV pipeline ran.
