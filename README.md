# TideFrame

Modular AI-Native software evolution plugin repository built for cross-runtime portability (`agentskills.io` `SKILL.md` / `AGENTS.md`, Google Antigravity Plugin System `v1/plugin.json`, and Claude Code Marketplace manifests).

## Repository Layout

```text
TideFrame/
├── .claude-plugin/
│   └── marketplace.json               # Plugin catalog manifest (Manifest SSOT mirror)
├── .github/workflows/
│   └── validate.yml                   # Automated static, schema, and contract CI
├── docs/
│   ├── PHILOSOPHY.md                  # Constitutional ASD-STE100 philosophy & invariants
│   └── profiles/
│       └── greenfield-priors.md       # External 6-dimension greenfield engineering priors template
├── plugins/
│   └── tideframe/                     # Self-contained 11-file pure-Markdown/JSON plugin bundle
│       ├── plugin.json                # SemVer Manifest SSOT (0.3.2)
│       ├── README.md                  # Version-free architecture & porting guide
│       ├── rules/AGENTS.md            # Always-on invariants + 3-skill intent router
│       ├── references/                # 4 Portable Core references + 1 Thin Host Adapter:
│       │   ├── cognitive-addressing.md
│       │   ├── verification-axioms.md
│       │   ├── synthesis-kernel.md
│       │   ├── git-channels-and-gates.md
│       │   └── platform-agy.md
│       └── skills/                    # Three clock-aligned skills: rising, ebbing, promote
├── scripts/
│   └── validate.py                    # Zero-dependency repo-wide validator (Python 3 stdlib)
└── tests/
    ├── test_validate.py               # Hermetic contract tests for scripts/validate.py
    └── test_tideframe.py              # Architectural, zero-leakage & protocol-identifier guards
```

## Plugin Catalog

| Plugin | Version | Skills | Description | Path |
| --- | --- | --- | --- | --- |
| `tideframe` | `0.3.2` | `rising`, `ebbing`, `promote` | Dual-phase AI-Native software evolution framework uniting Cognitive Addressing, Axiomatic Verification, and three clock-aligned skills (rising, ebbing, promote) over tide/* Git channels, L0-L4 content-addressed tree-hash attestations, and zero-trust objective proof. | [plugins/tideframe](./plugins/tideframe/README.md) |

## Philosophy & External Engineering Priors

- **[docs/PHILOSOPHY.md](./docs/PHILOSOPHY.md)** — Controlled-terminology constitutional charter defining TideFrame's origin pillars, seven self-evolution invariants, and six external-engineering invariants (zero runtime context tax on target projects).
- **[docs/profiles/greenfield-priors.md](./docs/profiles/greenfield-priors.md)** — Opt-in six-dimension greenfield engineering priors template kept physically outside `plugins/tideframe/` so personal engineering taste never leaks into external target repositories.

## Migrating from `0.3.1` to `0.3.2`

- **Six Origin Pillars & Explicit Model Separation**: `docs/PHILOSOPHY.md` adds `Frontend Model` and `Backend Model` to §0 and upgrades §1 to Six Origin Pillars — strengthening Pillar 5 around non-enumerable creative human preferences (anti-mean-collapse) and adding Pillar 6 for vendor-agnostic control-plane vs. execution-plane model separation (with concrete tier mappings explicitly marked as replaceable host Heuristics).
- **Neutral Trade-Off Framing & Optional Backend Model Authorization**: `references/cognitive-addressing.md` adds concise, neutral, context-appropriate orientation labels for genuine Human-Preference trade-offs (forbidding mechanical naming templates, labels on trivial factual or Yes/No prompts, and biased phrasing) and permits optional per-role backend model authorization in Domain I contracts (defaulting to session-model inheritance).
- **Lean AGY Adapter & Fail-Closed Model Routing**: `references/platform-agy.md` adds read-only `run_workflow` fan-out, defers routine `swarm` hygiene to the active AGY native `swarm` skill while retaining TideFrame's three orthogonal overlays (single-unit roster, clean-room isolation carve-out, Turn-2+ silent autonomous closure), and enforces a fail-closed inherit default across all roles (including `monitor`) unless concrete target models are approved in the out-of-repo Domain I contract. The 11-file bundle layout and slash commands stay unchanged; refresh snapshot installs via `agy plugin install ./plugins/tideframe`.

## Migrating from `0.3.0` to `0.3.1`

- **Hotspot-Anchored Ebbing & AGM Retirement of `Cold Zone`**: `skills/ebbing/SKILL.md` is rebuilt onto the symmetric three-domain workflow (`Domain I -> Domain II -> Domain III`) anchored on Git-native evolutionary milestones (`Churn × Complexity`, co-change clusters, and `tide/quarantine/*` recurrence) or human-directed scope, governed by **Contract-Preserving Refinement (Predicate A)** and **7-Dimension Orthogonal Monotonic Entropy Reduction (D1–D7, Predicate B)** with independently recomputed before/after deltas. Legacy `Cold Zone` exclusion bash and unattended cron/sidecar schedules (`references/platform-agy.md` §5) are retired cleanly under AGM belief revision.
- **Symmetric Behavioral Test Discipline**: `references/verification-axioms.md` and `references/synthesis-kernel.md` pair the **Two-Edit Behavioral Test Litmus** (with an explicit structural guard carve-out and lexical proxy definition) with a contract-traceable assertion-edit boundary covering `rising`/`hotfix` approved contract changes, itemized One-Way Door `ebbing` D5 test purification, and `ebbing` D6 incidental scar removal.
- **Orthogonal Trigger Routing & Zero Layout Breakage**: `rules/AGENTS.md` and `skills/{rising,ebbing}/SKILL.md` route human-reported defect symptoms, failures, and external behavior changes to `rising`, and proactive or post-wave hotspot structural compaction within Predicate A to `ebbing`. The 11-file bundle layout, slash commands, and `tide/*` Git channels stay unchanged; refresh snapshot installs via `agy plugin install ./plugins/tideframe`.

## Migrating from `0.2.x` to `0.3.0`

- **Domain I Cognitive Addressing & Cross-Domain Axioms**: `plugins/tideframe` expands from 9 to 11 self-contained files by adding two Portable Core references (`references/cognitive-addressing.md` and `references/verification-axioms.md`) while preserving the exact three clock-aligned skills (`rising`, `ebbing`, `promote`). No slash-command or Git branch namespace changes are required.
- **Reversibility-Proportional Audit**: Interactive Domain I reviews now distinguish **One-Way Doors** (mandatory independent read-only blind audit + fail-closed/negative fault coverage) from **Two-Way Doors** (fast inline control-plane steelmanning, falsification, `Ablate ⊥ Harden`, and reuse verification).
- **Stronger Synthesis, Compaction & Preview Guards**: Domain II explicitly separates Single-Loop (`Rebutting Defeater`) local repair from Double-Loop (`Undercutting Defeater`) quarantine + clean-room re-addressing and blocks unauthorized test assertion weakening; `ebbing` adds characterization-first compaction, conservative static/dynamic reachability, and structural-fix-deletes-prose; Domain III adds shared-contract fingerprint `L3` consumer checks.
- **Refresh Snapshot Installs**: If you installed TideFrame via `agy plugin install ./plugins/tideframe`, re-run the install command to pull `0.3.0` (symlink installs pick up changes automatically).

## Migrating from `0.1.x` to `0.2.0`

- **Skill Split**: Replace `/tideframe:tideframe` with the three clock-aligned skills: `/tideframe:rising` (forward delivery & hotfixes), `/tideframe:ebbing` (cold-zone structural compaction), and `/tideframe:promote` (preview adjudication, `L4` promotion, and branch lifecycle). Natural-language requests continue auto-routing through `rules/AGENTS.md`.
- **Git Branch Namespace**: Active work units move from `topic/<id>` / `topic/ebbing-<id>` / `topic/hotfix-<id>` to `tide/rising/<id>`, `tide/ebbing/<id>`, and `tide/hotfix/<id>`. Intra-unit shards isolate under `tide/shards/<phase>/<id>-shard-<k>`, and suspended/forensic refs preserve phase under `tide/parked/<phase>/<id>` and `tide/quarantine/<phase>/<id>`. Rename any in-flight `0.1.x` branches before recomposing `preview`:
  ```bash
  git branch -m topic/<id> tide/rising/<id>
  git branch -m topic/hotfix-<id> tide/hotfix/<id>
  git branch -m topic/ebbing-<id> tide/ebbing/<id>
  ```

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
