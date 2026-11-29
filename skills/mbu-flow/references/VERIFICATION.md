# Verification and delivery gates

Before ticket creation: review requirement coverage, exact repository allowlist, contract
baseline, independence rationale, ownership and required test doubles. Readiness is not proof.

Before accepting a unit: run its actual independent build, unit and contract tests. Capture
command, environment, commit, exit code and useful output. Inspect changed paths against
ownership. The alpha helper records test commands but deliberately does not execute them.

Before accepting a Bolt: integrate real implementations and run contract, integration/e2e,
CI and risk-appropriate security/performance checks. Mocks passing independently is insufficient.
Keep PRs reviewable and do not merge protected branches or deploy without separate authorization.

When a test fails, report the failure, bounded remediation and affected unit. Do not invent a
pass, modify acceptance criteria merely to pass, or change a frozen contract behind other agents.
A stopped unit must not erase already verified work from other units.

Provider support has separate dimensions: skill discovery, context loading, file access,
tool permissions, subagents, worktree isolation and execution recovery. Record what was tested
per harness. Plain Markdown portability is not proof of full autonomous provider compatibility.

## Check committed changes

Run `check-changes` from a checkout containing the reviewed plan and policy.
The helper validates them, resolves the two local commits, requires the base
to be an ancestor of the head, and compares their endpoint trees. A moved
file counts as a deletion and an addition. Names match literally and
case-sensitively at path-component boundaries. An empty diff is in scope.

In commit mode only committed paths appear. Staged, unstaged, untracked and intermediate
changes later reverted are outside this check. An in-scope result says nothing
about file contents, ownership approval, semantic independence or test success.
Use a trusted plan when reviewing contributions. The command uses local Git objects and leaves the current branch and files untouched.

## Check staged changes before committing

Run `check-changes --root <project> --unit U001 --staged` to compare the Git index with HEAD. In a repository awaiting its first commit, Git compares against an empty tree. A copy adds only its destination when the source is unchanged. A rename checks both paths. Unstaged edits and untracked files are excluded. Resolve index conflicts before using this mode. The report identifies its source as `index`; rerun after staging more changes. Both modes use exit 0 for in-scope changes, 1 for out-of-scope paths and 2 for invalid input.
