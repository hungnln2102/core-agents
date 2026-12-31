"""Local CI/CD Mirror and pre-push gate for Core Agents.

Single source of truth executed locally, in Git pre-push hooks, and in GitHub Actions.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import shutil
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github/workflows/validate.yml"
HOOK_MARKER = "# Managed by scripts/ci.py"
PRE_PUSH_HOOK = f"""#!/bin/sh
{HOOK_MARKER}
set -e

if python3 --version >/dev/null 2>&1; then
  exec python3 scripts/ci.py run
elif python --version >/dev/null 2>&1; then
  exec python scripts/ci.py run
elif py -3 --version >/dev/null 2>&1; then
  exec py -3 scripts/ci.py run
else
  echo "[CI GATE] Python 3 is required to run pre-push checks." >&2
  exit 1
fi
"""


@dataclass(frozen=True)
class GateResult:
    name: str
    passed: bool
    detail: str = ""


def run_command(command: list[str], cwd: Path = ROOT) -> GateResult:
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    output = "\n".join(part.strip() for part in (result.stdout, result.stderr) if part.strip())
    return GateResult(name=" ".join(command), passed=result.returncode == 0, detail=output)


def check_workflow_parity(workflow_path: Path = WORKFLOW_PATH) -> GateResult:
    name = "CI workflow parity"
    if not workflow_path.exists():
        return GateResult(name=name, passed=False, detail=f"Missing workflow: {workflow_path}")
    content = workflow_path.read_text(encoding="utf-8")
    if "python scripts/ci.py" not in content:
        return GateResult(
            name=name,
            passed=False,
            detail="Workflow must invoke 'python scripts/ci.py' to maintain local/remote CI parity.",
        )
    return GateResult(name=name, passed=True, detail="Workflow delegates to scripts/ci.py.")


def check_git_diff(root: Path = ROOT) -> GateResult:
    name = "Git diff hygiene"
    if not (root / ".git").exists() or shutil.which("git") is None:
        return GateResult(name=name, passed=True, detail="Skipped (no .git directory or git binary).")
    for args in (["git", "diff", "--check"], ["git", "diff", "--cached", "--check"]):
        res = run_command(args, cwd=root)
        if not res.passed:
            return GateResult(name=name, passed=False, detail=res.detail or f"{' '.join(args)} failed")
    return GateResult(name=name, passed=True, detail="No whitespace errors or conflict markers.")


def run_pipeline(root: Path = ROOT, python_exe: str = sys.executable) -> list[GateResult]:
    gates: list[GateResult] = [
        GateResult(
            name="Agent constitutions & manifests",
            passed=(r := run_command([python_exe, str(root / "scripts/agents.py"), "check"], cwd=root)).passed,
            detail=r.detail,
        ),
        GateResult(
            name="Unit test suite",
            passed=(r := run_command([python_exe, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=root)).passed,
            detail=r.detail,
        ),
        check_git_diff(root),
        check_workflow_parity(root / ".github/workflows/validate.yml"),
    ]
    return gates


def install_hook(git_dir: Path | None = None) -> Path:
    resolved_git_dir = git_dir or (ROOT / ".git")
    if resolved_git_dir.is_file():
        pointer = resolved_git_dir.read_text(encoding="utf-8").strip()
        if pointer.startswith("gitdir:"):
            resolved_git_dir = (resolved_git_dir.parent / pointer.split(":", 1)[1].strip()).resolve()
    if not resolved_git_dir.is_dir():
        raise ValueError(f"Git directory not found: {resolved_git_dir}")
    hooks_dir = resolved_git_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_path = hooks_dir / "pre-push"
    if hook_path.exists():
        existing = hook_path.read_text(encoding="utf-8")
        if HOOK_MARKER not in existing:
            raise ValueError(f"Existing unmanaged pre-push hook: {hook_path}")
    hook_path.write_bytes(PRE_PUSH_HOOK.encode("utf-8"))
    try:
        mode = hook_path.stat().st_mode
        hook_path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    except OSError:
        pass
    return hook_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("run", help="Run all CI gates locally (default)")
    hook_parser = subparsers.add_parser("install-hook", help="Install managed Git pre-push hook")
    hook_parser.add_argument("--git-dir", type=Path, help="Override .git directory path")
    args = parser.parse_args(argv)

    if args.command == "install-hook":
        try:
            hook_path = install_hook(args.git_dir)
            print(f"Installed managed pre-push hook: {hook_path}")
            return 0
        except (OSError, ValueError) as error:
            print(error, file=sys.stderr)
            return 1

    results = run_pipeline()
    failed = [gate for gate in results if not gate.passed]
    for gate in results:
        status = "PASS" if gate.passed else "FAIL"
        print(f"[{status}] {gate.name}")
        if gate.detail and not gate.passed:
            print(gate.detail, file=sys.stderr)
    if failed:
        print(f"CI failed: {len(failed)} of {len(results)} gate(s) failed.", file=sys.stderr)
        return 1
    print(f"CI passed: {len(results)}/{len(results)} gates green.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
