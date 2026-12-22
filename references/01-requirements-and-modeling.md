# Stage 1–4: Requirements, Modeling, And Flows

Load ONLY during Stages 1–4. Consolidate all outputs into `requirements-analysis.md` using [assets/delivery-templates/requirements-analysis.md](../assets/delivery-templates/requirements-analysis.md).

## 1. Evidence, Framing & Anti-Hallucination Guardrails
- Before drafting tables, restate the business problem and core boundary in 2–3 plain sentences so framing mistakes surface immediately.
- Record inputs in the Source Register (`SRC-*`) with precedence: user confirmations > confirmed business docs > existing system behavior > visual references > AI assumptions (`ASM-*`).
- **No invented approval workflows:** Never infer multi-step approvals, countersigns, or audit workflows merely from generic verbs like "manage", "submit", or "publish". Only model an approval step when explicitly supported by evidence or confirmed by the user; otherwise flag as `ASM-*` or `OQ-*`.
- Never silently promote an unconfirmed screenshot label or AI guess into a confirmed requirement; tag it as `ASM-*` and hoist it to Section 1 of `requirements-analysis.md`.

## 2. Requirements & Scope
- Assign stable atomic IDs (`REQ-001`, ...). Every `REQ` MUST have an explicit `Scope decision` (`included`, `deferred`, or `out of scope`) so `scripts/validate-traceability.py` can verify coverage.
- Priority (`P0` core blocker, `P1` key improvement, `P2` edge case) is separate from scope authorization.
- Record every confirmed scope deferral, boundary rule, or user decision as a real `DEC-*` row in Section 1.3 (`validate-traceability.py` rejects fabricated `DEC-*` references).
- In **Lite** mode, skip separate User Story cards unless multi-actor narratives genuinely clarify intent.

## 3. Roles, States, And Operations
- Define `ROLE-*` only from evidence or user confirmation; specify visible data scope and exception ownership. Every `ROLE-*` cited in `ACT` transitions must exist in the `ROLE` table.
- Give every canonical `STATE-*` an owner, legal exit (unless terminal), and explicit transitions (`ACT-*`).
- Keep `reject`, `return`, `cancel`, `void`, and `resubmit` distinct. Mark destructive or irreversible actions as requiring confirmation.

## 4. Business Flows
- Describe the main flow and critical exception/reverse branches (`FLOW-*`).
- Every node maps to a `STATE-*` and every edge maps to an `ACT-*`. Ensure text transitions and any diagrams agree.

## Exit Gate (Stages 1–4)
- No open blocking `OQ-*` on `included` requirements and no unconfirmed `ASM-*` left unreviewed.
- Present the **1-Screen Human Review Brief** (with `ASM`s and `OQ`s hoisted to the top) and get user sign-off before Stage 5.
