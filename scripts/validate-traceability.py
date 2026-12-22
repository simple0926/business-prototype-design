#!/usr/bin/env python3

import argparse
import re
import sys
from pathlib import Path

COLUMN_ALIASES = {
    "req": "req",
    "需求编号": "req",
    "ac": "ac",
    "验收标准编号": "ac",
    "oq": "oq",
    "asm": "asm",
    "假设编号": "asm",
    "dec": "dec",
    "决策编号": "dec",
    "role": "role",
    "角色编号": "role",
    "page": "page",
    "页面编号": "page",
    "act": "act",
    "操作编号": "act",
    "actor (role)": "actor (role)",
    "操作角色": "actor (role)",
    "角色": "actor (role)",
    "page / element": "page / element",
    "页面 / 元素": "page / element",
    "页面/元素": "page / element",
    "scope decision": "scope decision",
    "范围决策": "scope decision",
    "范围结论": "scope decision",
    "verification (visual / runtime)": "verification (visual / runtime)",
    "验证方式": "verification (visual / runtime)",
    "验证方式 (visual / runtime)": "verification (visual / runtime)",
    "验证方式（visual / runtime）": "verification (visual / runtime)",
    "layer": "layer",
    "层级": "layer",
    "验收层级": "layer",
    "conclusion": "conclusion",
    "结论": "conclusion",
    "basis": "basis",
    "依据": "basis",
    "判断依据": "basis",
    "confirmed input": "confirmed input",
    "已确认输入": "confirmed input",
    "artifact/version": "artifact/version",
    "产物/版本": "artifact/version",
    "产物与版本": "artifact/version",
    "decision ids": "decision ids",
    "决策列表": "decision ids",
    "artifact evidence": "artifact evidence",
    "产物证据": "artifact evidence",
    "verification evidence": "verification evidence",
    "验证证据": "verification evidence",
    "result": "result",
    "结果": "result",
    "notes": "notes",
    "备注": "notes",
    "说明": "notes",
    "blocking (yes / no)": "blocking (yes / no)",
    "是否阻塞": "blocking (yes / no)",
    "是否阻塞 (yes / no)": "blocking (yes / no)",
    "是否阻塞（yes / no）": "blocking (yes / no)",
    "status (open / answered)": "status (open / answered)",
    "status (confirmed / to confirm)": "status (confirmed / to confirm)",
    "状态": "status",
    "状态 (open / answered)": "status (open / answered)",
    "状态（open / answered）": "status (open / answered)",
    "状态 (confirmed / to confirm)": "status (confirmed / to confirm)",
    "状态（confirmed / to confirm）": "status (confirmed / to confirm)",
    "affects": "affects",
    "影响范围": "affects",
    "影响": "affects",
}

FIELD_LABEL_ALIASES = {
    "Prototype type": ("Prototype type", "原型类型"),
    "Delivery format": ("Delivery format", "交付形式", "交付格式"),
    "Design QA": ("Design QA", "视觉验收"),
    "Image delivery": ("Image delivery", "图片交付"),
    "Offline conclusion": ("Offline conclusion", "离线结论"),
    "Overall result": ("Overall result", "整体结果", "整体结论"),
    "Final result": ("Final result", "最终结果", "最终结论"),
}

VALUE_ALIASES = {
    "interactive": "interactive",
    "交互": "interactive",
    "交互原型": "interactive",
    "static": "static",
    "静态": "static",
    "静态图": "static",
    "offline-html": "offline-html",
    "离线html": "offline-html",
    "离线 html": "offline-html",
    "离线网页": "offline-html",
    "images": "images",
    "图片": "images",
    "静态图片": "images",
    "passed": "passed",
    "通过": "passed",
    "failed": "failed",
    "失败": "failed",
    "未通过": "failed",
    "blocked": "blocked",
    "阻塞": "blocked",
    "n/a": "n/a",
    "不适用": "n/a",
    "verified offline": "verified offline",
    "离线已验证": "verified offline",
    "已离线验证": "verified offline",
    "static only": "static only",
    "仅静态": "static only",
    "completed": "completed",
    "已完成": "completed",
    "not complete": "not complete",
    "未完成": "not complete",
    "included": "included",
    "纳入": "included",
    "包含": "included",
    "deferred": "deferred",
    "延后": "deferred",
    "推迟": "deferred",
    "out of scope": "out of scope",
    "不纳入": "out of scope",
    "超出范围": "out of scope",
    "范围外": "out of scope",
    "visual": "visual",
    "视觉": "visual",
    "runtime": "runtime",
    "运行时": "runtime",
    "交互验证": "runtime",
    "business": "business",
    "业务": "business",
    "functional": "functional",
    "功能": "functional",
    "delivery": "delivery",
    "交付": "delivery",
    "yes": "yes",
    "是": "yes",
    "no": "no",
    "否": "no",
    "open": "open",
    "未回答": "open",
    "待回答": "open",
    "未关闭": "open",
    "answered": "answered",
    "已回答": "answered",
    "已关闭": "answered",
    "confirmed": "confirmed",
    "已确认": "confirmed",
    "to confirm": "to confirm",
    "待确认": "to confirm",
    "未确认": "to confirm",
    "rejected": "rejected",
    "已否决": "rejected",
    "已废弃": "rejected",
}

EMPTY_AC_PLACEHOLDERS = {"—", "-", "--", "n/a", "无", ""}
DEC_ID_RE = re.compile(r"(?<![A-Za-z0-9])DEC-[A-Za-z0-9-]+")
ROLE_ID_RE = re.compile(r"(?<![A-Za-z0-9])ROLE-\d+")
PAGE_ID_RE = re.compile(r"(?<![A-Za-z0-9])PAGE-\d+")
LOCAL_EVIDENCE_PATH_RE = re.compile(
    r"`((?:\.{0,2}/)?[A-Za-z0-9_./-]+\.(?:html|htm|png|jpe?g|webp|svg|pdf|json|txt|log|md))`",
    re.I,
)


def canonical_column(name):
    key = re.sub(r"\s+", " ", name.strip().lower())
    return COLUMN_ALIASES.get(key, key)


def canonical_value(raw, allowed=None):
    key = re.sub(r"\s+", " ", raw.strip().lower())
    if allowed and "runtime" in allowed and key == "交互":
        return "runtime"
    if allowed and "answered" in allowed and key == "已确认":
        return "answered"
    return VALUE_ALIASES.get(key, key)


def normalize_ac_cell(raw):
    value = raw.strip()
    if value.lower() in EMPTY_AC_PLACEHOLDERS:
        return "—"
    return value


def read_required(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    return path.read_text(encoding="utf-8")


def parse_frontmatter(text):
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", text, re.S)
    if not match:
        return None
    block = match.group(1)
    data = {}
    current_list_key = None
    for raw_line in block.splitlines():
        line = raw_line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if current_list_key is not None and re.match(r"^\s*-\s+", line):
            item = re.sub(r"^\s*-\s+", "", line).strip().strip("\"'")
            if item:
                data[current_list_key].append(item)
            continue
        current_list_key = None
        kv = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not kv:
            continue
        key, val = kv.group(1).strip().lower(), kv.group(2).strip()
        if val == "[]":
            data[key] = []
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            data[key] = [p.strip().strip("\"'") for p in inner.split(",") if p.strip()] if inner else []
        elif val == "":
            data[key] = []
            current_list_key = key
        else:
            data[key] = val.strip("\"'")
    return data


def check_frontmatter(label, text, errors):
    fm = parse_frontmatter(text)
    if fm is None:
        return
    status = str(fm.get("status", "")).strip().lower()
    if status == "blocked":
        errors.append(f"{label}: YAML frontmatter status is blocked")
    unresolved = fm.get("unresolved")
    if isinstance(unresolved, list):
        active = [item for item in unresolved if item and item.lower() not in {"none", "null", "n/a", "无"}]
        if active:
            errors.append(f"{label}: YAML frontmatter has unresolved items: {', '.join(active)}")
    elif isinstance(unresolved, str) and unresolved.strip().lower() not in {"", "none", "null", "[]", "n/a", "无"}:
        errors.append(f"{label}: YAML frontmatter has unresolved value: {unresolved}")


def check_legacy(args, requirements, acceptance, design_qa):
    """Keep the requirement-only check available to earlier reports."""
    errors = []
    pattern = re.compile(args.id_pattern)
    requirement_ids = set(pattern.findall(requirements))
    acceptance_ids = set(pattern.findall(acceptance))
    missing = sorted(requirement_ids - acceptance_ids)
    unknown = sorted(acceptance_ids - requirement_ids)

    if not requirement_ids:
        errors.append("no requirement IDs found")
    if missing:
        errors.append(f"requirements missing from acceptance: {', '.join(missing)}")
    if unknown:
        errors.append(f"acceptance IDs absent from requirements: {', '.join(unknown)}")

    if not args.allow_pending:
        pending_pattern = re.compile(r"\b(?:TODO|TBD)\b|待确认|待回答", re.I)
        if pending_pattern.search(requirements):
            errors.append("requirements contain unresolved pending markers")

    if design_qa is not None:
        matches = re.findall(r"(?:final result|最终结果|最终结论)\s*[:：]\s*(passed|blocked|通过|阻塞)", design_qa, re.I)
        if not matches:
            errors.append("design QA has no final result")
        elif canonical_value(matches[-1]) != "passed":
            errors.append("design QA final result is not passed")

    print(f"requirements={len(requirement_ids)}")
    print(f"acceptance_ids={len(acceptance_ids)}")
    print(f"design_qa={'checked' if design_qa is not None else 'not_provided'}")

    return errors


def markdown(text):
    body = re.sub(r"\A---\r?\n.*?\r?\n---(?:\r?\n|\Z)", "", text, count=1, flags=re.S)
    return re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*$", "", body)


def cells(line):
    return [part.strip() for part in re.split(r"(?<!\\)\|", line.strip()[1:-1])]


def table_rows(text, required_columns):
    lines = markdown(text).splitlines()
    header = []
    for index, line in enumerate(lines):
        line = line.strip()
        if not (line.startswith("|") and line.endswith("|")):
            header = []
            continue
        row = cells(line)
        if index + 1 < len(lines) and re.fullmatch(r"\s*\|(?:\s*:?-+:?\s*\|)+\s*", lines[index + 1]):
            names = [canonical_column(name) for name in row]
            header = names if required_columns <= set(names) else []
        elif header and not re.fullmatch(r"\|(?:\s*:?-+:?\s*\|)+", line):
            yield dict(zip(header, row)), len(row) == len(header)


def field(text, label, allowed, errors):
    aliases = FIELD_LABEL_ALIASES.get(label, (label,))
    label_group = "|".join(re.escape(alias) for alias in aliases)
    values = re.findall(
        rf"(?im)^[ \t]*(?:[-*][ \t]+)?(?:{label_group})[ \t]*[:：][ \t]*(.*)$", markdown(text)
    )
    if len(values) != 1:
        errors.append(f"{label}: expected one value from {', '.join(sorted(allowed))}")
        return None
    normalized = canonical_value(values[0], allowed)
    if normalized not in allowed:
        errors.append(f"{label}: expected one value from {', '.join(sorted(allowed))}")
        return None
    return normalized


def filled(value):
    return bool(value.strip(" `*_-—–/")) and not re.fullmatch(
        r"(?:todo|tbd|none|n/?a|pending|placeholder|待补充|待确认)", value.strip(), re.I
    )


def resolve_evidence_file(ref, search_roots):
    candidate = Path(ref)
    if candidate.is_absolute():
        return candidate.is_file()
    for root in search_roots:
        if (root / ref).is_file():
            return True
    return False


def check_format(acceptance, design_qa, errors):
    prototype = field(acceptance, "Prototype type", {"interactive", "static"}, errors)
    delivery = field(acceptance, "Delivery format", {"offline-html", "images"}, errors)
    visual = field(acceptance, "Design QA", {"passed", "failed", "blocked", "n/a"}, errors)
    image = field(acceptance, "Image delivery", {"passed", "failed", "blocked", "n/a"}, errors)
    offline = field(acceptance, "Offline conclusion", {"verified offline", "static only", "failed", "n/a"}, errors)
    overall = field(acceptance, "Overall result", {"completed", "not complete"}, errors)

    if design_qa is None:
        if visual != "n/a":
            errors.append("Design QA must be N/A with --no-visual-target")
    else:
        final = field(design_qa, "Final result", {"passed", "failed", "blocked"}, errors)
        if final != "passed" or final != visual:
            errors.append("Design QA must pass and match the report for a selected standard")

    if delivery == "images" and (image != "passed" or offline != "n/a"):
        errors.append("image delivery requires a passed image check and offline N/A")
    if delivery == "offline-html" and (prototype != "interactive" or offline != "verified offline" or image != "n/a"):
        errors.append("offline HTML requires an interactive prototype, verified offline, and image N/A")
    expected_layers = {
        "business": "passed",
        "functional": "n/a" if prototype == "static" else "passed",
        "visual": visual,
        "delivery": "passed",
    }
    for row, valid in table_rows(acceptance, {"layer", "conclusion", "basis"}):
        layer = canonical_value(row.get("layer", ""))
        expected = expected_layers.pop(layer, None)
        conclusion = canonical_value(row.get("conclusion", ""))
        if not valid or expected is None or conclusion != expected or not filled(row["basis"]):
            errors.append(f"{layer}: invalid layer conclusion or missing basis")
    for layer in expected_layers:
        errors.append(f"{layer}: missing layer conclusion")

    recorded_stages = set()
    for row, valid in table_rows(acceptance, {"confirmed input", "artifact/version"}):
        decision_val = row.get("decision ids") or row.get("dec") or ""
        stage = re.match(r"(?:stage\s*|阶段\s*)([4-7])(?!\d)", row.get("confirmed input", ""), re.I)
        if valid and stage and (filled(row["artifact/version"]) or filled(decision_val)):
            recorded_stages.add(stage[1])
    for stage in sorted(set("4567") - recorded_stages):
        errors.append(f"stage {stage}: missing confirmed acceptance baseline")

    if overall != "completed":
        errors.append("report does not claim completion")
    return prototype


def check_strict(args, requirements, spec, acceptance, design_qa):
    errors = []

    check_frontmatter("requirements", requirements, errors)
    check_frontmatter("spec", spec, errors)
    check_frontmatter("acceptance", acceptance, errors)
    if design_qa is not None:
        check_frontmatter("design_qa", design_qa, errors)

    prototype = check_format(acceptance, design_qa, errors)
    id_pattern = re.compile(args.id_pattern)

    # Collect recorded DEC-* IDs if a DEC table exists in requirements.
    recorded_decisions = set()
    has_dec_table = False
    for row, valid in table_rows(requirements, {"dec"}):
        has_dec_table = True
        dec_id = row.get("dec", "").strip()
        if valid and DEC_ID_RE.fullmatch(dec_id):
            recorded_decisions.add(dec_id)

    # Validate ASM-* rows (block completion if any assumption remains unconfirmed).
    asm_count = 0
    for row, valid in table_rows(requirements, {"asm"}):
        asm_id = row.get("asm", "").strip()
        if not asm_id:
            continue
        asm_count += 1
        status_raw = row.get("status (confirmed / to confirm)") or row.get("status") or ""
        status = canonical_value(status_raw, {"confirmed", "to confirm", "rejected"})
        if not valid:
            errors.append(f"{asm_id}: malformed assumption row")
        elif status not in {"confirmed", "rejected"}:
            errors.append(f"{asm_id}: unconfirmed assumption ({status_raw.strip() or 'missing status'})")

    # Collect defined ROLE-* and PAGE-* inventories for cross-document reference checks.
    defined_roles = set()
    for row, valid in table_rows(requirements, {"role"}):
        role_id = row.get("role", "").strip()
        if valid and ROLE_ID_RE.fullmatch(role_id):
            defined_roles.add(role_id)

    if defined_roles:
        for row, valid in table_rows(requirements, {"act", "actor (role)"}):
            act_id = row.get("act", "").strip()
            if not valid or not act_id:
                continue
            referenced_roles = ROLE_ID_RE.findall(row.get("actor (role)", ""))
            for role_id in referenced_roles:
                if role_id not in defined_roles:
                    errors.append(f"{act_id}: references undefined role {role_id}")

    defined_pages = set()
    for row, valid in table_rows(spec, {"page"}):
        page_id = row.get("page", "").strip()
        if valid and PAGE_ID_RE.fullmatch(page_id):
            defined_pages.add(page_id)

    scope = {}
    scope_column = "scope decision"
    for row, valid in table_rows(requirements, {"req", scope_column}):
        req = row.get("req", "")
        decision = canonical_value(row.get(scope_column, ""))
        if not valid or not id_pattern.fullmatch(req) or req in scope or decision not in {
            "included", "deferred", "out of scope"
        }:
            errors.append(f"invalid or duplicate requirement row: {req}")
            continue
        scope[req] = decision
    if not scope:
        errors.append("no requirement rows with a scope decision found")

    criteria = {}
    verification = "verification (visual / runtime)"
    for row, valid in table_rows(spec, {"req", "ac", verification}):
        req, ac = (row.get(name, "") for name in ("req", "ac"))
        kind = canonical_value(row.get(verification, ""), {"visual", "runtime"})
        key = req, ac
        if (not valid or req not in scope or not re.fullmatch(r"AC-\d+", ac)
                or key in criteria or kind not in {"visual", "runtime"}):
            errors.append(f"invalid or duplicate specification criterion: {req}/{ac}")
            continue
        if defined_pages and "page / element" in row:
            for page_id in PAGE_ID_RE.findall(row.get("page / element", "")):
                if page_id not in defined_pages:
                    errors.append(f"{ac}: references undefined page {page_id}")
        criteria[key] = kind
    specified = {req for req, _ in criteria}
    for req, decision in scope.items():
        if decision == "included" and req not in specified:
            errors.append(f"{req}: no criterion in the specification")

    expected = set(criteria)
    expected.update((req, "—") for req, decision in scope.items()
                    if decision == "deferred" and req not in specified)
    seen = set()
    columns = {"req", "ac", "artifact evidence", "verification evidence", "result", "notes"}
    search_roots = []
    if args.evidence_root:
        search_roots.append(args.evidence_root.resolve())
    search_roots.append(args.acceptance.resolve().parent)
    search_roots.append(Path.cwd())

    for row, valid in table_rows(acceptance, columns):
        req = row.get("req", "").strip()
        ac = normalize_ac_cell(row.get("ac", ""))
        key = req, ac
        if not valid or key in seen or (key not in expected and not (ac == "—" and scope.get(req) == "out of scope")):
            errors.append(f"invalid, unexpected or duplicate acceptance row: {req}/{ac}")
            continue
        seen.add(key)
        decision = scope[req]
        result = canonical_value(row["result"])
        kind = criteria.get(key)
        cited_decisions = DEC_ID_RE.findall(row["notes"])
        decision_note = bool(cited_decisions)
        if has_dec_table and cited_decisions:
            unknown_decs = [dec_id for dec_id in cited_decisions if dec_id not in recorded_decisions]
            if unknown_decs:
                errors.append(f"{req}/{ac}: references unrecorded decision ID(s): {', '.join(unknown_decs)}")

        if result == "passed":
            if decision != "included" or (prototype == "static" and kind == "runtime"):
                errors.append(f"{req}/{ac}: this scope cannot claim a pass")
            evidence = row["verification evidence"] if kind == "runtime" else row["artifact evidence"]
            if not filled(evidence):
                errors.append(f"{req}/{ac}: passed row lacks {kind} evidence")
            if not args.skip_evidence_paths:
                for col_name in ("artifact evidence", "verification evidence"):
                    for ref in LOCAL_EVIDENCE_PATH_RE.findall(row[col_name]):
                        if not resolve_evidence_file(ref, search_roots):
                            errors.append(f"{req}/{ac}: referenced evidence file not found: {ref}")
        elif result == "deferred":
            if not decision_note or decision == "out of scope":
                errors.append(f"{req}/{ac}: deferred requires a recorded decision")
        elif result == "n/a":
            allowed = decision == "out of scope" or (prototype == "static" and kind == "runtime")
            if not allowed or not decision_note:
                errors.append(f"{req}/{ac}: N/A requires an applicable scope decision")
        else:
            errors.append(f"{req}/{ac}: {result or 'missing result'} prevents completion")
    for req, ac in sorted(expected - seen):
        errors.append(f"{req}/{ac}: missing acceptance row")

    for report in (requirements, acceptance):
        for row, valid in table_rows(report, {"oq", "blocking (yes / no)", "affects"}):
            oq = row.get("oq", "").strip()
            if not oq:
                continue
            status_raw = row.get("status (open / answered)") or row.get("status") or ""
            if not valid:
                errors.append(f"{oq}: malformed open question row")
                continue
            blocking = canonical_value(row["blocking (yes / no)"])
            status = canonical_value(status_raw, {"open", "answered"})
            if blocking == "yes" and status != "answered":
                affected = [match[0] for match in id_pattern.finditer(row["affects"])]
                if not affected or any(scope.get(req) not in {"deferred", "out of scope"} for req in affected):
                    errors.append(f"{oq}: open blocking question")

    print(f"requirements={len(scope)}")
    print(f"criteria={len(criteria)}")
    print(f"assumptions={asm_count}")
    print(f"decisions={len(recorded_decisions)}")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Check acceptance report consistency and traceability.")
    parser.add_argument("--requirements", required=True, type=Path)
    parser.add_argument("--acceptance", required=True, type=Path)
    parser.add_argument("--spec", type=Path, help="page specification, required for criterion reports")
    visual = parser.add_mutually_exclusive_group()
    visual.add_argument("--design-qa", type=Path)
    visual.add_argument("--no-visual-target", action="store_true")
    parser.add_argument("--id-pattern", default=r"REQ-\d{3,}")
    parser.add_argument("--evidence-root", type=Path, help="optional root directory for resolving backticked evidence files")
    parser.add_argument("--skip-evidence-paths", action="store_true", help="skip checking whether backticked evidence file paths exist on disk")
    parser.add_argument("--allow-pending", action="store_true", help="legacy requirement-only check")
    args = parser.parse_args()

    try:
        re.compile(args.id_pattern)
        requirements = read_required(args.requirements)
        acceptance = read_required(args.acceptance)
        design_qa = read_required(args.design_qa) if args.design_qa else None
        spec = read_required(args.spec) if args.spec else None
    except (OSError, UnicodeError, re.error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    uses_current_report = (
        bool(re.search(r"(?im)^\s*(?:[-*]\s+)?(?:Prototype type|Delivery format|原型类型|交付形式|交付格式)\s*[:：]", acceptance))
        or any(table_rows(acceptance, {"req", "ac", "result"}))
    )
    if uses_current_report and spec is None:
        parser.error("criterion reports require --spec")
    if spec is not None:
        if not (args.design_qa or args.no_visual_target):
            parser.error("give --design-qa or --no-visual-target for criterion reports")
        if args.allow_pending:
            parser.error("--allow-pending is for legacy reports")
        errors = check_strict(args, requirements, spec, acceptance, design_qa)
    else:
        errors = check_legacy(args, requirements, acceptance, design_qa)
        if not errors:
            print("legacy requirement-only check")

    for error in errors:
        print(f"ERROR: {error}")
    print("result=failed" if errors else "result=passed")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
