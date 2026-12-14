---
handoff_contract: business-prototype-handoff/1.1.0
stage: specification
artifact: prototype-spec
status: ready
baseline_version: v0.1
inputs:
  - requirements-analysis.md
unresolved: []
next_stage: build
---

# Prototype Specification — Expense Approval

## 1. Scope & Visual Target

- Primary user outcome: 角色切换后可完整演示报销单提交、主管审批/退回与财务确认打款闭环。
- Included actors & journeys: `ROLE-001`（员工）、`ROLE-002`（部门主管）、`ROLE-003`（财务出纳）覆盖 `FLOW-001` 与退回异常分支。
- Selected visual target: 离线轻量企业后台风格（系统字体栈、无外链资源）。

## 2. Page & Dialog Inventory (`PAGE`)

| PAGE | Name | Type (page / dialog) | Actor | Entry / Exit | Linked REQ |
|---|---|---|---|---|---|
| PAGE-001 | 报销单工作台（列表 + 新建表单） | page | ROLE-001, ROLE-002, ROLE-003 | 默认首页 / 打开详情抽屉 | REQ-001, REQ-002, REQ-003 |
| PAGE-002 | 报销单审批与退回弹窗 | dialog | ROLE-002, ROLE-003 | 点击单据操作按钮 / 完成后关闭 | REQ-002, REQ-003 |

## 3. Page Rules

### PAGE-001 报销单工作台

- Scenario & layout regions: 顶部角色切换栏（演示态）、状态筛选栏、左侧新建/重提表单（仅员工可用）、右侧单据台账表。
- Key states: Normal（带 Mock 单据）、Empty（筛选无结果空态）、Error（金额 <= 0 或 > 50000 行内报错）、Permission Denied（非员工角色隐藏或禁用新建表单并提示）。

#### Fields & Validation (Lite: 8 columns)

| Field | Control | Required | Default / Validation | Editable / Visible When | REQ | Source / ASM | Status |
|---|---|---|---|---|---|---|---|
| 报销事由 | Text input | Yes | 2–50 字符 | `ROLE-001` 新建或重提 | REQ-001 | SRC-001 | confirmed |
| 费用类型 | Select | Yes | 默认“差旅交通” | `ROLE-001` 新建或重提 | REQ-001 | SRC-001 | confirmed |
| 报销金额（元） | Number input | Yes | `0 < 金额 <= 50000` | `ROLE-001` 新建或重提 | REQ-001 | ASM-001 | confirmed |

### PAGE-002 报销单审批与退回弹窗

- Scenario & layout regions: 展示单号、金额、当前状态与操作区；退回需输入原因，财务打款需二次确认。
- Key states: Normal、Error（退回原因少于 5 字拦截提交）、Permission Denied（非当前环节角色仅只读）。

#### Actions

| Action | Visible / Disabled When | Confirmation & Checks | Success Next State | Failure Handling |
|---|---|---|---|---|
| 审批通过 (`ACT-002`) | `ROLE-002` 且 `STATE-PENDING` | 直接提交 | `STATE-APPROVED` | 提示状态已变更 |
| 退回修改 (`ACT-003`) | `ROLE-002` 且 `STATE-PENDING` | 原因长度 >= 5 字 | `STATE-RETURNED` | 红色行内报错，保留输入 |
| 确认打款 (`ACT-004`) | `ROLE-003` 且 `STATE-APPROVED` | 二次确认勾选/点击 | `STATE-PAID` | 取消则返回列表 |

## 4. Acceptance Criteria (`AC`)

Mark `Verification (visual / runtime)` as `visual` or `runtime`. Every `included` REQ must appear here.

| AC | REQ | Verification (visual / runtime) | Observable Criterion | Page / Element |
|---|---|---|---|---|
| AC-001 | REQ-001 | runtime | 员工输入有效事由与金额后提交，列表新增一条 `待审批` 单据；金额超出 `50000` 时阻止提交并展示行内错误 | PAGE-001 |
| AC-002 | REQ-002 | runtime | 主管对待审批单据点“退回”且原因不足 5 字时被拦截；填写 >= 5 字原因后状态变为 `已退回` 并展示原因；点“通过”后变为 `已批准` | PAGE-002 |
| AC-003 | REQ-003 | runtime | 切换至财务角色后可对 `已批准` 单据执行二次确认打款并进入终态 `已打款`；非财务角色不可见打款按钮 | PAGE-001, PAGE-002 |
