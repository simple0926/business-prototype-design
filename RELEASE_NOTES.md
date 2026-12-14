# v0.5.1 Release Notes

一句话总结：**把 v0.5.0 里几个容易踩坑的隐蔽 Bug 修干净了，中文表格也能直接跑通自动校验，还补上了双击就能体验的完整样例和自动化测试，开箱即用。**

---

## 这次修了哪些真实的坑？（Bug Fixes）

1. **修了离线 HTML 打包脚本“莫名其妙把代码搞坏”的坑**  
   以前用 `scripts/build-standalone.mjs` 打包前端代码时，如果压缩后的 JS 或 CSS 里刚好带有 `$&`、`$$`、`$' ` 这些常见字符，JavaScript 的字符串替换会把 `<script>` 标签插进代码中间，导致页面直接白屏报错。现在改成安全回调替换，彻底根治。
2. **修了离线 HTML “换个文件夹打开就裂图/缺字体”的漏检问题**  
   - `scripts/build-standalone.mjs` 现在会自动把本地相对路径的 `<img>` 图片、CSS 里的 `url(...)` 图片/字体和 `@import` 一起内联进单文件；如果 JS 里还留着没打进单包的相对模块 `import ... from './chunk.js'`，会直接报错提醒，不再悄悄产出打不开的坏包。
   - `scripts/validate-standalone-html.py` 同步升级，不再只盯着 `http(s)://` 外链，连相对路径 CSS 资源和漏打包的 ES Module 也能抓出来。
3. **修了“中文文档跑不通校验脚本”的尴尬**  
   以前模板和文档用中文写起来很顺手，但 `scripts/validate-traceability.py` 只认英文表头和英文状态词，一跑就全屏报错。现在同时兼容**英文和中文**表头、字段名、全角冒号 `：` 和常见状态词（比如 `纳入 / 延后 / 不纳入`、`视觉 / 交互`、`通过 / 已完成`），写中文也能一键绿灯通过。
4. **对齐了模板版本号，顺手给验收报告瘦了身**  
   - 以前 `acceptance-report.md` 还停留在旧版本 `1.0.0`，`design-qa.md` 和 `user-story-cards.md` 缺顶部元信息头。现在 5 份模板全部统一到 `1.1.0`。
   - `acceptance-report.md` 去掉了日常用不上的冗长空表，Lite 模式看一眼就能填完。
5. **清掉了 macOS 打包带出来的垃圾文件**  
   正式发布包不再包含 `__MACOSX/`、`.DS_Store` 和 `._*` 文件。

---

## 这次新增了什么好用内容？（What's New）

- **一套能直接双击体验的真实样例**：新增 `examples/expense-approval/`（费用报销审批全流程：员工提交 -> 主管通过/退回 -> 财务打款），包含完整的需求分析、页面规格、可切换角色点击的离线 `prototype.html` 和验收报告，全部脚本校验实测通过。
- **8 项自动化回归测试**：新增 `tests/test_scripts.py`，只用 Python 标准库 + Node.js，一行 `python3 -m unittest discover -s tests -v` 就能验证所有脚本和模板有没有改坏。
- **更省心的跨平台触发与 `Explore` 模式说明**：
  - `SKILL.md` 补齐了中英文触发词和“不做后端/建表/排期”的边界说明，Claude Code / Codex / Cursor / Antigravity 都能更准地自动唤起。
  - 明确 `Explore` 快速探索模式免跑追溯校验脚本，不再出现“只是想快速看个方向却被脚本卡门”的情况。

---

## 老用户怎么升级？

直接用新的 `business-prototype-design` 文件夹替换原来的目录即可，**100% 向后兼容 v0.5.0 的英文文档和命令参数**，已有项目无需改动任何文件。
