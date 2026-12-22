# business-prototype-design (v0.6.0)

把零散的需求描述、产品截图、聊天记录或旧原型，整理成**能拍板的业务流程、清爽的页面说明、真跑过的离线原型，以及经过脚本 + 浏览器运行态 + 独立挑刺三重质检的验收报告**。

> **一句话讲清它解决什么问题**：  
> 以前让 AI 写需求做原型，要么吐出几千字十几列的大表格让你没法审，要么嘴上喊“已完成”但打开原型白屏、漏状态、偷偷编造决策号。  
> **v0.6.0 的核心原则：业务高杠杆拍板必停（给你 <=20 行一屏速审卡），拍板后构建、离线打包、真实浏览器运行态实测与独立对抗挑刺全自动跑通，拿着真证据交差。**

支持 **Claude Code、OpenAI Codex、Cursor、Antigravity** 等所有支持 `SKILL.md` 的 AI 工具 · [下载最新 Release ZIP](https://github.com/simple0926/business-prototype-design/releases/latest) · [查看 v0.6.0 更新日志](RELEASE_NOTES.md)

---

## 它到底好在哪？

1. **业务拍板必停，工程质检一口气跑完（1 屏速审卡 + 无阻塞闭环）**  
   - 需要拍板范围、高风险假设（`ASM`）和阻断问题（`OQ`）时，AI 必须先输出一张不超过 20 行的“一屏重点卡”（带 A/B 推荐选项，回个 `1A 2B` 就能拍板）。
   - 一旦拍板，写原型 → 离线打包 → 真实浏览器冒烟 → 独立挑刺找反例 → 修到绿灯，全自动一口气跑完再交差，不再反复打断你。
2. **大活小活分开干，不搞一刀切（4 种深度模式）**  
   - **Explore（快速摸底）**：老板刚提想法、今天要对齐方向 → 1 页主流程 + 可点原型，**跳过重表格和追溯脚本**，方向定了再补文档。
   - **Lite（日常默认）**：普通需求迭代 → 精简需求分析 + 8 列字段表 + 原型 + 精简验收单，刚好够用不啰嗦。
   - **Full（正式评审）**：跨部门多角色复杂流程 → 完整文档、用户故事卡、视觉走查全套配齐。
   - **Incremental（改旧原型）**：只在原文件上改受影响部分，聊天里只报 **Diff**（改了哪些 ID、影响哪几页），不重写好好的旧页面。
3. **三重真质控，杜绝“假绿灯”（分层降级、绝不假通过）**

   | 质控层 | 工具 / 机制 | 解决什么问题 | 依赖与降级策略 |
   | :--- | :--- | :--- | :--- |
   | **静态语义校验** | `scripts/validate-traceability.py` | 查 `REQ -> AC -> 验收` 覆盖、未确认 `ASM`、编造的 `DEC-*`、YAML `status: blocked`/`unresolved`、`ROLE`/`PAGE` 跨文档存在性、本地证据文件存在性（中英文无空格均兼容） | 仅需 Python 3，**零第三方依赖** |
   | **离线打包与静态检查** | `scripts/build-standalone.mjs`<br>`scripts/validate-standalone-html.py` | 幂等内联单/多文件本地资源，拦截外链、`preconnect`、行内 `style="url(...)"`、外网 `fetch()/XHR`、漏打包 ES Module | 仅需 Node.js + Python 3，**零第三方依赖** |
   | **浏览器运行态冒烟** | `scripts/verify-prototype-runtime.py` | 无头 Chromium 以 `file://` 真实打开原型，验证非白屏、0 `console.error`、0 `pageerror`、0 外网请求，支持 `--click` 与 `--screenshot` 截图取证 | 可选 Playwright；缺环境返回退出码 `3` 并标 `unverified`，**绝不假通过** |
   | **独立对抗挑刺** | Stage 8 只读对抗反证机制 | 写审分离，针对越权、空态、边界输入、非法状态流转和脑补审批流找可复现反例 | 有子代理时启用全新只读代理；单代理环境诚实降级为强制反证清单并明示 |

4. **省上下文，不跑偏**  
   主 `SKILL.md` 仅 54 行，做到哪个阶段才懒加载对应的 `references/` 指南，长对话不易遗忘规则。

---

## 怎么安装？（30 秒搞定）

### 方式一：下载 Release 压缩包（最省事）
前往 [Releases 页面](https://github.com/simple0926/business-prototype-design/releases/latest) 下载 `business-prototype-design-v0.6.0.zip` 并解压，把 `business-prototype-design` 文件夹放进你常用工具的 skills 目录（确保 `SKILL.md` 在文件夹第一层）：

- **Claude Code**：`~/.claude/skills/business-prototype-design`（或项目目录 `.claude/skills/`）
- **OpenAI Codex**：`~/.codex/skills/business-prototype-design`
- **Cursor / Antigravity / 其他工具**：放进对应的全局或工作区 `skills/` 目录

### 方式二：Git Clone
```bash
git clone https://github.com/simple0926/business-prototype-design.git ~/.claude/skills/business-prototype-design
```
*(按你使用的工具替换目标路径即可。)*

### 可选：开启真实浏览器运行态实测
核心静态脚本 100% 零依赖；如果你想启用无头浏览器运行态冒烟与截图取证，额外执行一次即可：
```bash
pip install playwright && python3 -m playwright install chromium
```

---

## 怎么用？

装好后直接说人话，不需要背命令：

- **日常迭代（默认 Lite 模式）**：  
  > 用 `business-prototype-design` 帮我整理这份报销审批需求：先给我一屏重点卡片确认边界和风险假设，我拍板后再一口气做完离线 HTML 原型、运行态实测和对抗挑刺验收。
- **老板催着看方向（Explore 模式）**：  
  > 用 `business-prototype-design` 的 Explore 模式，根据这张白板截图先给我画个主流程和可点原型，不用写大表格。
- **改旧原型（Incremental 模式）**：  
  > 用 `business-prototype-design` 的增量模式，把报销退回改成“必须填 5 个字以上原因”，原地更新文档和原型，最后只告诉我改了哪些地方。

---

## 10 秒体验内置示例

仓库自带完整的“费用报销审批”样例（[`examples/expense-approval/`](examples/expense-approval/)），可直接双击打开 `prototype.html` 切换角色体验，也可以在终端跑全套质检与 14 项自动化测试：

```bash
# 1. 语义与追溯一致性校验（零依赖）
python3 scripts/validate-traceability.py \
  --requirements examples/expense-approval/requirements-analysis.md \
  --spec examples/expense-approval/prototype-spec.md \
  --acceptance examples/expense-approval/acceptance-report.md \
  --no-visual-target

# 2. 离线单文件静态依赖校验（零依赖）
python3 scripts/validate-standalone-html.py \
  examples/expense-approval/prototype.html

# 3. 真实浏览器运行态冒烟校验（有 Playwright 实测，缺失则诚实降级）
python3 scripts/verify-prototype-runtime.py \
  examples/expense-approval/prototype.html \
  --require-text "费用报销审批工作台"

# 4. 运行 14 项自动化回归测试
python3 -m unittest discover -s tests -v
```

---

## 文件结构

```text
business-prototype-design/
├── SKILL.md                        # 主说明书（54 行极简渐进披露总控）
├── references/                     # 4 份分阶段懒加载操作指南
├── assets/delivery-templates/      # 5 份统一契约 (1.1.0) 精简交付模板
├── scripts/                        # 4 个确定性脚本（追溯校验 / 幂等打包 / 静态检查 / 运行态冒烟）
├── examples/expense-approval/      # 开箱即看的报销审批全套样例（含可点原型）
├── tests/test_scripts.py           # 14 项自动化回归测试
├── RELEASE_NOTES.md                # v0.6.0 更新说明
└── agents/openai.yaml              # 展示元数据配置（可选）
```

## 适用边界（它不做什么）

这个 Skill 只管**把业务规则理清、把原型做对、把质检验实**；不管生产环境技术选型、后端接口架构、数据库物理建表，也不做研发排期。

## 许可

[MIT](LICENSE)
