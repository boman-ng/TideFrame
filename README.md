# TideFrame

Modular AI-Native software evolution plugin repository built for cross-runtime portability (`agentskills.io` `SKILL.md` / `AGENTS.md`, Google Antigravity Plugin System `v1/plugin.json`, and Claude Code Marketplace manifests).

## Repository Layout

```text
TideFrame/
├── .claude-plugin/
│   └── marketplace.json      # Plugin catalog manifest (Manifest SSOT mirror)
├── .github/workflows/
│   └── validate.yml          # Automated static, schema, and contract CI
├── plugins/
│   └── tideframe/            # Self-contained plugin bundle (plugin.json + rules/ + skills/)
├── scripts/
│   └── validate.py           # Zero-dependency repo-wide validator (Python 3 stdlib)
└── tests/
    ├── test_validate.py      # Hermetic contract tests for scripts/validate.py
    └── test_tideframe.py     # Architectural & zero-leakage contract tests for tideframe
```

## Plugin Catalog

| Plugin | Version | Description | Path |
| --- | --- | --- | --- |
| `tideframe` | `0.1.0` | Dual-phase AI-Native software evolution framework pairing Rising capability expansion with Ebbing structural compaction across four event-decoupled domains, three-tier Git channels (`main` / `preview` / `topic/*`), L0-L4 content-addressed tree-hash verification, and a compute-proportional synthesis micro-kernel. | [plugins/tideframe](./plugins/tideframe/README.md) |

## Using TideFrame with Google Antigravity (AGY)

### 1. Validate Locally

```bash
python3 -m py_compile scripts/validate.py tests/*.py
python3 scripts/validate.py --require-agy
agy plugin validate plugins/tideframe --strict --json
python3 -m unittest discover -s tests -v
```

### 2. Install or Mount in AGY (Snapshot Copy vs. Live Local SSOT)

Antigravity CLI (`/plugin` and `agy plugin list`) manages plugins placed under `~/.gemini/config/plugins/<plugin-name>`. Choose **one** mode:

- **Option A — Snapshot Install (`agy plugin install`)**:
  Copies a point-in-time snapshot into `~/.gemini/config/plugins/tideframe`:

  ```bash
  agy plugin install ./plugins/tideframe
  agy plugin list --json
  ```

  Re-run `agy plugin install ./plugins/tideframe` whenever you want to publish local repository updates into your active AGY profile.

- **Option B — Live Local SSOT Symlink (`~/.gemini/config/plugins/tideframe`)**:
  Links `plugins/tideframe` directly into `~/.gemini/config/plugins/` so committed repository changes take effect live across new turns and remain visible to `/plugin` and `agy plugin list` (unlike `~/.gemini/config/plugins.json`, which does not expand `~/` in global configs and is omitted by `agy plugin list`):

  ```bash
  rm -rf ~/.gemini/config/plugins/tideframe
  ln -s "$PWD/plugins/tideframe" ~/.gemini/config/plugins/tideframe
  agy plugin list --json
  ```

  *(If migrating from an older conflicting always-on rule plugin such as `addressing-swarm`, disable it via `agy plugin disable addressing-swarm`.)*

## Adding a New Plugin

1. Create `plugins/<plugin-name>/` with `plugin.json` (`$schema`, `name` matching the directory, valid SemVer `version`, `description`) and `skills/<skill-name>/SKILL.md` (with `agentskills.io` frontmatter).
2. Register the plugin in `.claude-plugin/marketplace.json` keeping `name`, `version`, and `description` byte-for-byte identical to `plugin.json`, with `"source": "./plugins/<plugin-name>"`, `"strict": false`, and explicit `"skills"` paths.
3. Keep version numbers strictly in manifests (`plugin.json` and `.claude-plugin/marketplace.json` — never hardcode version stamps inside plugin Markdown files).
4. Add plugin-specific contract tests under `tests/` and run `python3 scripts/validate.py --require-agy` + `python3 -m unittest discover -s tests -v`.
