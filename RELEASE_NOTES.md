# v0.6.0 Release Notes

> **[下载 v0.6.0 安装包（business-prototype-design-v0.6.0.zip）](https://github.com/simple0926/business-prototype-design/releases/download/v0.6.0/business-prototype-design-v0.6.0.zip)**

一句话总结：**堵住了 7 处静态校验“假绿灯”漏洞，补齐真实浏览器运行态冒烟脚本与独立对抗挑刺机制，并明确“业务拍板必停、拍板后工程质检全自动闭环”的节奏——所有增强均支持零依赖诚实降级，绝不假通过。**

---

## 这次新增了什么？（What's New）

1. **新增真实浏览器运行态冒烟脚本 `scripts/verify-prototype-runtime.py`（分层降级、绝不假通过）**
   - 以前只靠静态 HTML 检查，页面如果 JS 语法报错、打开白屏或运行期偷偷发外网请求，脚本照样绿灯。
   - 现在有 Python Playwright 时，脚本会用无头 Chromium 以 `file://` 真实打开离线原型，核验非白屏渲染、0 `console.error`、0 `pageerror`、0 外网请求，并支持 `--require-text`、`--click` 与 `--screenshot` 截图取证。
   - 如果用户环境未安装 Playwright/Chromium，脚本**绝不假装通过**，而是明确输出 `runtime_status=unverified_missing_runtime`、`result=unverified` 与安装命令（退出码 `3`）。
2. **引入“写审分离”独立对抗挑刺与防脑补护栏**
   - **Stage 8 独立对抗反证评审**：不再让刚写完原型的同一个上下文随手给自己打“通过”。支持子代理时启用全新只读代理专门针对越权、边界输入、空态、非法状态转移找可复现反例；单代理环境则降级执行强制反证清单并在验收报告中明示。
   - **Stage 1–4 禁脑补审批流硬约束**：禁止仅从“管理/提交/发布”等通用动词自行臆测多级审批流，除非有明确证据或用户确认。
   - **Stage 5 可观测验收标准**：要求每条 `AC-*` 必须写成用户可观测的输入、操作与反馈结果。
3. **升级人机协作节奏：业务拍板必停，工程与质检一口气跑完**
   - 范围取舍、高风险假设（`ASM`）和阻断问题（`OQ`）继续用 **<=20 行 1 屏速审卡**停下来等 PM 拍板。
   - 拍板后的原型构建 → 离线打包 → 静态检查 → 运行态实测 → 独立挑刺 → 修复重验全自动跑完再交差，减少中途碎片打扰。

---

## 这次堵住了哪些“假绿灯”漏洞？（Bug Fixes & Hardening）

1. **真查未确认假设（`ASM-*`）**：`validate-traceability.py` 现在会解析 `ASM` 表，存在 `to confirm` / `待确认` 时直接拦截，不再悄悄放行。
2. **禁止凭空编造决策号（`DEC-*`）**：当文档存在 `DEC` 决策表时，验收表 `Notes` 中引用的每个 `DEC-xxx` 都必须在决策表中真实存在。
3. **真查 YAML Frontmatter 状态头**：文档顶部写着 `status: blocked` 或 `unresolved` 非空时直接拦门。
4. **真查跨文档实体引用与本地证据文件**：校验 `ACT` 表中的 `ROLE-*`、`AC` 表中的 `PAGE-*` 真实定义；校验验收表中反引号标注的本地证据文件（如 `` `prototype.html` ``、`` `screenshots/ac-001.png` ``）在磁盘真实存在。
5. **修复中文无空格正则 Bug 与占位符脆弱性**：`阶段4业务流程`、`按DEC-002延后` 不打空格也能准确识别；延后/排除项的 `AC` 列同时支持 `—` / `-` / `N/A` / `无`。
6. **补齐离线 HTML 静态漏检**：`validate-standalone-html.py` 新增拦截 `<link rel="preconnect|dns-prefetch">`、HTML 元素行内 `style="background:url(...)"`，以及脚本中的外网 `fetch()` / `XMLHttpRequest.open()` 和动态 `import()`。
7. **离线打包支持幂等与 `--help`**：`build-standalone.mjs` 补齐 `--help` 参数，且输入已是单文件内联 HTML 时不再误报错。

---

## 实测验证结果

- **14 / 14 项自动化回归测试全部通过**（`python3 -m unittest discover -s tests -v`），覆盖上述 7 类假绿灯拦截、静态漏检、幂等打包、真实 Chromium 运行态通过与 JS 报错拦截、以及模拟缺失 Playwright 返回退出码 `3` 的诚实降级路径。
- 内置样例 `examples/expense-approval/` 已同步通过追溯校验、离线 HTML 校验与真实浏览器运行态冒烟（`runtime_status=verified`）。

---

## 老用户怎么升级？

下载 `business-prototype-design-v0.6.0.zip` 解压后整体替换原 `business-prototype-design` 目录即可。  
100% 向后兼容 v0.5.1 的中英文文档格式、命令行参数与交接契约（`business-prototype-handoff/1.1.0`）。*(提示：若旧项目文档里原本遗留了未确认的 `ASM`、编造的 `DEC-*` 或不存在的本地证据文件路径，v0.6.0 会按预期精准报出。)*
