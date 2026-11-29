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
