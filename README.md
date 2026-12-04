# TideFrame

Modular AI agent skills and plugin repository designed for cross-runtime portability (`agentskills.io` `SKILL.md` / `AGENTS.md`, Google Antigravity Plugin System, and Claude Code Marketplace manifests).

## Repository Layout

```text
TideFrame/
├── .claude-plugin/
│   └── marketplace.json      # Plugin catalog manifest (Manifest SSOT mirror)
├── .github/workflows/
│   └── validate.yml          # Automated static, schema, and contract CI
├── plugins/
│   └── <plugin-name>/        # Self-contained plugin bundle (plugin.json + rules/ + skills/)
├── scripts/
│   └── validate.py           # Zero-dependency repo-wide validator (Python 3 stdlib)
└── tests/
    ├── test_validate.py      # Hermetic contract tests for scripts/validate.py
    └── test_<plugin>.py      # Plugin-specific invariants (outside plugin bundles)
```

## Plugin Catalog

| Plugin | Version | Description | Path |
| --- | --- | --- | --- |
| `addressing-swarm` | `0.1.0` | Portable AI-Native Software Factory cadence (`/grill-me` ablation, blind MIT Axiomatic & Reuse-First plan audit, 5-role single-writer multi-agent execution, Three-Tier Verification, Two-Pillar Final Gate). | [plugins/addressing-swarm](./plugins/addressing-swarm/README.md) |

## Using TideFrame with Google Antigravity (AGY)

### 1. Validate Locally

```bash
python3 -m py_compile scripts/validate.py tests/*.py
python3 scripts/validate.py --require-agy
python3 -m unittest discover -s tests -v
```

### 2. Mount `~/TideFrame/plugins` as Your Local SSOT (Optional Cutover)

Antigravity loads plugins discovered directly under `~/.gemini/config/plugins/` at a **higher priority** than `~/.gemini/config/plugins.json`. To prevent dual-copy shadowing when switching to `~/TideFrame` as your sole local SSOT:

1. Back up and remove any pre-existing duplicate plugin copy under `~/.gemini/config/plugins/<plugin-name>` (for example, move it to a timestamped backup directory outside `~/.gemini/config/plugins/`).
2. Register `~/TideFrame/plugins` in `~/.gemini/config/plugins.json`:

   ```json
   {
     "entries": [
       { "path": "~/TideFrame/plugins" }
     ]
   }
   ```

3. Verify the resolved live paths:

   ```bash
   agy plugin list --json
   ```

## Adding a New Plugin

1. Create `plugins/<plugin-name>/` with `plugin.json` (`name` matching the directory, valid SemVer `version`, `description`) and `skills/<skill-name>/SKILL.md` (with `agentskills.io` frontmatter).
2. Register the plugin in `.claude-plugin/marketplace.json` keeping `name`, `version`, and `description` identical to `plugin.json`, with `"source": "./plugins/<plugin-name>"`, `"strict": false`, and explicit `"skills"` paths.
3. Keep version numbers strictly in manifests (`plugin.json` and `.claude-plugin/marketplace.json` — avoid duplicating version stamps in Markdown files).
4. Add plugin-specific contract tests under `tests/` and run `python3 scripts/validate.py --require-agy` + `python3 -m unittest discover -s tests -v`.
