# business-prototype-design (v0.5.1)

把零散的需求描述、产品截图、聊天记录或旧原型，直接整理成**能拍板的业务流程、清爽的页面说明、能点的离线原型，以及脚本自动核对过的验收报告**。

> **一句话讲清它解决什么问题**：  
> 以前让 AI 写需求做原型，AI 动不动吐出几千字、十几列的大表格，产品经理根本来不及逐行看，最后还是不敢拍板。  
> 这个 Skill 的做法很简单——**查漏补缺这种累活交给脚本跑，你只需要花 2 分钟看一屏重点、拍板高风险问题就行。**

支持 **Claude Code、OpenAI Codex、Cursor、Antigravity** 等所有支持 `SKILL.md` 的 AI 编程/办公工具。

---

## 它到底好在哪？

1. **不再拿几千字文档糊你一脸（1 屏速审卡）**  
   每到需要你确认的节点，AI 必须先在聊天里给你一张不超过 20 行的“重点卡片”：
   - 这次到底做什么、不做什么
   - AI 自己脑补了哪些高风险规则（错了后果最严重的排最前面）
   - 最多 3 个必须你拍板的选择题（给出 A/B 推荐项，你回个 `1A 2B` 就行）
   - 提前替你想好：研发和测试评审时会怼哪几个边界漏洞
2. **大活小活分开干，不搞一刀切（4 种模式）**  
   - **Explore（快速摸底）**：老板刚拍脑袋提个想法、今天就要对齐方向 → 只出 1 页主流程 + 可点原型，**跳过所有重表格和校验脚本**，方向定了再补文档。
   - **Lite（日常默认）**：普通需求迭代 → 精简版需求分析 + 8 列字段表 + 原型 + 精简验收单，刚好够用不啰嗦。
   - **Full（正式评审）**：跨部门多角色复杂审批 → 完整文档、用户故事卡、视觉走查全套配齐。
   - **Incremental（改旧原型）**：只在原文件上动需要改的地方，聊天里只告诉你**改了哪几项、影响哪几个页面**，绝不把好好的旧页面重写一遍。
3. **核对漏项交给脚本，不怕 AI 嘴上说“没问题”**  
   - 自带 Python 校验脚本：自动核对“答应要做的需求有没有写验收标准、有没有漏测、延后需求有没有留决策记录、阻塞问题关没关”，**中英文表头和状态都认**。
   - 自带离线打包与检查脚本：把原型打成一个双击就能打开的离线 HTML，自动检查有没有偷偷连外网字体/CDN 或漏打包的本地图片，发给老板或客户断网也能直接看。
4. **省上下文，不跑偏**  
   主规则只有约 60 行，做到哪个阶段才读哪一份参考指南，AI 不容易越写越乱、忘掉前面定好的规矩。

---

## 怎么安装？（30 秒搞定）

把整个 `business-prototype-design` 文件夹放进你常用工具的 skills 目录里（确保 `SKILL.md` 在文件夹第一层）：

- **Claude Code**：放进 `~/.claude/skills/business-prototype-design`（或项目目录 `.claude/skills/`）
- **OpenAI Codex**：放进 `~/.codex/skills/business-prototype-design`
- **Cursor / Antigravity / 其他工具**：放进对应的全局或工作区 `skills/` 目录

---

## 怎么用？

装好后直接说人话就行，不需要背特殊命令：

- **日常迭代（默认 Lite 模式）**：  
  > 用 `business-prototype-design` 帮我整理这份报销审批需求：先给我一屏重点卡片确认边界和风险假设，我拍板后再出能点的离线 HTML 原型。
- **老板催着看方向（Explore 模式）**：  
  > 用 `business-prototype-design` 的 Explore 模式，根据这张白板截图先给我画个主流程和可点原型，不用写大表格。
- **改旧原型（Incremental 模式）**：  
  > 用 `business-prototype-design` 的增量模式，把报销退回改成“必须填 5 个字以上原因”，原地更新文档和原型，最后只告诉我改了哪些地方。

---

## 10 秒体验内置示例（零额外依赖）

仓库里放了一套完整的“费用报销审批”真实样例（[`examples/expense-approval/`](examples/expense-approval/)），你可以直接双击打开里面的 `prototype.html` 点一点体验，也可以在终端跑一下校验脚本（只需要电脑自带的 Python 3 和 Node.js，不用 `pip install` 也不用 `npm install`）：

```bash
# 1. 自动核对样例的需求、页面规格和验收报告有没有漏项
python3 scripts/validate-traceability.py \
  --requirements examples/expense-approval/requirements-analysis.md \
  --spec examples/expense-approval/prototype-spec.md \
  --acceptance examples/expense-approval/acceptance-report.md \
  --no-visual-target

# 2. 自动检查样例原型是不是真的 100% 离线可打开
python3 scripts/validate-standalone-html.py \
  examples/expense-approval/prototype.html

# 3. 跑一遍自带的 8 项自动化测试
python3 -m unittest discover -s tests -v
```

---

## 文件里都有什么？

```text
business-prototype-design/
├── SKILL.md                        # 主说明书（给 AI 看的总指挥）
├── references/                     # 4 份分阶段操作指南（用到哪步读哪步）
├── assets/delivery-templates/      # 5 份统一格式的精简交付模板
├── scripts/                        # 3 个免依赖脚本（查漏项 / 打包离线 HTML / 查离线依赖）
├── examples/expense-approval/      # 开箱即看的报销审批全套样例（含可点原型）
├── tests/test_scripts.py           # 自动化回归测试，防止改坏脚本
└── agents/openai.yaml              # Codex 展示配置（可选）
```

## 适用边界（它不做什么）

这个 Skill 只管**把业务规则理清、把原型做对、把验收核明白**；不管生产环境技术选型、后端接口架构、数据库建表，也不做研发排期。

## 许可

[MIT](LICENSE)
