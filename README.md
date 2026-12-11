# TideFrame

Dual-clock AI-Native software evolution plugin for Google Antigravity (`agy`). Designed for agents and governed by humans — see [docs/PHILOSOPHY.md](docs/PHILOSOPHY.md).

## Repository Layout

```text
TideFrame/
├── .github/workflows/
│   └── validate.yml                   # Offline structural & behavioral test CI
├── docs/
│   ├── PHILOSOPHY.md                  # Enduring worldview, constants, theses, and biases
│   └── profiles/
│       └── greenfield-priors.md       # Author's optional personal greenfield taste profile
├── plugins/
│   └── tideframe/
│       ├── plugin.json                # Manifest SSOT (version lives strictly here)
│       ├── README.md                  # Plugin layout and scripts/tide overview
│       ├── rules/AGENTS.md            # Always-on clock router and global invariants
│       ├── skills/
│       │   ├── rising/SKILL.md        # Forward-delivery clock
│       │   └── ebbing/SKILL.md        # Computed subtraction clock
│       ├── references/
│       │   ├── workflow.md            # Shared verification, convergence & promotion core
│       │   └── platform-agy.md        # Thin AGY runtime adapter
│       └── scripts/
│           └── tide                   # Executable Git workflow CLI (gate/compose/promote/delta/stats)
├── scripts/
│   └── validate.py                    # Offline structural validator + --require-agy bridge
└── tests/
    ├── test_tide.py                   # Black-box CLI tests for scripts/tide on temp Git repos
    ├── test_tideframe.py              # Manifest SSOT & version-leak contract test
    └── test_validate.py               # Black-box CLI tests for scripts/validate.py
```

## Two Clocks, One Executable Layer

| Component | Entry Point | Role |
| --- | --- | --- |
| **Rising** | `/tideframe:rising` | Forward delivery: features, defects, failure-semantics changes, restructurings, automated guards, urgent hotfixes (`Phase: hotfix`). |
| **Ebbing** | `/tideframe:ebbing` | Scheduled, behavior-preserving subtraction gated by `scripts/tide delta` (`net <= 0` including tests + strictly decreasing pre-registered inventories). |
| **Executable Workflow** | `plugins/tideframe/scripts/tide` | Deterministic `gate` (`HEAD^{tree}` attestations), linear `compose`, fail-closed local `--ff-only` `promote`, computed `delta`, and Git-only `stats`. |

## Core Foundations

- **[docs/PHILOSOPHY.md](docs/PHILOSOPHY.md)** — Worldview, three constants, six theses, declared biases, and falsification conditions.
- **[docs/profiles/greenfield-priors.md](docs/profiles/greenfield-priors.md)** — Optional personal greenfield engineering taste profile kept physically outside `plugins/tideframe/`.

## Local Quickstart (AGY CLI)

Symlink the plugin directory directly into AGY's local plugin discovery path so edits stay single-source:

```bash
rm -rf ~/.gemini/config/plugins/tideframe
ln -s "$PWD/plugins/tideframe" ~/.gemini/config/plugins/tideframe
agy plugin list --json
```

## Validation

- **GitHub CI (offline structural + behavioral tests)**:
  ```bash
  python3 -m py_compile scripts/validate.py plugins/tideframe/scripts/tide tests/*.py
  python3 scripts/validate.py
  python3 -m unittest discover -s tests -v
  ```
- **Local pre-release gate (includes platform `agy` validation)**:
  ```bash
  python3 plugins/tideframe/scripts/tide gate --tier release \
    --cmd "python3 -m py_compile scripts/validate.py plugins/tideframe/scripts/tide tests/*.py" \
    --cmd "python3 scripts/validate.py --require-agy" \
    --cmd "agy plugin validate plugins/tideframe --strict --json" \
    --cmd "python3 -m unittest discover -s tests -v"
  ```
