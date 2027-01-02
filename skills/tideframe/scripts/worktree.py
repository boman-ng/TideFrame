#!/usr/bin/env -S python3 -B -P
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from collections import deque
from fnmatch import fnmatch
from pathlib import Path
from tempfile import TemporaryFile

sys.dont_write_bytecode = True

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
sys.path = [p for p in sys.path if Path(p or ".").resolve() != SCRIPTS_DIR]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from scripts import trace

require = trace.require
EPHEMERAL = ("t3/", "wip/")

DISPOSABLE_DIRS = (
    "scratch",
    "recordings",
    "base-skill",
    "home_*",
    "world_*",
    "sandbox*",
    "tmp*",
    "__pycache__",
)

SUBJECT = re.compile(
    r"^(feat|fix|refactor|docs|test|chore|data|perf|build|ci)"
    r"(\([a-zA-Z0-9_./-]+\))?!?: [\x20-\x7e]+$"
)


def git(repo: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", "-C", repo, *args],
        capture_output=True,
        encoding="utf-8",
        errors="surrogateescape",
        check=check,
    )
    return result.stdout.removesuffix("\n")


def worktrees(repo: Path) -> list[Path]:
    fields = git(repo, "worktree", "list", "--porcelain", "-z").split("\0")
    return [Path(f.removeprefix("worktree ")) for f in fields if f.startswith("worktree ")]


def dirty(path: Path) -> list[str]:
    return [
        line
        for line in git(path, "status", "--porcelain", "--untracked-files=all").splitlines()
        if line
    ]


def require_linked(repo: Path, wt: Path) -> None:
    require(wt.is_dir(), f"Worktree does not exist: {wt}")
    root = Path(git(repo, "rev-parse", "--show-toplevel"))
    require(wt != root and wt in worktrees(repo)[1:], f"Not a separate linked worktree: {wt}")


def check_checkout(repo: Path, wt: Path) -> str:
    require_linked(repo, wt)
    for path in (wt, repo):
        require(not dirty(path), f"Dirty checkout: {path}")
    for state in ("CHERRY_PICK_HEAD", "sequencer", "rebase-merge", "rebase-apply", "MERGE_HEAD"):
        path = git(repo, "rev-parse", "--path-format=absolute", "--git-path", state)
        require(not Path(path).exists(), f"Git operation in progress: {state}")
    return git(wt, "symbolic-ref", "--quiet", "--short", "HEAD", check=False)


def check_files(wt: Path, span: str, owned: list[str]) -> int:
    names = git(wt, "diff", "--name-only", "--no-renames", "-z", span)
    files = names.split("\0")[:-1]
    if owned:
        for name in files:
            allowed = any(
                name == item or name.startswith(item.rstrip("/") + "/") or fnmatch(name, item)
                for item in owned
            )
            require(allowed, f"Outside --owned: {name}")
    return len(files)


def check_subjects(wt: Path, commits: list[str], rewrite: str | None) -> None:
    require(bool(commits), "No non-merge commits to integrate")
    if rewrite is not None:
        require(len(commits) == 1, "--rewrite-message requires a single commit")
    for commit in commits:
        subject = git(wt, "show", "-s", "--format=%s", commit) if rewrite is None else rewrite
        require(bool(SUBJECT.fullmatch(subject)), f"Invalid commit subject: {subject!r}")


def run_gate(repo: Path, command: str, log: Path | None) -> None:
    with log.open("w+b") if log else TemporaryFile() as output:
        result = subprocess.run(
            ["/bin/sh", "-c", command], cwd=repo, stdout=output, stderr=subprocess.STDOUT
        )
        if result.returncode:
            output.seek(0)
            tail = b"".join(deque(output, maxlen=10)).decode(errors="replace")
            message = f"Check failed (exit={result.returncode}):\n{tail}"
            raise ValueError(message)


def land(repo: Path, original: str, commits: list[str], args: argparse.Namespace) -> None:
    try:
        git(repo, "cherry-pick", *commits)
    except subprocess.CalledProcessError:
        git(repo, "cherry-pick", "--abort", check=False)
        if git(repo, "rev-parse", "HEAD") != original:
            git(repo, "reset", "--hard", original)
        raise
    try:
        if args.rewrite_message is not None:
            git(repo, "commit", "--amend", "-m", args.rewrite_message)
        if args.check_cmd is not None:
            run_gate(repo, args.check_cmd, args.log_file)
    except (OSError, ValueError, subprocess.CalledProcessError, KeyboardInterrupt):
        git(repo, "reset", "--hard", original)
        git(repo, "clean", "-fd")
        raise


def integration(
    state: trace.Record,
    args: argparse.Namespace,
    branch: str,
    span: str,
    sha: str,
    failure: str | None = None,
) -> None:
    short = (
        branch.split("/", 1)[1] if branch.startswith(EPHEMERAL) else branch or args.worktree.name
    )
    key = args.node_id
    node: trace.Record = {"id": key}
    if args.role:
        node["role"] = args.role
    defaults = {"role": "Implementer", "title": f"Integrate {short}"}
    if failure is not None:
        node.update(
            status="rolled_back",
            excerpt=failure.encode()[-trace.LIMIT :].decode(errors="ignore"),
            verdict="Slice integration or gate check failed; rolled back.\n"
            "Worktree retained for diagnosis.",
        )
    else:
        counts, paths = trace.diff(state["repo"], span)
        checked = args.check_cmd is not None
        if checked:
            paths.insert(0, f"Gate passed · {args.check_cmd}\n")
        node.update(
            status="done",
            sha=sha,
            level="L4" if checked else "L2",
            excerpt="\n".join(paths),
            **counts,
        )
        node["verdict"] = (
            args.verdict
            or f"Integrated changes across {counts['files']} file(s)."
            + ("\nSlice gate check passed." if checked else "")
        )
        trace.totals(state, sha)
    trace.record(state, node, **defaults)


def integrate(repo: Path, args: argparse.Namespace) -> None:
    require(bool(args.node_id.strip()), "Missing --node-id")
    wt: Path = args.worktree.resolve()
    branch = check_checkout(repo, wt)
    original = git(repo, "rev-parse", "HEAD")
    head = git(wt, "rev-parse", "HEAD")
    base = git(repo, "merge-base", args.base or original, head)
    span = f"{base}..{head}"
    commits = git(wt, "rev-list", "--no-merges", "--reverse", span).splitlines()
    try:
        count = check_files(wt, span, args.owned)
        check_subjects(wt, commits, args.rewrite_message)
        land(repo, original, commits, args)
    except (OSError, ValueError, subprocess.CalledProcessError, KeyboardInterrupt) as error:
        reason = error.stderr if isinstance(error, subprocess.CalledProcessError) else None
        failure = reason or str(error) or type(error).__name__
        trace.hook(
            args.run_dir,
            lambda state: integration(state, args, branch, span, original, failure),
        )
        raise
    new_head = git(repo, "rev-parse", "HEAD")
    trace.hook(args.run_dir, lambda state: integration(state, args, branch, span, new_head))
    require(git(wt, "rev-parse", "HEAD") == head, f"Worktree HEAD changed: {wt}")
    require(not dirty(wt), f"Worktree changed: {wt}")
    removed = remove_checkout(repo, wt, branch)
    sys.stdout.write(
        f"INTEGRATED: {new_head} ({len(commits)} commits, {count} files) | GC: removed {removed}\n"
    )


def remove_checkout(repo: Path, wt: Path, branch: str) -> str:
    git(repo, "worktree", "remove", "--force", str(wt))
    removed = str(wt)
    if branch and branch != "main" and git(repo, "branch", "--list", branch):
        git(repo, "branch", "-D", "--", branch)
        removed += f" & {branch}"
    git(repo, "worktree", "prune")
    return removed


def discard(repo: Path, worktree: Path) -> None:
    wt = worktree.resolve()
    require_linked(repo, wt)
    branch = git(wt, "symbolic-ref", "--quiet", "--short", "HEAD", check=False)
    removed = remove_checkout(repo, wt, branch if branch.startswith(EPHEMERAL) else "")
    sys.stdout.write(f"DISCARDED: {removed}\n")


def sweep_run_dir(run_dir: Path) -> None:
    if not run_dir.is_dir():
        return
    for entry in list(run_dir.iterdir()):
        if entry.is_dir() and any(fnmatch(entry.name, pat) for pat in DISPOSABLE_DIRS):
            shutil.rmtree(entry)


def ancestor_pids() -> set[int]:
    chain: set[int] = set()
    pid = os.getpid()
    while pid > 1 and pid not in chain:
        chain.add(pid)
        try:
            stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
            pid = int(stat.rsplit(")", 1)[1].split()[1])
        except (OSError, IndexError, ValueError):
            break
    return chain


def live_run_dir_procs(run_dir: Path) -> list[str]:
    proc_root = Path("/proc")
    if not proc_root.is_dir():
        return []
    needle = str(run_dir.resolve())
    ignored = ancestor_pids()
    uid = os.getuid()
    found: list[str] = []
    for entry in proc_root.iterdir():
        if not entry.name.isdigit() or int(entry.name) in ignored:
            continue
        try:
            if entry.stat().st_uid != uid:
                continue
            cmdline = (
                (entry / "cmdline")
                .read_bytes()
                .replace(b"\x00", b" ")
                .decode("utf-8", "ignore")
                .strip()
            )
            cwd = os.readlink(entry / "cwd") if (entry / "cwd").exists() else ""
        except OSError:
            continue
        if needle in cmdline or needle in cwd:
            found.append(f"process: pid={entry.name} cmd={cmdline[:120]}")
    return found


def clean(repo: Path, run_dir: Path | None) -> None:
    trees = worktrees(repo)
    branches = git(
        repo,
        "branch",
        "--list",
        "--format=%(refname:short)",
        *(prefix + "*" for prefix in EPHEMERAL),
    ).splitlines()
    dirty_lines = dirty(repo)
    procs = live_run_dir_procs(run_dir) if run_dir and run_dir.exists() else []
    leaks = [f"worktree: {path}" for path in trees[1:]]
    leaks.extend(f"branch: {name}" for name in branches)
    leaks.extend(f"dirty: {line}" for line in dirty_lines)
    leaks.extend(procs)
    require(not leaks, "LEAKS:\n" + "\n".join(leaks))
    for cache in SKILL_ROOT.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)
    if run_dir:
        sweep_run_dir(run_dir)
    sys.stdout.write("CLEAN: worktrees=1 ephemeral_branches=0 clean_tree=true\n")

    if path := trace.hook(run_dir):
        sys.stdout.write(f"TRACE: {path}\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    pick = commands.add_parser("integrate")
    clean_parser = commands.add_parser("clean")
    drop = commands.add_parser("discard")
    for command in (pick, clean_parser, drop):
        command.add_argument("--repo", type=Path, default=Path.cwd())
    for command in (pick, clean_parser):
        command.add_argument("--run-dir", type=Path, default=trace.default_run_dir())
    for command in (pick, drop):
        command.add_argument("--worktree", type=Path, required=True)
    pick.add_argument("--role")
    pick.add_argument("--base")
    pick.add_argument("--owned", nargs="+", action="extend", default=[])
    pick.add_argument("--rewrite-message")
    pick.add_argument("--check-cmd")
    pick.add_argument("--log-file", type=Path)
    pick.add_argument("--node-id", required=True)
    pick.add_argument("--verdict")
    args = parser.parse_args()
    try:
        if args.command == "integrate":
            integrate(args.repo, args)
        elif args.command == "discard":
            discard(args.repo, args.worktree)
        else:
            clean(args.repo, args.run_dir)
    except subprocess.CalledProcessError as error:
        sys.stderr.write(error.stderr or f"{error}\n")
        return 1
    except (OSError, ValueError) as error:
        sys.stderr.write(f"{error}\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
