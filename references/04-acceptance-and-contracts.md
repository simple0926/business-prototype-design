# Stage 8: Independent Verification, Handoff Contract, And Stable IDs

Load ONLY during Stage 8 (or when validating cross-stage handoffs).

## 1. Unified Stable ID Contract (`business-prototype-handoff/1.1.0`)
Preserve IDs across edits; never renumber confirmed IDs to close gaps.

| Prefix | Meaning |
|---|---|
| `SRC-*` | Source or evidence item |
| `US-*` | User story (optional in Lite mode) |
| `REQ-*` | Atomic requirement |
| `ROLE-*` | Actor or role |
| `STATE-*` | Canonical business state |
| `ACT-*` | User or system operation / transition |
| `FLOW-*` | Main flow or exception subflow |
| `PAGE-*` | Page or dialog |
| `AC-*` | Observable acceptance criterion (`visual` or `runtime`) |
| `DEC-*` | Confirmed decision (scope, deferral, visual target, deviation) |
| `ASM-*` | AI assumption awaiting human confirmation |
| `OQ-*` | Open question (`Blocking: yes/no`, `Status: open/answered`) |
| `QA-*` | Visual or functional review finding |

## 2. Artifact Header
Every delivery template in `assets/delivery-templates/` starts with YAML frontmatter containing: `handoff_contract: business-prototype-handoff/1.1.0`, `stage`, `artifact`, `status` (`draft | ready | blocked`), `baseline_version`, `inputs`, `unresolved`, `next_stage`.
- Before declaring completion, set `status: ready` and ensure `unresolved: []` (`validate-traceability.py` blocks `status: blocked` or non-empty `unresolved`).

## 3. Depth Mode Exemption (`Explore`)
- **`Explore` mode:** Formal traceability tables and `validate-traceability.py` are **exempt**. Hand off the 1-page flow, clickable/static prototype, runtime check status, and a short 1-Screen Review Brief listing open assumptions. Only run `validate-traceability.py` once promoted to `Lite` or `Full`.
- **`Lite` / `Full` / `Incremental` mode:** Complete Sections 4 and 5 below before claiming completion.

## 4. Independent Adversarial Falsification Review (Layered Degradation)
Do not let the same drafting context casually rubber-stamp its own work. Actively try to **falsify** "Completed" across non-happy paths: unauthorized role access, invalid/boundary inputs, expired or terminal states, empty states, and missing reverse-flow handling.

- **Tier 1 (Preferred — Subagent available):** Spawn a fresh, **read-only** subagent with `requirements-analysis.md`, `prototype-spec.md`, and the actual prototype artifact. Instruct it to act as a skeptical Engineer + QA trying to break the spec and prototype, keeping only concrete, reproducible counterexamples (`QA-*`). Fix valid findings and re-verify before sign-off.
- **Tier 2 (Honest Degradation — Single-agent runtime):** If your host cannot spawn subagents, execute a dedicated falsification pass checking at least 3 concrete failure vectors (role violation, boundary/empty input, illegal state transition) and explicitly note `"Adversarial review: single-agent fallback (no isolated subagent available)"` in Section 3 of `acceptance-report.md`.

## 5. Acceptance & Automated Validation
Fill `acceptance-report.md` (and `design-qa.md` when a visual standard applies) using one row per `REQ`/`AC` pair:
- `passed` (`通过`): backed by concrete artifact or runtime evidence (any backticked local file path such as `` `prototype.html` `` or `` `screenshots/ac-001.png` `` is checked on disk by `validate-traceability.py`).
- `deferred` (`延后`) / `N/A`: MUST cite a real `DEC-*` recorded in `requirements-analysis.md`.
- `failed` (`失败`) / `blocked` (`阻塞`): prevents `Overall result: Completed`; report exact blocker and affected scope.

`scripts/validate-traceability.py` enforces English & Chinese headers/values, YAML frontmatter status, `ASM` confirmation, real `DEC` existence, `ROLE`/`PAGE` reference integrity, `REQ -> AC -> Acceptance` coverage, blocking `OQ` closure, and local evidence path existence:
```bash
python3 scripts/validate-traceability.py \
  --requirements requirements-analysis.md \
  --spec prototype-spec.md \
  --acceptance acceptance-report.md \
  --no-visual-target   # or --design-qa design-qa.md
```
Do not report completion until `result=passed` (and runtime status is either `verified` or explicitly disclosed as `unverified_missing_runtime` with reason).
