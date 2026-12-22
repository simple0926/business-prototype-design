# Stage 5: Page Specification

Load ONLY during Stage 5. Output `prototype-spec.md` using [assets/delivery-templates/prototype-spec.md](../assets/delivery-templates/prototype-spec.md).

## 1. Page & Dialog Inventory
- Assign stable IDs (`PAGE-001`, ...) to every in-scope page and dialog, mapping each to its supporting `REQ-*`, primary `ROLE-*`, entry/exit, and status context.
- Every `PAGE-*` referenced in Section 4 (`AC-*`) MUST exist in this inventory (`validate-traceability.py` enforces page reference integrity).

## 2. Lean Field & Interaction Rules
- **Lite mode (default):** Document only fields, controls, requiredness, validation/default rules, visibility/editability conditions, and linked `REQ-*` (8 columns max). Omit empty boilerplate rows.
- **Full mode:** Add persistence scope, repeat-click/idempotency, audit logging, and cross-surface correspondence tables only when the business domain requires them.
- Always cover key page states: Normal, Empty, Error, and Permission Denied (mark AI-proposed states as `ASM-*`).

## 3. Observable Acceptance Criteria (`AC-*`)
- Every `included` `REQ-*` MUST map to at least one `AC-*` in the Acceptance Criteria table.
- **Test observable behavior, not implementation:** Write each `AC-*` as concrete user-visible input, action, and resulting state/feedback (including key boundary and rejection cases)—never vague prose like "works smoothly".
- Classify every `AC-*` under `Verification (visual / runtime)` as either `visual` (verifiable via rendered image) or `runtime` (requires interactive execution). Split criteria that need both.
- This exact table structure is validated by `scripts/validate-traceability.py`.

## Exit Gate (Stage 5)
- Every `included` `REQ-*` has at least one observable `AC-*`.
- Present the **1-Screen Human Review Brief** highlighting high-risk UX/validation assumptions and 2–3 Dev Pushback checks before Stage 6. Once the user confirms, proceed autonomously through Stages 6–8 without pausing on reversible build/QA steps.
