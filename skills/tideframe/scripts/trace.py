#!/usr/bin/env -S python3 -B -P
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable, Generator
from contextlib import contextmanager, nullcontext
from datetime import UTC, datetime
from graphlib import TopologicalSorter
from pathlib import Path
from typing import Any, Never

sys.dont_write_bytecode = True

type Record = dict[str, Any]

TRACKS = ("Phased", "Sweep", "Direct")
FINAL = ("completed", "failed", "escalated")
TERMINAL = ("done", "warning", "failed", "rolled_back", "skipped")
KINDS = ("normal", "causal_fix", "double_loop")
LEVELS = ("L2", "L3", "L4", "L5")
CHOICES = {"status": ("pending", "running", *TERMINAL), "edge_kind": KINDS, "level": LEVELS}
COUNTS = ("wave", "added", "deleted", "files", "p0_kept")
LIMIT = 12 * 1024
ESCAPES = str.maketrans({c: f"\\u{ord(c):04x}" for c in "<>&\u2028\u2029"})


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def now() -> str:
    return datetime.now(UTC).astimezone().isoformat(timespec="milliseconds")


def timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo else parsed.astimezone()


def finish(record: Record, fields: Record) -> None:
    end = (
        fields.get("finished_at")
        or (None if "status" in fields else record.get("finished_at"))
        or now()
    )
    record["finished_at"] = end
    if record.get("started_at") and "duration_sec" not in fields:
        delta = timestamp(end) - timestamp(record["started_at"])
        record["duration_sec"] = round(max(0, delta.total_seconds()), 3)


def git(repo: str, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", repo, *args], stderr=subprocess.PIPE, encoding="utf-8", errors="replace"
    ).removesuffix("\n")


def head(repo: str) -> str:
    return git(repo, "rev-parse", "--short=7", "HEAD")


def short_sha(value: str | None) -> str | None:
    if isinstance(value, str) and re.fullmatch(r"[0-9a-fA-F]{7,40}", value):
        return value[:7].lower()
    return value


def diff(repo: str, span: str) -> tuple[Record, list[str]]:
    entries = iter(git(repo, "diff", "--numstat", "-z", "--end-of-options", span, "--").split("\0"))
    added = deleted = 0
    paths: list[str] = []
    for entry in entries:
        if not entry:
            break
        plus, minus, path = entry.split("\t", 2)
        paths.append(path or f"{next(entries)} → {next(entries)}")
        if plus != "-":
            added += int(plus)
            deleted += int(minus)
    return {"added": added, "deleted": deleted, "files": len(paths)}, paths


def totals(state: Record, sha: str) -> None:
    counts, _ = diff(state["repo"], f"{state['base_sha']}..{sha}")
    state.update(head_sha=short_sha(sha), **{f"net_{key}": value for key, value in counts.items()})


def initialize(run: Path, out: Path, fields: Record) -> Record:
    repo = Path(fields.get("repo", ".")).resolve()
    slug = fields.get("slug", run.name)
    require(bool(re.fullmatch(r"[\w.-]+", slug)), "Invalid slug")
    start = fields.get("started_at", now())
    stem = f"{timestamp(start):%Y%m%d-%H%M}-{slug}"
    path = out / f"{stem}.html"
    suffix = 1
    while path.exists() or path.is_symlink():
        suffix += 1
        path = out / f"{stem}-{suffix}.html"
    base = short_sha(fields.get("base_sha")) or head(str(repo))
    return {
        "repo": str(repo),
        "html_path": str(path),
        "slug": slug,
        "started_at": start,
        "base_sha": base,
        "head_sha": base,
        "keep": 20,
        "status": "running",
        "net_added": 0,
        "net_deleted": 0,
        "net_files": 0,
        "nodes": [],
        "edges": [],
    }


def excerpt(text: str) -> str:
    data = text.encode()
    if len(data) <= LIMIT:
        return text
    return data[: LIMIT - 4].decode(errors="ignore") + "\n…"


def upsert(nodes: dict[str, Record], fields: Record) -> None:
    fields = {k: v for k, v in fields.items() if v is not None}
    key = fields["id"]
    require(isinstance(key, str) and bool(key.strip()), "Missing node id")
    node = nodes.setdefault(key, {"id": key, "status": "pending", "parents": []})
    for name, options in CHOICES.items():
        require(name not in fields or fields[name] in options, f"Invalid {name}")
    for name in COUNTS:
        value = fields.get(name, 0)
        require(type(value) is int and value >= 0, f"Invalid {name}")
    require(isinstance(fields.get("parents", []), list), "Expected a list of parent IDs")
    require(isinstance(fields.get("edge_label", ""), str), "Invalid edge label")
    if "sha" in fields:
        fields["sha"] = short_sha(fields["sha"])
    if "excerpt" in fields:
        require(isinstance(fields["excerpt"], str), "Expected a text excerpt")
        fields["excerpt"] = excerpt(fields["excerpt"])
    if fields.get("status") == "running" and node["status"] != "running":
        node.pop("duration_sec", None)
        node.pop("finished_at", None)
        start = node.get("started_at") if node["status"] == "pending" else None
        fields.setdefault("started_at", start or now())
    node.update(fields)
    if node["status"] in TERMINAL and fields.keys() & {"status", "started_at", "finished_at"}:
        finish(node, fields)


def layout(state: Record, nodes: dict[str, Record], edges: list[Record]) -> None:
    links = {
        (e["from"], e["to"]): e for e in state["edges"] if e["from"] in nodes[e["to"]]["parents"]
    }
    for edge in edges:
        source, target = edge["from"], edge["to"]
        require(edge.get("kind", "normal") in KINDS, "Invalid edge kind")
        require(isinstance(edge.get("label", ""), str), "Invalid edge label")
        parents = nodes[target]["parents"]
        if source not in parents:
            parents.append(source)
    graph = TopologicalSorter[str]()
    for key, node in nodes.items():
        new_kind = node.pop("edge_kind", None)
        new_label = node.pop("edge_label", None)
        if node["parents"] and (new_kind is not None or new_label is not None):
            for parent in node["parents"]:
                previous = links.pop((parent, key), {})
                kind = new_kind or previous.get("kind", "normal")
                label = new_label
                if label is None and new_kind != "normal":
                    label = previous.get("label")
                if kind != "normal" or label:
                    extra = {"label": label} if label else {}
                    links[parent, key] = {"from": parent, "to": key, "kind": kind, **extra}
        require(set(node["parents"]) <= nodes.keys(), f"Unknown parent of {key}")
        graph.add(key, *node["parents"])
    for key in graph.static_order():
        node = nodes[key]
        minimum = max((nodes[p]["wave"] + 1 for p in node["parents"]), default=0)
        node["wave"] = max(node.get("wave", 0), minimum)
    links.update({(e["from"], e["to"]): e for e in edges})
    state.update(nodes=list(nodes.values()), edges=list(links.values()))


def update(state: Record, fields: Record) -> None:
    for key in (
        "title",
        "track",
        "scope",
        "keep",
        "status",
        "summary",
        "started_at",
        "finished_at",
        "duration_sec",
        "head_sha",
        "base_sha",
        "net_added",
        "net_deleted",
        "net_files",
    ):
        if fields.get(key) is not None:
            state[key] = short_sha(fields[key]) if key in ("head_sha", "base_sha") else fields[key]
    require(state.get("track") in TRACKS and bool(state.get("title")), "Invalid track or title")
    require(state["status"] in ("running", *FINAL), "Invalid trace status")
    require(type(state["keep"]) is int and state["keep"] >= 1, "Invalid keep")
    nodes = {n["id"]: n for n in state["nodes"]}
    for patch in fields.get("nodes", []):
        require(isinstance(patch, dict), "Expected a node object")
        upsert(nodes, patch)
    edges = fields.get("edges", [])
    require(all(isinstance(e, dict) for e in edges), "Expected edge objects")
    layout(state, nodes, edges)
    if state["status"] in FINAL and "status" in fields:
        finish(state, fields)


def finalize(state: Record, fields: Record) -> None:
    totals(state, fields.get("head_sha") or head(state["repo"]))
    done = {n["id"] for n in state["nodes"] if n["status"] == "done"}
    resolved = {
        e["from"] for e in state["edges"] if e.get("kind") == "causal_fix" and e["to"] in done
    }
    failed = any(
        n["status"] in ("failed", "rolled_back", "running") and n["id"] not in resolved
        for n in state["nodes"]
    )
    state["status"] = fields.get("status") or ("failed" if failed else "completed")
    if fields.get("summary") is not None:
        state["summary"] = fields["summary"]
    finish(state, fields)


def atomic(path: Path, content: str, *, link: bool = False, preserve_mtime: bool = False) -> None:
    temp = path.with_name(f".trace-{os.urandom(12).hex()}")
    try:
        if link:
            temp.symlink_to(content)
        else:
            fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                stream.write(content)
            if preserve_mtime and not path.is_symlink() and path.is_file():
                prior = path.stat()
                os.utime(temp, ns=(prior.st_atime_ns, prior.st_mtime_ns))
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def exclude_output(repo: Path, out: Path) -> None:
    out = out.resolve()
    ignored = subprocess.run(["git", "-C", repo, "check-ignore", "-q", out], stderr=subprocess.PIPE)
    if ignored.returncode in (0, 128):
        return
    toplevel = Path(git(str(repo), "rev-parse", "--show-toplevel")).resolve()
    exclude = Path(
        git(str(repo), "rev-parse", "--path-format=absolute", "--git-path", "info/exclude")
    )
    if out == toplevel or not out.is_relative_to(toplevel):
        return
    relative = out.relative_to(toplevel).as_posix()
    require("\n" not in relative, "Cannot exclude a path containing a newline")
    pattern = re.sub(r"([\\*?\[])", r"\\\1", relative)
    entry = f"/{pattern}/"
    existing = exclude.read_text(encoding="utf-8") if exclude.is_file() else ""
    if entry in existing.splitlines():
        return
    exclude.parent.mkdir(parents=True, exist_ok=True)
    with exclude.open("a", encoding="utf-8") as stream:
        if existing and not existing.endswith("\n"):
            stream.write("\n")
        stream.write(f"{entry}\n")


def publish(path: Path, state: Record, collect: bool) -> None:
    html = Path(state["html_path"])
    out = html.parent
    data = json.dumps(state, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    atomic(path, data + "\n")
    atomic(html, PAGE.replace("{{DATA}}", data.translate(ESCAPES)), preserve_mtime=True)
    atomic(out / "latest.html", html.name, link=True)
    if collect:
        logs = sorted(
            (
                p
                for p in out.glob("*.html")
                if p.name != "latest.html" and p != html and p.is_file()
            ),
            key=lambda p: (p.stat().st_mtime_ns, p.name),
            reverse=True,
        )
        for stale in logs[state["keep"] - 1 :]:
            stale.unlink(missing_ok=True)


@contextmanager
def locked(directory: Path) -> Generator[None, None, None]:
    fd = os.open(directory, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


@contextmanager
def edit(run: Path, command: str, fields: Record) -> Generator[Record, None, None]:
    run = run.resolve()
    path = run / "trace.json"
    if command in ("init", "batch"):
        run.mkdir(parents=True, exist_ok=True)
    with locked(run):
        create = command == "init" or (command == "batch" and not path.exists())
        state: Record = {} if create else json.loads(path.read_text(encoding="utf-8"))
        if command == "clean" and state["status"] in FINAL:
            yield state
            return
        out = (
            Path(fields.get("out_dir") or Path(fields.get("repo", ".")) / ".agent/traces")
            if create
            else Path(state["html_path"]).parent
        ).resolve()
        out.mkdir(parents=True, exist_ok=True)
        with locked(out) if out != run else nullcontext():
            if create:
                state = initialize(run, out, fields)
                exclude_output(Path(state["repo"]), out)
            yield state
            publish(path, state, create or command in ("clean", "finalize"))


def hook(run: Path | None, action: Callable[[Record], None] | None = None) -> str | None:
    if run is None or not (run / "trace.json").is_file():
        return None
    try:
        with edit(run, "node" if action else "clean", {}) as state:
            if action:
                action(state)
            elif state["status"] not in FINAL:
                finalize(state, {})
        return state["html_path"]
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        sys.stderr.write(f"Trace update failed: {error}\n")
        return None


def record(state: Record, node: Record, **defaults: str) -> None:
    existing = next((n for n in state["nodes"] if n["id"] == node["id"]), None)
    for field, value in defaults.items():
        if existing is None or field not in existing:
            node.setdefault(field, value)
    update(state, {"nodes": [node]})


def default_run_dir() -> Path | None:
    return Path(env) if (env := os.getenv("RUN_DIR")) else None


class CLIParser(argparse.ArgumentParser):
    def error(self, message: str) -> Never:
        self.print_help(sys.stderr)
        self.exit(2, f"{self.prog}: error: {message}\n")


def arguments() -> argparse.Namespace:
    parser = CLIParser(allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    init, node, batch, close = (
        commands.add_parser(k, allow_abbrev=False) for k in ("init", "node", "batch", "finalize")
    )
    for command in (init, node, batch, close):
        command.add_argument("--run-dir", type=Path, default=default_run_dir())
    init.add_argument("--title", required=True)
    init.add_argument("--track", choices=TRACKS, required=True)
    init.add_argument("--keep", type=int, default=20)
    for key in ("repo", "slug", "base-sha", "scope", "out-dir", "started-at"):
        init.add_argument(f"--{key}")
    node.add_argument("--id", required=True)
    for key in (
        "title",
        "phase",
        "role",
        "model",
        "edge-label",
        "verdict",
        "sha",
        "started-at",
        "finished-at",
    ):
        node.add_argument(f"--{key}")
    for key, choices in CHOICES.items():
        node.add_argument("--" + key.replace("_", "-"), choices=choices)
    for key in COUNTS:
        node.add_argument("--" + key.replace("_", "-"), type=int)
    node.add_argument("--duration-sec", type=float)
    node.add_argument("--parents", type=lambda s: [p.strip() for p in s.split(",") if p.strip()])
    source = node.add_mutually_exclusive_group()
    source.add_argument("--excerpt")
    source.add_argument("--excerpt-file", type=Path)
    batch.add_argument("--spec", required=True)
    close.add_argument("--status", choices=FINAL)
    for key in ("head-sha", "summary", "finished-at"):
        close.add_argument(f"--{key}")
    args, unknown = parser.parse_known_args()
    subparser = commands.choices[args.command]
    if unknown:
        subparser.error(f"unrecognized arguments: {' '.join(unknown)}")
    if not args.run_dir:
        subparser.error("Provide --run-dir or set RUN_DIR")
    return args


def main() -> int:
    args = arguments()
    command, run = vars(args).pop("command"), vars(args).pop("run_dir")
    fields = {k: v for k, v in vars(args).items() if v is not None}
    try:
        if command == "batch":
            spec = fields["spec"]
            fields = json.loads(sys.stdin.read() if spec == "-" else Path(spec).read_bytes())
            require(isinstance(fields, dict), "Expected a JSON object")
        elif command == "node":
            if path := fields.pop("excerpt_file", None):
                with path.open(encoding="utf-8") as stream:
                    fields["excerpt"] = stream.read(LIMIT + 1)
            fields = {"nodes": [fields]}
        with edit(run, command, fields) as state:
            if command == "finalize":
                finalize(state, fields)
            else:
                update(state, fields)
        sys.stdout.write(f"TRACE: {state['html_path']}\n")
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        sys.stderr.write(f"{error}\n")
        return 1
    return 0


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Execution Trace</title>
<style>
:root {
  color-scheme:light; --bg:#F5F5F7; --ink:#1d1d1f; --muted:#68686e;
  --card:rgba(255,255,255,0.86); --line:rgba(0,0,0,0.08); --wire:#b9bbc1;
  --soft:rgba(70,70,80,.055); --shadow:0 6px 25px #21213509,0 2px 5px #21213504;
  --blue:#0071E3; --green:#248A3D; --amber:#C96900; --red:#D70015; --gray:#8E8E93;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  --gutter:clamp(20px,4vw,72px); --gap:116px;
}
:root[data-theme=dark] {
  color-scheme:dark; --bg:#0A0A0C; --ink:#f5f5f7; --muted:#acacb3;
  --card:#1C1C1Eeb; --line:rgba(255,255,255,0.11); --wire:#525259;
  --soft:rgba(220,220,240,.08); --shadow:0 6px 25px #0003;
  --blue:#0A84FF; --green:#30D158; --amber:#FF9F0A; --red:#FF453A;
}
* {box-sizing:border-box}
body {
  margin:0; background:var(--bg); color:var(--ink); font-size:14px;
  font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","SF Pro Display",system-ui,sans-serif;
  font-variant-numeric:tabular-nums; display:flex; flex-direction:column; min-height:100dvh;
}
button,summary {cursor:pointer}
button {background:none; color:inherit; font:inherit; border:0; padding:0}
button:focus-visible,summary:focus-visible {outline:2px solid var(--blue); outline-offset:3px}
h1,h2,h3,p {margin:0}
h1,h2 {font-size:clamp(20px,2vw,29px); letter-spacing:-.04em; overflow-wrap:anywhere}
h3,summary {font-size:13px; font-weight:600}
.mono,time,pre {font-family:var(--mono)}
.row {display:flex; align-items:center; flex-wrap:wrap; gap:10px}
.between {justify-content:space-between}
.muted {color:var(--muted); font-size:12px}
.glass,.card {
  background:var(--card); border:1px solid var(--line); box-shadow:var(--shadow);
  -webkit-backdrop-filter:saturate(180%) blur(20px); backdrop-filter:saturate(180%) blur(20px);
}
header {
  position:sticky; top:0; z-index:3; padding:22px var(--gutter) 18px;
  border-width:0 0 1px!important; display:flex; flex-wrap:wrap; justify-content:space-between;
  align-items:center; gap:16px 26px;
}
#identity {flex:1 1 340px; min-width:0}
#identity .row + .row,#badges:not(:empty) {margin-top:12px}
#controls {justify-content:flex-end}
#badges {justify-content:flex-end; max-width:54vw; gap:6px}
.pill,.icon {background:var(--soft); border-radius:99px; font-size:12px; line-height:1.5}
.pill {padding:4px 10px; overflow-wrap:anywhere; display:inline-flex; align-items:center; gap:6px}
.icon {width:32px; height:32px; display:grid; place-items:center; font-size:18px}
button:hover {background:var(--line)}
#clock {font-size:18px; font-weight:600; letter-spacing:-.04em}
#refresh {padding:7px 12px}
[data-status] {--tone:var(--gray)}
[data-status=running] {--tone:var(--blue)}
[data-status=done],[data-status=completed] {--tone:var(--green)}
[data-status=warning] {--tone:var(--amber)}
[data-status=failed],[data-status=rolled_back],[data-status=escalated] {--tone:var(--red)}
.dot {
  width:8px; height:8px; flex:none; background:var(--tone); border-radius:50%;
  box-shadow:0 0 0 4px color-mix(in srgb,var(--tone) 11%,transparent);
}
[data-status=running] .dot {animation:pulse 2.2s ease-out infinite}
@keyframes pulse {to {box-shadow:0 0 0 10px transparent}}
#scope,#summary {margin:18px var(--gutter) 0; line-height:1.8; overflow-wrap:anywhere}
#scope summary {display:flex; align-items:center; gap:12px; white-space:nowrap}
#scope summary:before {content:"\203a"; font-size:18px; line-height:1; transition:transform .2s}
#scope[open] summary:before {transform:rotate(90deg)}
#scope[open] span,summary::-webkit-details-marker {display:none}
#scope p,#summary,#verdict {white-space:pre-wrap}
#scope p {margin:10px 0}
.clip {overflow:hidden; white-space:nowrap; text-overflow:ellipsis; min-width:0}
main {flex:1; display:flex; flex-direction:column; min-width:0}
#viewport {overflow-x:auto; flex:1; display:flex; scrollbar-width:thin; scroll-behavior:smooth}
#stage {
  position:relative; display:flex; gap:var(--gap); flex:none; width:max-content; min-width:100%;
  justify-content:center; padding:44px var(--gutter) 56px;
}
#edges {position:absolute; inset:0; width:100%; height:100%; pointer-events:none}
.wave {display:flex; flex-direction:column; width:224px; flex:none}
.phase {color:var(--muted); font-size:12px; font-weight:500; letter-spacing:.02em}
.phase b {font:12px var(--mono); margin-right:10px; color:var(--ink)}
.stack {display:flex; flex:1; flex-direction:column; justify-content:center; gap:26px;
        padding:30px 0}
.card {
  border-radius:20px; position:relative; padding:17px 18px; width:100%; text-align:left;
  transition:opacity .2s,box-shadow .2s,border-color .2s;
}
.card:hover,.card[aria-pressed=true] {
  background:var(--card); border-color:var(--tone);
  box-shadow:0 0 0 3px color-mix(in srgb,var(--tone) 10%,transparent),var(--shadow);
}
.role {flex:1}
.grade {font:11px var(--mono); background:var(--soft); padding:3px 6px; border-radius:6px}
.card .row {height:20px}
.card strong {display:block; margin:15px 0 17px; font-size:17px; letter-spacing:-.025em}
.card .metrics {display:flex; gap:8px; justify-content:space-between}
.dim {opacity:.27}
.edge {transition:opacity .2s}
.edge.dim {opacity:.14}
.edge.lit path {stroke-width:2.5}
.edge text {font-size:11px; font-weight:600}
#empty {align-self:center; font-size:15px; color:var(--muted)}
footer {margin:0 var(--gutter); padding:18px 0 24px; border-top:1px solid var(--line)}
footer .row {gap:14px}
footer .dot {width:6px; height:6px; margin-right:2px; animation:none!important}
aside {
  position:fixed; z-index:5; inset:12px 12px 12px auto; width:min(432px,95vw);
  padding:26px; overflow:auto; border-radius:26px; overflow-wrap:anywhere;
  transform:translateX(110%); visibility:hidden;
}
.ready aside {transition:transform .28s ease,visibility .28s}
aside.open {transform:none; visibility:visible}
aside h2 {font-size:23px; margin-top:14px}
aside section,aside details {margin-top:24px; border-top:1px solid var(--line); padding-top:20px}
#verdict {line-height:1.8; margin-top:12px; font-size:15px}
#facts {margin-top:14px; gap:8px}
#facts .pill {padding:7px 11px}
pre {
  white-space:pre-wrap; overflow-wrap:anywhere; background:var(--soft); font-size:12px;
  padding:16px; border-radius:15px; line-height:1.75; margin:14px 0 0;
}
[hidden] {display:none!important}
@media(max-width:800px) {
  header {padding-block:16px}
  #controls,#badges {justify-content:flex-start; max-width:none}
  #stage {padding-block:28px}
  #clock {font-size:15px}
  aside {inset:auto 0 0; width:100%; max-height:65dvh; border-radius:24px 24px 0 0;
         transform:translateY(110%); padding:22px}
  footer .muted {display:none}
}
@media(prefers-reduced-motion:reduce) {
  * {animation:none!important; transition:none!important; scroll-behavior:auto!important}
}
</style>
<script id="trace-data" type="application/json">{{DATA}}</script>
<script>
"use strict";
const $ = id => document.getElementById(id);
const log = JSON.parse($("trace-data").textContent);
const storageKey = "trace:" + log.html_path;
function read(key, fallback="") {
  try { return sessionStorage.getItem(key) ?? fallback } catch { return fallback }
}
function save(key, value) {
  try { sessionStorage.setItem(key, value) } catch {}
}
const systemTheme = matchMedia("(prefers-color-scheme: dark)");
function applyTheme() {
  document.documentElement.dataset.theme = read("theme", systemTheme.matches ? "dark" : "light");
}
applyTheme();
systemTheme.addEventListener("change", applyTheme);
document.title = log.title + " · Execution Trace";
</script>
</head>
<body>
<header class="glass">
  <div id="identity">
    <div class="row"><i class="dot"></i><h1 id="title"></h1></div>
    <div class="row"><span id="track" class="pill"></span>
      <span id="sha" class="pill mono"></span></div>
  </div>
  <div>
    <div id="controls" class="row">
      <b id="status"></b><time id="clock"></time><span class="pill mono" id="net"></span>
      <button class="pill" id="refresh" hidden></button>
      <button class="icon" id="theme"
              aria-label="Toggle color theme" title="Toggle color theme">◐</button>
    </div>
    <div id="badges" class="row"></div>
  </div>
</header>
<main>
  <details id="scope" hidden>
    <summary>Scoping &amp; Boundaries<span class="muted clip"></span></summary><p></p>
  </details>
  <p id="summary" hidden></p>
  <div id="viewport" tabindex="0" aria-label="Execution waves">
    <div id="stage">
      <svg id="edges" aria-hidden="true">
        <defs>
          <marker id="arrow" viewBox="0 0 8 8" refX="8" refY="4" markerWidth="5" markerHeight="5"
                  orient="auto"><path fill="var(--amber)" d="M0 0 8 4 0 8 2 4Z"/></marker>
        </defs>
        <g id="wires"></g>
      </svg>
    </div>
  </div>
</main>
<footer class="row between muted">
  <div class="row" id="legend"></div>
  <div class="muted">Arrow keys to navigate · Esc to close</div>
</footer>
<aside id="drawer" class="glass" aria-labelledby="name" inert>
  <div class="row between"><span class="muted" id="phase"></span>
    <button class="icon" id="close" aria-label="Close inspector">&times;</button></div>
  <h2 id="name"></h2>
  <section><h3>Causal Verdict</h3><p id="verdict"></p></section>
  <section><h3>Telemetry</h3><div id="facts" class="row"></div></section>
  <details id="evidence" open><summary>Evidence Excerpt</summary><pre id="excerpt"></pre></details>
</aside>
<script>
"use strict";
const labels = {running:"Running",pending:"Pending",done:"Done",warning:"Triage",
  failed:"Failed",rolled_back:"Rolled Back",skipped:"Skipped",
  completed:"Completed",escalated:"Escalated"};
const live = log.status === "running";
const viewport = $("viewport"), stage = $("stage"), drawer = $("drawer");
const nodes = new Map(log.nodes.map(n => [n.id,n]));
const cards = new Map(), columns = new Map(), clocks = new Map();
const edges = [], overrides = new Map();
const incoming = new Map(), outgoing = new Map();
let selected = null, hovered = null;
function add(parent, tag, cls="", text="") {
  const el = document.createElement(tag);
  el.className = cls;
  el.textContent = text;
  parent.append(el);
  return el;
}
function pill(parent, text) { return add(parent,"span","pill",text) }
function sign(x) { return x > 0 ? "+" + x : String(x) }
function elapsed(item) {
  const from = Date.parse(item.started_at);
  const end = item.finished_at || log.finished_at;
  const to = end ? Date.parse(end) : Date.now();
  const seconds = item.duration_sec ?? (to-from)/1000;
  if (!Number.isFinite(seconds)) return "—";
  const t = Math.max(0,Math.floor(seconds));
  return [Math.floor(t/3600),Math.floor(t/60)%60,t%60]
    .map(v => String(v).padStart(2,"0")).join(":");
}
function tick() {
  $("clock").textContent = elapsed(log);
  clocks.forEach((node, el) => el.textContent = elapsed(node));
}
function connect() {
  for (const e of log.edges) overrides.set(JSON.stringify([e.from,e.to]),e);
  for (const n of nodes.values()) {
    incoming.set(n.id,n.parents);
    outgoing.set(n.id,[]);
    if (!columns.has(n.wave)) columns.set(n.wave,[]);
    columns.get(n.wave).push(n);
  }
  for (const n of nodes.values()) for (const from of n.parents) {
    outgoing.get(from).push(n.id);
    const e = overrides.get(JSON.stringify([from,n.id]));
    edges.push({from,to:n.id,kind:e?.kind ?? "normal",label:e?.label});
  }
}
function header() {
  $("identity").dataset.status = log.status;
  $("title").textContent = log.title;
  $("track").textContent = log.track;
  $("sha").textContent = log.base_sha + " → " + log.head_sha;
  $("status").textContent = labels[log.status];
  const net = log.net_added-log.net_deleted;
  $("net").textContent = `Net ${sign(net)} LOC (+${log.net_added} / -${log.net_deleted})`;
  const badge = text => pill($("badges"),text);
  const fixed = new Set(edges.filter(e => e.kind==="causal_fix" && nodes.get(e.to).status==="done")
    .map(e => e.from));
  const loops = new Set(edges.filter(e => e.kind==="double_loop").map(e => e.to));
  let p0=0, closed=0, best="";
  for (const n of nodes.values()) {
    p0 += n.p0_kept || 0;
    if (fixed.has(n.id)) closed += n.p0_kept || 0;
    if (n.level > best) best = n.level;
  }
  if (net<0) badge(`Net -${-net} LOC`);
  if (p0) badge(`P0 · ${p0} caught / ${closed} closed`);
  if (loops.size) badge(`Double-Loop · ${loops.size}`);
  if (best) badge(`Max Evidence · ${best}`);
  if (log.scope) {
    $("scope").hidden = false;
    $("scope").querySelector("span").textContent = log.scope;
    $("scope").querySelector("p").textContent = log.scope;
  }
  if (log.summary) {
    $("summary").hidden = false;
    $("summary").textContent = log.summary;
  }
  for (const status of ["pending","running","done","warning","failed"]) {
    const item = add($("legend"),"span","row");
    item.dataset.status = status;
    add(item,"i","dot");
    add(item,"span","",labels[status]);
  }
}
function changed(n) { return n.added != null || n.deleted != null }
function delta(n) { return `+${n.added ?? 0} / -${n.deleted ?? 0}` }
function card(stack,n) {
  const el = add(stack,"button","card");
  cards.set(n.id,el);
  el.dataset.status = n.status;
  el.setAttribute("aria-pressed","false");
  el.setAttribute("aria-label",(n.title || n.id) + " · " + labels[n.status]);
  const line = add(el,"span","row muted");
  add(line,"i","dot");
  add(line,"span","role clip",n.role || "Task");
  if (n.level) add(line,"span","grade",n.level);
  add(el,"strong","clip",n.title || n.id);
  const metrics = add(el,"span","metrics mono muted");
  const timer = add(metrics,"time","",elapsed(n));
  if (n.status==="running") clocks.set(timer,n);
  add(metrics,"span","clip",changed(n) ? delta(n) : n.sha || "");
  el.onclick = () => inspect(n.id);
  el.onmouseenter = () => { hovered=n.id; highlight() };
  el.onmouseleave = () => { hovered=null; highlight() };
}
const waves = [];
function canvas() {
  if (!nodes.size) add(stage,"p","","Awaiting first wave").id="empty";
  for (const [wave,group] of [...columns].sort(([a],[b]) => a-b)) {
    waves.push(group);
    const col = add(stage,"div","wave");
    const title = add(col,"div","phase clip");
    add(title,"b","",String(wave+1).padStart(2,"0"));
    add(title,"span","",[...new Set(group.map(n=>n.phase).filter(Boolean))].join(" · ") || "Wave");
    const stack = add(col,"div","stack");
    for (const n of group) card(stack,n);
  }
}
function svg(parent,tag,attrs) {
  const el = document.createElementNS("http://www.w3.org/2000/svg",tag);
  for (const [k,v] of Object.entries(attrs)) el.setAttribute(k,v);
  parent.append(el);
  return el;
}
function draw() {
  const base = stage.getBoundingClientRect();
  const bounds = new Map([...cards].map(([k,c])=>[k,c.getBoundingClientRect()]));
  const wires = $("wires");
  const lane = stage.querySelector(".stack")?.getBoundingClientRect().top-base.top+15;
  wires.replaceChildren();
  for (const e of edges) {
    const a = bounds.get(e.from), b = bounds.get(e.to);
    const x=a.right-base.left, y=a.top+a.height/2-base.top;
    const u=b.left-base.left, v=b.top+b.height/2-base.top;
    const mid=(x+u)/2, skip=u-x>a.width;
    const top=skip ? lane : (y+v)/2;
    const d=skip
      ? `M${x} ${y} C${x+56} ${y}, ${x+56} ${top}, ${x+100} ${top} H${u-100}
          C${u-56} ${top}, ${u-56} ${v}, ${u} ${v}`
      : `M${x} ${y} C${mid} ${y}, ${mid} ${v}, ${u} ${v}`;
    const special=e.kind!=="normal", loop=e.kind==="double_loop";
    const color=special ? "var(--amber)" : "var(--wire)";
    e.group = svg(wires,"g",{"class":"edge"});
    const path=svg(e.group,"path",{d,
      stroke:color,"stroke-width":special?2:1.5,fill:"none"});
    if (special) path.setAttribute("marker-end","url(#arrow)");
    if (loop) path.setAttribute("stroke-dasharray","7 4");
    if (special || e.label) {
      const label = e.label || (loop ? "Double-Loop" : "P0 Fix");
      const width = Math.min(132, Math.max(58, label.length * 7 + 20));
      svg(e.group,"rect",{x:mid-width/2,y:top-11,width,height:22,rx:11,
        stroke:color,"stroke-opacity":.32,fill:"var(--bg)"});
      svg(e.group,"text",{x:mid,y:top+4,fill:special?color:"var(--muted)",
        "text-anchor":"middle"}).textContent = label.length > 15 ? label.slice(0, 14) + "…" : label;
    }
  }
  highlight();
}
function reachable(id,graph) {
  const seen=new Set([id]);
  for (const key of seen) for (const next of graph.get(key)) seen.add(next);
  return seen;
}
function highlight() {
  const key=hovered ?? selected;
  const up=key && reachable(key,incoming), down=key && reachable(key,outgoing);
  cards.forEach((el,id) => {
    el.classList.toggle("dim",!!key && !up.has(id) && !down.has(id));
    el.setAttribute("aria-pressed",String(id===selected));
  });
  for (const e of edges) {
    const active=!!key && (up.has(e.to) || down.has(e.from));
    e.group.classList.toggle("dim",!!key && !active);
    e.group.classList.toggle("lit",active);
  }
}
function anchor(id) {
  const hash=id ? "#" + encodeURIComponent(id) : location.href.split("#")[0];
  try { history.replaceState(null,"",hash) } catch { location.hash=id ? hash : "" }
}
function inspect(id,restore=false) {
  const n=nodes.get(id);
  if (!n) return;
  selected=id;
  if (!restore) anchor(id);
  $("phase").textContent=n.phase || "Node Inspector";
  $("name").textContent=n.title || id;
  $("verdict").textContent=n.verdict || "No causal verdict recorded.";
  clocks.delete($("duration"));
  const facts=$("facts");
  facts.replaceChildren();
  const status=pill(facts,"");
  status.dataset.status=n.status;
  add(status,"i","dot");
  add(status,"span","",labels[n.status]);
  for (const value of [n.role,n.model,n.level,n.sha]) if (value) pill(facts,value);
  const timer=pill(facts,elapsed(n));
  timer.id="duration";
  timer.classList.add("mono");
  if (n.status==="running") clocks.set(timer,n);
  if (changed(n)) pill(facts,delta(n)+" · Net "+sign((n.added??0)-(n.deleted??0)));
  if (n.files!=null) pill(facts,n.files + (n.files === 1 ? " file" : " files"));
  if (n.started_at) pill(facts,"Started " + n.started_at);
  if (n.finished_at) pill(facts,"Finished " + n.finished_at);
  $("excerpt").textContent=n.excerpt || "No evidence excerpt recorded.";
  $("evidence").open=!restore || read(storageKey+":evidence")!=="false";
  drawer.inert=false;
  drawer.classList.add("open");
  drawer.scrollTop=restore ? Number(read(storageKey+":top")) : 0;
  highlight();
}
function closeDrawer() {
  if (!selected) return;
  const card=cards.get(selected);
  drawer.classList.remove("open");
  drawer.inert=true;
  selected=null;
  anchor(null);
  highlight();
  card.focus({preventScroll:true});
}
function move(key) {
  let x=waves.findIndex(group=>group.some(n=>n.id===selected));
  let y=0;
  if (x<0) x=0;
  else {
    y=waves[x].findIndex(n=>n.id===selected);
    if (key==="ArrowLeft") x=Math.max(x-1,0);
    if (key==="ArrowRight") x=Math.min(x+1,waves.length-1);
    if (key==="ArrowUp") y=Math.max(y-1,0);
    if (key==="ArrowDown") y++;
  }
  const n=waves[x][Math.min(y,waves[x].length-1)];
  hovered=null;
  inspect(n.id);
  cards.get(n.id).focus({preventScroll:true});
  cards.get(n.id).scrollIntoView({block:"nearest",inline:"center"});
}
document.addEventListener("keydown",event=>{
  if (event.key==="Escape") closeDrawer();
  if (event.key.startsWith("Arrow") && waves.length && !event.altKey && !event.metaKey) {
    event.preventDefault();
    move(event.key);
  }
});
$("close").onclick=closeDrawer;
viewport.onclick=event=>{ if (!event.target.closest(".card")) closeDrawer() };
$("theme").onclick=()=>{
  save("theme",document.documentElement.dataset.theme==="dark" ? "light" : "dark");
  applyTheme();
};
function remember() {
  save(storageKey+":left",viewport.scrollLeft);
  save(storageKey+":top",drawer.scrollTop);
  save(storageKey+":evidence",$("evidence").open);
  save(storageKey+":scope",$("scope").open);
}
function restore() {
  $("scope").open=read(storageKey+":scope")==="true";
  viewport.scrollTo({left:Number(read(storageKey+":left")),behavior:"instant"});
  let id;
  try { id=decodeURIComponent(location.hash.slice(1)) } catch { return }
  if (nodes.has(id)) inspect(id,true);
}
function autoRefresh() {
  const button=$("refresh");
  button.hidden=false;
  let timer;
  function configure(paused) {
    clearInterval(timer);
    button.textContent=paused ? "Resume · 5s" : "Auto-refresh · 5s";
    if (!paused) timer=setInterval(()=>{ remember(); location.reload() },5000);
    button.onclick=()=>{
      save(storageKey+":pause",!paused);
      configure(!paused);
    };
  }
  configure(read(storageKey+":pause")==="true");
}
connect();
header();
canvas();
draw();
restore();
tick();
new ResizeObserver(draw).observe(stage);
window.addEventListener("resize",draw);
window.addEventListener("pagehide",remember);
requestAnimationFrame(()=>document.body.classList.add("ready"));
if (live) {
  setInterval(tick,1000);
  autoRefresh();
}
</script>
</body>
</html>
"""


if __name__ == "__main__":
    sys.exit(main())
