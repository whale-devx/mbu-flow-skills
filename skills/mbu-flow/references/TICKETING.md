# Autonomous ticket creation

## Authority

An operator must approve `.mbu-flow/policy.yaml`, set `autonomy.enabled: true` and allowlist
exact repositories. `--apply` is explicit execution within that grant, not a per-ticket
approval prompt. Never self-enable a policy or widen scope. A GitHub fine-grained token
needs issue read/write access for the allowlisted repository, not repository administration.
Supply it through `MBUFLOW_GITHUB_TOKEN`; never save it to documents, YAML or logs.

For an existing GitHub CLI login, add `--auth gh` to `tickets --check` or
`tickets --apply`. The helper uses the active github.com credential in memory.
Offline previews never access credentials.

The alpha supports GitHub.com list/create only. It does not update, close, assign, label,
link sub-issues, change Projects fields, transition Jira, merge or deploy. Unknown schema
fields/providers are rejected instead of being silently ignored. MCP-enabled agents can
follow the same procedure, but direct connector calls do not inherit the helper's journal
or enforcement automatically. Do not bypass a failed helper using a connector.

## Procedure

Validate the entire plan and policy. `tickets` without flags renders an offline preview.
`--check` reads GitHub without writing; `--apply` scans open and closed issues, ignores PRs,
resolves exact identity markers and creates only missing, unambiguous items. Matches with
changed human content or duplicate markers halt the batch before new writes. Closed matches
are reused without reopening. Same-title unmarked tickets require manual review.

Identity is derived from repository + project + intent + unit + ticket key, not title.
Exact markers and same-title checks are NOT semantic duplicate detection. Review similar
existing issues during planning. Each local intent has a cumulative ticket quota.

## Review similar issues before creating tickets

From the target repository, save an issue list in an existing ignored directory and run the offline comparison:

```sh
gh issue list --state all --limit 500 --json number,title,state,url > .mbu-flow/local/issues.json
python <skill>/scripts/mbu.py tickets --root . --review-titles .mbu-flow/local/issues.json
```

Title comparison retains marks attached to letters and digits, including Thai tone marks. It compares whole runs of text and does not perform dictionary-based word segmentation.

Each planned ticket shows up to five open or closed issues with overlapping title words. Results include the shared words and a link for review. Ranking uses shared words divided by the union of words, after Unicode normalization, case folding and removal of a leading numeric Unit label. Equal scores use ascending issue number. Review the issue body and acceptance criteria before deciding whether the scope is already covered.

The report covers only the supplied rows. An export limit, different terminology or languages without explicit word boundaries can hide related issues. An empty candidate list is not evidence that a ticket is new. This command reads no credential and makes no reuse or creation decision.

## Journal, retries and concurrency

`.mbu-flow/local/tickets.sqlite3` records identity, payload fingerprint, outcome and minimal
audit events; no token or full issue body is stored. `tickets.lock` permits one local writer.
An operation is persisted before POST. Lost responses are reconciled from remote markers.
A pending operation absent remotely is **uncertain**, not safe to repeat automatically.

Use one authoritative writer/root per repository. Different clones, worktrees and machines
do not share the local lock or quota. Distributed exactly-once delivery is not promised.
There are no automatic POST retries; API rate-limit/permission failures stop the run.
Mutating requests are paced. Issue scans cap at 100 pages and fail closed if incomplete.

After a process crash, verify the writer is stopped before removing a stale lock. Preserve
the SQLite file. Inspect remote issues and audit events; resolve ambiguous/pending records
with an operator, not by deleting state and retrying. A fresh clone loses local protection.

## Locate tickets on a project board

Export visible items from the intended board with GitHub CLI. Choose a limit sufficient for the board and keep the JSON in a local, ignored file under the project root. Project exports can include bodies from other repositories.

```sh
gh project item-list 12 --owner example --limit 500 --format json > .mbu-flow/local/project-items.json
python <skill>/scripts/mbu.py project-items --root . --snapshot .mbu-flow/local/project-items.json
```

Create the local directory first if needed. The offline command validates the plan and policy, checks the item count and matches issue-body markers within the plan repository. Each match contains the issue number and project item ID. If the export includes a status label, the match also contains `project_status` with that exact board label. An absent or null field leaves the label unknown. Issue open/closed state is a separate field. Multiple rows for the same issue in the plan repository invalidate the snapshot. A null match means the supplied export had no visible matching marker. Verify the chosen board, export date and account visibility before using the report. It neither checks issue content drift nor grants permission to create tickets or change board fields. [GitHub CLI item-list](https://cli.github.com/manual/gh_project_item-list) and [v2.92.0 export fixtures](https://github.com/cli/cli/blob/v2.92.0/pkg/cmd/project/item-list/item_list_test.go).
