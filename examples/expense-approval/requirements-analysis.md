---
handoff_contract: business-prototype-handoff/1.1.0
stage: requirements
artifact: requirements-analysis
status: ready
baseline_version: v0.1
inputs:
  - "PM 口述需求：员工在线提交报销单，主管审批或退回，财务终审打款"
unresolved: []
next_stage: specification
---

# Requirements Analysis — Expense Approval (Lite Example)

## 1. Executive Review & Risks (Read This First)

- Objective: 跑通“员工提交报销单 -> 部门主管审批/退回 -> 财务确认打款”的核心业务闭环。
- Depth mode: Lite
- Business source of truth: PM 口述需求 + 本次确认决策 (`DEC-001`, `DEC-002`)
- Visual source of truth: 无既有设计稿（采用轻量干净的后台管理表格 + 抽屉样式）

### 1.1 Assumptions to Confirm (`ASM`)

| ASM | AI Assumption | Impact if Wrong | Status (confirmed / to confirm) |
|---|---|---|---|
| ASM-001 | 单笔报销金额 > 0 且 <= 50,000 元，超过上限需线下走特批 | 金额校验规则与大额审批流分支会变化 | confirmed |
| ASM-002 | 仅“草稿”和“已退回”状态的报销单允许发起人编辑并重新提交 | 审批中篡改金额会引发财务合规风险 | confirmed |

### 1.2 Open Questions (`OQ`)

| OQ | Question | Blocking (yes / no) | Status (open / answered) | Affects | Owner |
|---|---|---|---|---|---|
| OQ-001 | 主管退回时是否必须填写退回原因？ | yes | answered | REQ-002 | PM |

### 1.3 Confirmed Decisions (`DEC`)

| DEC | Date | Confirmed Rule | Affects |
|---|---|---|---|
| DEC-001 | 2026-12-14 | 退回操作强制要求填写非空原因（>= 5 字）；审批通过无需必填意见。 | REQ-002 |
| DEC-002 | 2026-12-14 | 批量导出 Excel 财务明细延后至二期，本期原型不包含导出交互。 | REQ-004 |

## 2. Sources (`SRC`)

| SRC | Source | Authority / Precedence | Notes |
|---|---|---|---|
| SRC-001 | PM 确认需求与本轮决策记录 | High (confirmed) | 覆盖报销提交、主管审批/退回、财务确认 |

## 3. Atomic Requirements & Scope (`REQ`)

Scope decision values: `included` / `deferred` / `out of scope`.

| REQ | Priority | Requirement (Actor + Action + Rule + Result) | Scope decision | Source | DEC / OQ |
|---|---|---|---|---|---|
| REQ-001 | P0 | 员工（`ROLE-001`）填写事由、费用类型与有效金额（>0 且 <=50000）并提交，系统创建状态为 `STATE-PENDING` 的报销单 | included | SRC-001 | |
| REQ-002 | P0 | 部门主管（`ROLE-002`）对待审批报销单执行通过（进入 `STATE-APPROVED`）或退回（必填 >=5 字原因，进入 `STATE-RETURNED`） | included | SRC-001 | DEC-001, OQ-001 |
| REQ-003 | P0 | 财务（`ROLE-003`）对已批准单据执行确认打款（进入终态 `STATE-PAID`），非授权角色不可见操作按钮 | included | SRC-001 | |
| REQ-004 | P1 | 财务按月批量导出报销台账为 Excel 文件 | deferred | SRC-001 | DEC-002 |

## 4. Roles & Data Scope (`ROLE`)

| ROLE | Name | Responsibility & Data Scope | Permitted Actions | Source |
|---|---|---|---|---|
| ROLE-001 | 员工（申请人） | 仅查看本人提交的报销单 | `ACT-001` 提交 / 重新提交 | SRC-001 |
| ROLE-002 | 部门主管 | 查看本部门全部报销单 | `ACT-002` 审批通过、`ACT-003` 退回修改 | SRC-001 |
| ROLE-003 | 财务出纳 | 查看已批准及已打款报销单 | `ACT-004` 确认打款 | SRC-001 |

## 5. States & Transitions (`STATE` / `ACT`)

| ACT | Operation | Actor (ROLE) | From STATE | Guard / Condition | To STATE | Side Effects | REQ |
|---|---|---|---|---|---|---|---|
| ACT-001 | 提交报销单 | ROLE-001 | `STATE-DRAFT` / `STATE-RETURNED` | 事由非空且 `0 < 金额 <= 50000` | `STATE-PENDING` | 生成单号、记录提交时间 | REQ-001 |
| ACT-002 | 审批通过 | ROLE-002 | `STATE-PENDING` | 当前为部门主管角色 | `STATE-APPROVED` | 写入审批日志 | REQ-002 |
| ACT-003 | 退回修改 | ROLE-002 | `STATE-PENDING` | 退回原因长度 >= 5 字 | `STATE-RETURNED` | 保留退回原因供申请人查看 | REQ-002 |
| ACT-004 | 确认打款 | ROLE-003 | `STATE-APPROVED` | 二次确认弹窗已确认 | `STATE-PAID` | 锁定为终态，不可再操作 | REQ-003 |

## 6. Core Flows & Exceptions (`FLOW`)

- **FLOW-001 (Main Flow):** `STATE-DRAFT` --(`ACT-001`)--> `STATE-PENDING` --(`ACT-002`)--> `STATE-APPROVED` --(`ACT-004`)--> `STATE-PAID`
- **Exceptions:** 主管执行 `ACT-003` 退回至 `STATE-RETURNED`，员工修正后可再次触发 `ACT-001` 重提；非授权角色访问他人审批按钮时展示只读权限提示。
