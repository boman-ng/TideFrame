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

Antigravity discovers plugins placed directly under `~/.gemini/config/plugins/` at **higher priority** than external directories registered in `~/.gemini/config/plugins.json` (when two copies share the `"name": "tideframe"`, the higher-priority directory wins and the second is dropped silently). Choose **one** mode:

- **Option A — Snapshot Install (`agy plugin install`)**:
  Copies a point-in-time snapshot into `~/.gemini/config/plugins/tideframe`:

  ```bash
  agy plugin install ./plugins/tideframe
  agy plugin list --json
  ```

  Re-run `agy plugin install ./plugins/tideframe` whenever you want to publish local repository updates into your active AGY profile.

- **Option B — Live Local SSOT Mount (`~/.gemini/config/plugins.json`)**:
  Mounts `~/TideFrame/plugins` directly so committed repository changes take effect live without re-copying:
  1. Remove (or move outside `~/.gemini/config/plugins/`) any existing snapshot directory at `~/.gemini/config/plugins/tideframe` (and any retired plugin copies you no longer want active) to prevent dual-copy shadowing.
  2. Register `~/TideFrame/plugins` in `~/.gemini/config/plugins.json`:

     ```json
     {
       "entries": [
         { "path": "~/TideFrame/plugins" }
       ]
     }
     ```

  3. Verify the resolved live path points to `~/TideFrame/plugins/tideframe`:

     ```bash
     agy plugin list --json
     ```

## Adding a New Plugin

1. Create `plugins/<plugin-name>/` with `plugin.json` (`$schema`, `name` matching the directory, valid SemVer `version`, `description`) and `skills/<skill-name>/SKILL.md` (with `agentskills.io` frontmatter).
2. Register the plugin in `.claude-plugin/marketplace.json` keeping `name`, `version`, and `description` byte-for-byte identical to `plugin.json`, with `"source": "./plugins/<plugin-name>"`, `"strict": false`, and explicit `"skills"` paths.
3. Keep version numbers strictly in manifests (`plugin.json` and `.claude-plugin/marketplace.json` — never hardcode version stamps inside plugin Markdown files).
4. Add plugin-specific contract tests under `tests/` and run `python3 scripts/validate.py --require-agy` + `python3 -m unittest discover -s tests -v`.
