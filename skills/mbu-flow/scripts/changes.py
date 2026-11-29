"""Read-only comparison of committed or staged Git paths against one validated unit."""
import os
from pathlib import Path
import subprocess

from core import FlowError


def git(root: Path, *args: str) -> bytes:
    try:
        result = subprocess.run(
            ["git", "--no-pager", "-C", str(root), *args], capture_output=True, timeout=60,
            env=dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0",
                     GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL=""),
        )
    except subprocess.TimeoutExpired as exc:
        raise FlowError("Local Git comparison timed out") from exc
    if result.returncode:
        raise FlowError(f"Git {args[0]} failed. Check the project root, commits and local history.")
    return result.stdout


def check_changes(root: Path, plan: dict, unit_id: str, base: str | None, head: str) -> dict:
    unit = next((unit for unit in plan["units"] if unit["id"] == unit_id), None)
    if unit is None:
        raise FlowError("Unknown unit in the validated plan")
    top = os.fsdecode(git(root, "rev-parse", "--show-toplevel").rstrip(b"\r\n"))
    if Path(top).resolve() != root.resolve():
        raise FlowError("Use the owning Git repository root")
    if base is None:
        if git(root, "ls-files", "--unmerged", "-z"):
            raise FlowError("Resolve index conflicts before checking staged ownership")
        comparison = ["--cached"]
        source = {"source": "index"}
    else:
        if not base or not head:
            raise FlowError("Supply nonempty base and head revisions")
        comparison = [git(root, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode("ascii").strip()
                      for ref in (base, head)]
        git(root, "merge-base", "--is-ancestor", *comparison)
        source = {"base": comparison[0], "head": comparison[1]}
    # A rename crosses two ownership boundaries. Inspect both paths as delete/add.
    raw = git(root, "diff", "--no-renames", "--no-ext-diff", "--no-textconv",
              "--ignore-submodules=none", "--name-only", "-z", *comparison, "--")
    changed = [os.fsdecode(name) for name in raw.split(b"\0") if name]
    owned = [path.rstrip("/") for path in unit["owned_paths"]]
    outside = [name for name in changed
               if not any(name == path or name.startswith(path + "/") for path in owned)]
    return {"unit": unit_id, **source,
            "changed_paths": changed, "outside_owned_paths": outside, "within_scope": not outside}
