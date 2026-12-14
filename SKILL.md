---
name: business-prototype-design
description: Turn fragmented PM requirements, screenshots, or existing prototypes into confirmed business flows, lean page specs, interactive or static prototypes, and script-verified acceptance reports. Separates machine-verified traceability from 2-minute human risk review so PMs never drown in bloated AI documents. 适用于将零散业务需求、截图或旧原型转化为业务流程、轻量页面规格、交互/离线 HTML 原型与脚本校验验收报告。Do NOT use for production architecture, backend/API implementation, physical database design, or sprint delivery planning.
---

# Business Prototype Design

Orchestrate an end-to-end business-software prototype from raw inputs to verified delivery without burying the user in unreadable tables.

## Core Philosophy

- **Machine checks consistency; human only reviews risk.** Run `scripts/validate-traceability.py` (supports both English and Chinese headers/values) and `scripts/validate-standalone-html.py` for ID links, coverage, and offline integrity. Never ask the user to eyeball 15-column tables for mechanical consistency.
- **1-Screen Human Review Brief before every gate.** Never hand the user a 3,000-word file and ask "please confirm." Always present a compact Review Brief in chat first.
- **Lazy-load references by stage.** Read ONLY the reference file for the active stage to keep context sharp and prevent rule drift.

## Choose Depth Mode First

Select the lightest mode that fits the user's request (default to `Lite` when unspecified):

| Mode | When to use | Required artifacts |
|---|---|---|
| **Explore** | Early boss/PM idea, rough screenshot, or quick alignment needed today | 1-page flow + clickable or static prototype; skips formal traceability tables and `validate-traceability.py` until promoted to `Lite` |
| **Lite** (default) | Everyday feature iteration or medium module | Lean `requirements-analysis.md`, lean `prototype-spec.md`, prototype, delivery, lean `acceptance-report.md` |
| **Full** | Complex multi-role workflow, formal sign-off, or audit-heavy release | Full templates including optional `user-story-cards.md` and `design-qa.md` |
| **Incremental** | Modifying an existing prototype or baseline | Update affected files in place; report **Diff-only** impact in chat |

## Stage Sequence & Lazy Loading

Start from the earliest unmet gate and reuse valid confirmed artifacts. Show a compact 8-stage progress board (`✓`, `▶`, `⏸`, `○`, `—`) only when starting, blocking, passing a gate, or finishing.

1. **Stages 1–4 (Evidence, Requirements, Modeling, Flows)** -> Read ONLY [references/01-requirements-and-modeling.md](references/01-requirements-and-modeling.md). Output: `requirements-analysis.md`.
2. **Stage 5 (Page Specification)** -> Read ONLY [references/02-page-specification.md](references/02-page-specification.md). Output: `prototype-spec.md`.
3. **Stages 6–7 (Prototype Build & Delivery Packaging)** -> Read ONLY [references/03-prototype-and-delivery.md](references/03-prototype-and-delivery.md). Output: interactive prototype (or offline HTML) or static images.
4. **Stage 8 (Verification & Handoff)** -> Read ONLY [references/04-acceptance-and-contracts.md](references/04-acceptance-and-contracts.md). Output: `acceptance-report.md` (+ `design-qa.md` if visual target applies) verified by `scripts/validate-traceability.py` (exempt in `Explore` mode).

## Mandatory 1-Screen Human Review Brief

Whenever a stage needs user confirmation (or before moving from specs to prototype build), output this compact brief in chat (**<= 20 lines**) instead of dumping full documents:

1. **Core Scope (max 3 bullets):** What is in, what is explicitly out.
2. **Top Risky Assumptions (`ASM`):** AI-inferred rules ranked by blast radius if wrong.
3. **Blocking Decisions (`OQ`):** At most 3 highest-impact questions with recommended `A / B` options so the user can reply `1A 2B`.
4. **Dev Pushback Self-Check:** 2–3 logic gaps or edge cases an engineer/QA would immediately challenge in a review meeting.
5. **Automated Check Status:** Result of traceability/HTML scripts when applicable.

## Incremental Revision Rule (Diff-Only)

When editing an existing baseline or prototype:
- Inspect current files first; never regenerate unaffected sections.
- In chat, report **only the Diff**: modified IDs (`REQ`/`STATE`/`PAGE`/`AC`), impacted pages, and regression checks run.

## Scope Boundary

Keep production tech stack, physical DB schemas, system architecture, and sprint planning out of this skill. Record only functional rules and interaction constraints needed for an unambiguous prototype.
