# Stage 8: Acceptance, Handoff Contract, And Stable IDs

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

## 3. Depth Mode Exemption (`Explore`)
- **`Explore` mode:** Formal traceability tables and `validate-traceability.py` are **exempt**. Hand off the 1-page flow, clickable/static prototype, and a short 1-Screen Review Brief listing open assumptions. Only run `validate-traceability.py` once the user promotes the work to `Lite` or `Full`.
- **`Lite` / `Full` / `Incremental` mode:** Complete Section 4 below before claiming completion.

## 4. Acceptance & Automated Validation
Fill `acceptance-report.md` (and `design-qa.md` when a visual standard applies) using one row per `REQ`/`AC` pair:
- `passed` (`通过`): backed by concrete artifact or runtime evidence.
- `deferred` (`延后`) / `N/A`: MUST cite a recorded `DEC-*` in `Notes`.
- `failed` (`失败`) / `blocked` (`阻塞`): prevents `Overall result: Completed`; report exact blocker and affected scope.

`scripts/validate-traceability.py` accepts both English and Chinese column headers and status values. Run the mandatory consistency check before handoff:
```bash
python3 scripts/validate-traceability.py \
  --requirements requirements-analysis.md \
  --spec prototype-spec.md \
  --acceptance acceptance-report.md \
  --no-visual-target   # or --design-qa design-qa.md
```
Do not report completion until `result=passed` (or explicitly report every failing check and blocker).
