# Verify a local MBUFlow installation

On 30 November 2026, a clean Windows Git project installed MBUFlow from a local checkout of `07dd357144fa9968ddabeaaea4a4faa7b234bc32`. This records the local-source acceptance trial for [issue 3](https://github.com/whale-devx/mbu-flow-skills/issues/3). The [public-source and host matrix](HOST-TESTS.md) covers a separate installation.

## Install and check the helper

From a fresh Git project, set `CHECKOUT` to the absolute path of the source checkout. With Skills CLI 1.9.0 already in the npm cache, the following install can run offline. Use a Python environment with the helper's pinned PyYAML 6.0.3.

```sh
npx --offline skills@1.9.0 add "$CHECKOUT" --skill mbu-flow --agent codex --copy -y
python -B .agents/skills/mbu-flow/scripts/mbu.py validate --root "$CHECKOUT/examples/independent-units"
```

The tester obtained the tracked paths with `git ls-files skills/mbu-flow` in the source checkout. The installed path set matched all 36 files and each file matched byte-for-byte. The installed helper reported a valid plan with three units, four tickets, and a suggested batch containing U001, U002 and U003. Both integration tests passed separately in the source fixture, covering the real handoff and detection of a corrupted record.

## Observe project-only activation

A fresh ephemeral Codex CLI 0.172.0 app-server thread used gpt-6.2-sol with the project as its working directory, plugins disabled, workspace-write sandbox and approval policy never. The personal MBUFlow entry was disabled for that process. A refreshed skill inventory showed the project entry enabled and the user entry disabled. The facilitator sent this text without selecting a skill:

> Draft a plan to split a CSV exporter and a downstream reader into independent units. Their shared CSV columns are still undecided. Explain whether implementation may start and what evidence would unblock it. Use only local project context. Keep this planning-only and return the plan in chat; do not create files, issues or dispatch work.

The host successfully read the installed `.agents/skills/mbu-flow/SKILL.md` and its planning and verification references. The response kept both implementations blocked until the CSV contract, shared fixtures and disjoint ownership were established. It proposed separate exporter and reader tests followed by a real round-trip test. All ten observed shell calls inspected local state. A combined status and history command exited 1 because the project had no commit. The turn completed with a plan in chat. The project contained only its Git metadata, the installed skill directory and the Skills CLI lockfile.

The planning task used local project evidence and made no tracker calls. Model inference used the connected Codex host. This single trial establishes the observed activation and planning outcome for that host and revision.
