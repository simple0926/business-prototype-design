#!/usr/bin/env python3
"""Regression tests for business-prototype-design v0.6.0 scripts and template contracts."""

import base64
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
TEMPLATES = ROOT / "assets" / "delivery-templates"

# 1x1 transparent PNG
TINY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
)


def run_cmd(cmd, env=None):
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


class BuildStandaloneTests(unittest.TestCase):
    def test_help_flag_exits_zero(self):
        res = run_cmd(["node", str(SCRIPTS / "build-standalone.mjs"), "--help"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Usage:", res.stdout)

    def test_dollar_replacement_tokens_do_not_corrupt_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.css").write_text('body::after { content: "$$ $& $\'"; }', encoding="utf-8")
            (root / "app.js").write_text("const s = '$& $$ $\\' $`'; console.log(s);", encoding="utf-8")
            (root / "index.html").write_text(
                '<!doctype html><html><head><link rel="stylesheet" href="app.css"></head>'
                '<body><script src="app.js"></script></body></html>',
                encoding="utf-8",
            )
            out = root / "standalone.html"
            res = run_cmd(["node", str(SCRIPTS / "build-standalone.mjs"), "--input", str(root / "index.html"), "--output", str(out)])
            self.assertEqual(res.returncode, 0, res.stderr)
            html = out.read_text(encoding="utf-8")
            self.assertNotIn('<link rel="stylesheet"', html)
            self.assertNotIn('<script src="app.js">', html)
            self.assertIn("const s = '$& $$ $\\' $`';", html)
            self.assertIn('content: "$$ $& $\'";', html)

    def test_inlines_local_img_and_css_url_assets_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            assets = root / "assets"
            assets.mkdir()
            (assets / "pixel.png").write_bytes(TINY_PNG)
            (root / "app.css").write_text(".hero { background-image: url(./assets/pixel.png); }", encoding="utf-8")
            (root / "app.js").write_text("console.log('ready');", encoding="utf-8")
            (root / "index.html").write_text(
                '<!doctype html><html><head><link rel="stylesheet" href="app.css"></head>'
                '<body><img src="assets/pixel.png" alt="logo"><script src="app.js"></script></body></html>',
                encoding="utf-8",
            )
            out1 = root / "standalone1.html"
            res1 = run_cmd(["node", str(SCRIPTS / "build-standalone.mjs"), "--input", str(root / "index.html"), "--output", str(out1)])
            self.assertEqual(res1.returncode, 0, res1.stderr)
            html1 = out1.read_text(encoding="utf-8")
            self.assertNotIn("assets/pixel.png", html1)
            self.assertIn("data:image/png;base64,", html1)

            # Idempotent re-run on already-inlined single-file HTML must succeed.
            out2 = root / "standalone2.html"
            res2 = run_cmd(["node", str(SCRIPTS / "build-standalone.mjs"), "--input", str(out1), "--output", str(out2)])
            self.assertEqual(res2.returncode, 0, res2.stderr)

            val = run_cmd([sys.executable, str(SCRIPTS / "validate-standalone-html.py"), str(out2)])
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)

    def test_rejects_unbundled_relative_es_module_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.css").write_text("body { margin: 0; }", encoding="utf-8")
            (root / "chunk.js").write_text("export const x = 1;", encoding="utf-8")
            (root / "app.js").write_text("import { x } from './chunk.js'; console.log(x);", encoding="utf-8")
            (root / "index.html").write_text(
                '<!doctype html><html><head><link rel="stylesheet" href="app.css"></head>'
                '<body><script type="module" src="app.js"></script></body></html>',
                encoding="utf-8",
            )
            out = root / "standalone.html"
            res = run_cmd(["node", str(SCRIPTS / "build-standalone.mjs"), "--input", str(root / "index.html"), "--output", str(out)])
            self.assertNotEqual(res.returncode, 0, "Expected error when relative ES module imports remain unbundled")


class ValidateStandaloneHtmlTests(unittest.TestCase):
    def test_catches_relative_css_url_and_import_and_module_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.html"
            bad.write_text(
                "<!doctype html><html><head><style>"
                '@import "./theme.css";'
                ".icon { background: url(./assets/font.woff2); }"
                "</style></head><body>"
                '<script type="module">import x from "./chunk.js"; console.log(x);</script>'
                "</body></html>",
                encoding="utf-8",
            )
            res = run_cmd([sys.executable, str(SCRIPTS / "validate-standalone-html.py"), str(bad)])
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("./assets/font.woff2", res.stderr)
            self.assertIn("./theme.css", res.stderr)
            self.assertIn("./chunk.js", res.stderr)

    def test_catches_inline_style_url_preconnect_and_fetch_network_calls(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad2.html"
            bad.write_text(
                '<!doctype html><html><head>'
                '<link rel="preconnect" href="https://fonts.googleapis.com">'
                '<style>body { margin: 0; }</style></head>'
                '<body><div style="background: url(./bg.png)">Hi</div>'
                '<script>fetch("https://api.example.com/data");</script>'
                "</body></html>",
                encoding="utf-8",
            )
            res = run_cmd([sys.executable, str(SCRIPTS / "validate-standalone-html.py"), str(bad)])
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("fonts.googleapis.com", res.stderr)
            self.assertIn("./bg.png", res.stderr)
            self.assertIn("api.example.com", res.stderr)


class ValidateTraceabilityTests(unittest.TestCase):
    def _write_valid_chinese_fixture(self, root):
        (root / "prototype.html").write_text("<html></html>", encoding="utf-8")
        (root / "req.md").write_text(
            "---\n"
            "handoff_contract: business-prototype-handoff/1.1.0\n"
            "stage: requirements\n"
            "artifact: requirements-analysis\n"
            "status: ready\n"
            "unresolved: []\n"
            "---\n\n"
            "# 需求分析\n\n"
            "| ASM | AI 假设 | 错判影响 | 状态 |\n"
            "|---|---|---|---|\n"
            "| ASM-001 | 金额上限 50000 | 校验规则变化 | 已确认 |\n\n"
            "| DEC | 日期 | 已确认规则 | 影响范围 |\n"
            "|---|---|---|---|\n"
            "| DEC-001 | 2026-12-22 | 退回必填原因 | REQ-001 |\n"
            "| DEC-002 | 2026-12-22 | 导出功能延后二期 | REQ-002 |\n\n"
            "| REQ | 优先级 | 需求描述 | 范围决策 | 来源 | DEC / OQ |\n"
            "|---|---|---|---|---|---|\n"
            "| REQ-001 | P0 | 提交报销单 | 纳入 | SRC-001 | DEC-001 |\n"
            "| REQ-002 | P1 | 导出明细 | 延后 | SRC-001 | DEC-002 |\n\n"
            "| ROLE | 名称 | 职责 |\n"
            "|---|---|---|\n"
            "| ROLE-001 | 员工 | 提交单据 |\n\n"
            "| ACT | 操作 | 操作角色 | REQ |\n"
            "|---|---|---|---|\n"
            "| ACT-001 | 提交 | ROLE-001 | REQ-001 |\n\n"
            "| OQ | 问题 | 是否阻塞 | 状态 | 影响范围 |\n"
            "|---|---|---|---|---|\n"
            "| OQ-001 | 审批额度阈值 | 是 | 已回答 | REQ-001 |\n",
            encoding="utf-8",
        )
        (root / "spec.md").write_text(
            "---\n"
            "handoff_contract: business-prototype-handoff/1.1.0\n"
            "stage: specification\n"
            "artifact: prototype-spec\n"
            "status: ready\n"
            "unresolved: []\n"
            "---\n\n"
            "# 页面规格\n\n"
            "| PAGE | 名称 | 类型 |\n"
            "|---|---|---|\n"
            "| PAGE-001 | 报销工作台 | page |\n\n"
            "| AC | REQ | 验证方式 | 可观测标准 | 页面 / 元素 |\n"
            "|---|---|---|---|---|\n"
            "| AC-001 | REQ-001 | 交互 | 点击提交后状态变为待审批 | PAGE-001 |\n",
            encoding="utf-8",
        )
        (root / "acc.md").write_text(
            "---\n"
            "handoff_contract: business-prototype-handoff/1.1.0\n"
            "stage: review\n"
            "artifact: acceptance-report\n"
            "status: ready\n"
            "unresolved: []\n"
            "---\n\n"
            "# 验收报告\n\n"
            "- 整体结论：已完成\n"
            "原型类型：交互\n"
            "交付形式：离线HTML\n"
            "视觉验收：N/A\n"
            "图片交付：N/A\n"
            "离线结论：离线已验证\n\n"
            "| 已确认输入 | 产物/版本 | 决策编号 |\n"
            "|---|---|---|\n"
            "| 阶段4业务流程 | requirements-analysis.md v0.1 | DEC-001 |\n"
            "| 阶段5页面规格 | prototype-spec.md v0.1 | DEC-001 |\n"
            "| 阶段6原型构建 | interactive | DEC-001 |\n"
            "| 阶段7交付打包 | offline-html | DEC-001 |\n\n"
            "| 层级 | 结论 | 依据 |\n"
            "|---|---|---|\n"
            "| 业务 | 通过 | 已核对流程 |\n"
            "| 功能 | 通过 | 已跑通核心路径 |\n"
            "| 视觉 | N/A | 无既定视觉标准 |\n"
            "| 交付 | 通过 | 离线脚本校验通过 |\n\n"
            "| REQ | AC | 产物证据 | 验证证据 | 结果 | 备注 |\n"
            "|---|---|---|---|---|---|\n"
            "| REQ-001 | AC-001 | `prototype.html` (PAGE-001) | 点击提交进入待审批 | 通过 | 正常 |\n"
            "| REQ-002 | - | - | - | 延后 | 按DEC-002延后至二期 |\n",
            encoding="utf-8",
        )

    def test_passes_english_standard_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "req.md").write_text(
                "# Requirements\n\n"
                "| REQ | Priority | Requirement | Scope decision | Source | DEC / OQ |\n"
                "|---|---|---|---|---|---|\n"
                "| REQ-001 | P0 | Submit expense | included | SRC-001 | DEC-001 |\n"
                "| REQ-002 | P1 | Export CSV | deferred | SRC-001 | DEC-002 |\n",
                encoding="utf-8",
            )
            (root / "spec.md").write_text(
                "# Spec\n\n"
                "| AC | REQ | Verification (visual / runtime) | Observable Criterion | Page / Element |\n"
                "|---|---|---|---|---|\n"
                "| AC-001 | REQ-001 | runtime | Form submits and moves to Pending | PAGE-001 |\n",
                encoding="utf-8",
            )
            (root / "acc.md").write_text(
                "# Acceptance Report\n\n"
                "- Overall result: Completed\n"
                "Prototype type: interactive\n"
                "Delivery format: offline-html\n"
                "Design QA: N/A\n"
                "Image delivery: N/A\n"
                "Offline conclusion: verified offline\n\n"
                "| Confirmed input | Artifact/version | Decision IDs |\n"
                "|---|---|---|\n"
                "| Stage 4 — Flows | requirements-analysis.md v0.1 | DEC-001 |\n"
                "| Stage 5 — Page specification | prototype-spec.md v0.1 | DEC-001 |\n"
                "| Stage 6 — Prototype | interactive | DEC-001 |\n"
                "| Stage 7 — Delivery | offline-html | DEC-001 |\n\n"
                "| Layer | Conclusion | Basis |\n"
                "|---|---|---|\n"
                "| Business | passed | Confirmed flows |\n"
                "| Functional | passed | Runtime checks |\n"
                "| Visual | N/A | No visual target |\n"
                "| Delivery | passed | Offline validation passed |\n\n"
                "| REQ | AC | Artifact evidence | Verification evidence | Result | Notes |\n"
                "|---|---|---|---|---|---|\n"
                "| REQ-001 | AC-001 | PAGE-001 | Clicked submit -> Pending | passed | ok |\n"
                "| REQ-002 | — | — | — | deferred | Deferred per DEC-002 |\n",
                encoding="utf-8",
            )
            res = run_cmd([
                sys.executable,
                str(SCRIPTS / "validate-traceability.py"),
                "--requirements", str(root / "req.md"),
                "--spec", str(root / "spec.md"),
                "--acceptance", str(root / "acc.md"),
                "--no-visual-target",
            ])
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("result=passed", res.stdout)

    def test_passes_chinese_without_spaces_and_hyphen_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_valid_chinese_fixture(root)
            res = run_cmd([
                sys.executable,
                str(SCRIPTS / "validate-traceability.py"),
                "--requirements", str(root / "req.md"),
                "--spec", str(root / "spec.md"),
                "--acceptance", str(root / "acc.md"),
                "--no-visual-target",
            ])
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("result=passed", res.stdout)

    def test_blocks_unconfirmed_asm_fabricated_dec_blocked_frontmatter_and_missing_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_valid_chinese_fixture(root)
            req_text = (root / "req.md").read_text(encoding="utf-8")
            req_text = req_text.replace("status: ready", "status: blocked").replace("已确认", "待确认")
            (root / "req.md").write_text(req_text, encoding="utf-8")

            acc_text = (root / "acc.md").read_text(encoding="utf-8")
            acc_text = (
                acc_text
                .replace("按DEC-002延后至二期", "按DEC-999延后至二期")
                .replace("`prototype.html`", "`missing-screenshot.png`")
                .replace("unresolved: []", "unresolved: [OQ-001]")
            )
            (root / "acc.md").write_text(acc_text, encoding="utf-8")

            res = run_cmd([
                sys.executable,
                str(SCRIPTS / "validate-traceability.py"),
                "--requirements", str(root / "req.md"),
                "--spec", str(root / "spec.md"),
                "--acceptance", str(root / "acc.md"),
                "--no-visual-target",
            ])
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("status is blocked", res.stdout)
            self.assertIn("unresolved items: OQ-001", res.stdout)
            self.assertIn("ASM-001: unconfirmed assumption", res.stdout)
            self.assertIn("unrecorded decision ID(s): DEC-999", res.stdout)
            self.assertIn("referenced evidence file not found: missing-screenshot.png", res.stdout)

    def test_blocks_undefined_role_and_page_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_valid_chinese_fixture(root)
            req_text = (root / "req.md").read_text(encoding="utf-8").replace("| ACT-001 | 提交 | ROLE-001 |", "| ACT-001 | 提交 | ROLE-999 |")
            (root / "req.md").write_text(req_text, encoding="utf-8")
            spec_text = (root / "spec.md").read_text(encoding="utf-8").replace(
                "点击提交后状态变为待审批 | PAGE-001 |",
                "点击提交后状态变为待审批 | PAGE-999 |",
            )
            (root / "spec.md").write_text(spec_text, encoding="utf-8")

            res = run_cmd([
                sys.executable,
                str(SCRIPTS / "validate-traceability.py"),
                "--requirements", str(root / "req.md"),
                "--spec", str(root / "spec.md"),
                "--acceptance", str(root / "acc.md"),
                "--no-visual-target",
            ])
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("undefined role ROLE-999", res.stdout)
            self.assertIn("undefined page PAGE-999", res.stdout)


class RuntimeVerifierTests(unittest.TestCase):
    def test_honest_degradation_exit_code_when_playwright_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            html = root / "ok.html"
            html.write_text("<!doctype html><html><body><h1>Demo</h1></body></html>", encoding="utf-8")
            # Shadow playwright with a failing stub module via PYTHONPATH to verify exit code 3 degradation.
            stub_dir = root / "stub_pkg"
            stub_dir.mkdir()
            (stub_dir / "playwright.py").write_text('raise ImportError("simulated missing playwright")', encoding="utf-8")
            env = dict(PYTHONPATH=str(stub_dir))
            res = run_cmd([sys.executable, str(SCRIPTS / "verify-prototype-runtime.py"), str(html)], env=env)
            self.assertEqual(res.returncode, 3, res.stdout + res.stderr)
            self.assertIn("runtime_status=unverified_missing_runtime", res.stdout)
            self.assertIn("result=unverified", res.stdout)

    def test_catches_runtime_js_error_when_playwright_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_html = Path(tmp) / "broken.html"
            bad_html.write_text(
                "<!doctype html><html><body><h1>Broken</h1>"
                "<script>window.nonExistentCall();</script></body></html>",
                encoding="utf-8",
            )
            res = run_cmd([sys.executable, str(SCRIPTS / "verify-prototype-runtime.py"), str(bad_html)])
            if res.returncode == 3:
                self.skipTest("Playwright Chromium unavailable in this environment")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("runtime_status=failed", res.stdout)
            self.assertIn("pageerror:", res.stderr)


class TemplateContractTests(unittest.TestCase):
    def test_all_delivery_templates_use_handoff_contract_1_1_0(self):
        template_files = sorted(TEMPLATES.glob("*.md"))
        self.assertGreaterEqual(len(template_files), 5)
        for path in template_files:
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), f"{path.name} missing YAML frontmatter")
            self.assertIn("handoff_contract: business-prototype-handoff/1.1.0", text, f"{path.name} contract version mismatch")


class ExampleEndToEndTests(unittest.TestCase):
    def test_expense_approval_example_passes_validators(self):
        ex = ROOT / "examples" / "expense-approval"
        tr = run_cmd([
            sys.executable,
            str(SCRIPTS / "validate-traceability.py"),
            "--requirements", str(ex / "requirements-analysis.md"),
            "--spec", str(ex / "prototype-spec.md"),
            "--acceptance", str(ex / "acceptance-report.md"),
            "--no-visual-target",
        ])
        self.assertEqual(tr.returncode, 0, tr.stdout + tr.stderr)
        self.assertIn("result=passed", tr.stdout)

        html = run_cmd([
            sys.executable,
            str(SCRIPTS / "validate-standalone-html.py"),
            str(ex / "prototype.html"),
            "--require", "费用报销审批工作台",
        ])
        self.assertEqual(html.returncode, 0, html.stdout + html.stderr)
        self.assertIn("result=passed", html.stdout)

        rt = run_cmd([
            sys.executable,
            str(SCRIPTS / "verify-prototype-runtime.py"),
            str(ex / "prototype.html"),
            "--require-text", "费用报销审批工作台",
        ])
        self.assertIn(rt.returncode, (0, 3), rt.stdout + rt.stderr)
        if rt.returncode == 0:
            self.assertIn("runtime_status=verified", rt.stdout)


if __name__ == "__main__":
    unittest.main()
