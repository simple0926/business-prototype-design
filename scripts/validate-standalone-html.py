#!/usr/bin/env python3

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse


class DependencyParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.external_dependencies = []
        self.inline_scripts = 0
        self.inline_styles = 0
        self.style_blocks = []
        self.script_blocks = []
        self._inside_script = False
        self._inside_style = False
        self._script_is_module = False
        self._current_chunks = []

    @staticmethod
    def is_embedded(value):
        if not value:
            return True
        stripped = value.strip()
        parsed = urlparse(stripped)
        return parsed.scheme in {"data", "blob"} or stripped.startswith(("#", "javascript:"))

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        inline_style = values.get("style")
        if inline_style:
            self.style_blocks.append(inline_style)

        if tag == "script":
            src = values.get("src")
            if src and not self.is_embedded(src):
                self.external_dependencies.append(("script", src))
            else:
                self._inside_script = True
                self._script_is_module = values.get("type", "").strip().lower() == "module"
                self._current_chunks = []
        elif tag == "style":
            self._inside_style = True
            self._current_chunks = []
        elif tag == "link":
            rels = {part.lower() for part in values.get("rel", "").split()}
            href = values.get("href", "")
            if rels & {
                "stylesheet",
                "icon",
                "shortcut",
                "apple-touch-icon",
                "modulepreload",
                "preload",
                "preconnect",
                "dns-prefetch",
            }:
                if href and not self.is_embedded(href):
                    self.external_dependencies.append((f"link.{','.join(sorted(rels))}", href))
        elif tag in {"img", "source", "audio", "video", "iframe"}:
            for attribute in ("src", "srcset", "poster"):
                value = values.get(attribute)
                if value and not self.is_embedded(value):
                    self.external_dependencies.append((f"{tag}.{attribute}", value))

    def handle_endtag(self, tag):
        if tag == "script" and self._inside_script:
            content = "".join(self._current_chunks)
            if content.strip():
                self.inline_scripts += 1
                self.script_blocks.append((self._script_is_module, content))
            self._inside_script = False
            self._script_is_module = False
            self._current_chunks = []
        elif tag == "style" and self._inside_style:
            content = "".join(self._current_chunks)
            if content.strip():
                self.inline_styles += 1
                self.style_blocks.append(content)
            self._inside_style = False
            self._current_chunks = []

    def handle_data(self, data):
        if self._inside_script or self._inside_style:
            self._current_chunks.append(data)


def find_css_dependencies(style_blocks):
    deps = []
    url_pattern = re.compile(r"url\(\s*(['\"]?)([^)'\"\s]+)\1\s*\)", re.I)
    import_pattern = re.compile(r"@import\s+(?:url\(\s*)?(['\"]?)([^)'\";\s]+)\1\s*\)?", re.I)
    for css in style_blocks:
        for match in import_pattern.finditer(css):
            ref = match.group(2)
            if not DependencyParser.is_embedded(ref):
                deps.append(("CSS @import", ref))
        for match in url_pattern.finditer(css):
            ref = match.group(2)
            if not DependencyParser.is_embedded(ref):
                deps.append(("CSS url()", ref))
    return deps


def find_script_dependencies(script_blocks):
    deps = []
    import_pattern = re.compile(
        r"""(?:^|[^\w$])(?:import|export)\s+(?:[^'"]*?\s+from\s+)?['"]((?:https?:)?//[^'"]+|\.{1,2}/[^'"]+|/[^'"]+)['"]"""
        r"""|import\(\s*['"]((?:https?:)?//[^'"]+|\.{1,2}/[^'"]+|/[^'"]+)['"]\s*\)""",
        re.M,
    )
    network_pattern = re.compile(
        r"""(?:fetch\s*\(\s*|\.open\s*\(\s*['"][A-Z]+['"]\s*,\s*)['"]((?:https?:)?//[^'"]+)['"]""",
        re.I,
    )
    for is_module, content in script_blocks:
        if is_module:
            for match in import_pattern.finditer(content):
                specifier = match.group(1) or match.group(2)
                deps.append(("ES module import", specifier))
        else:
            for match in re.finditer(r"""import\(\s*['"]((?:https?:)?//[^'"]+|\.{1,2}/[^'"]+|/[^'"]+)['"]\s*\)""", content):
                deps.append(("dynamic import()", match.group(1)))
        for match in network_pattern.finditer(content):
            deps.append(("network call", match.group(1)))
    return deps


def main():
    parser = argparse.ArgumentParser(description="Validate an offline standalone HTML prototype.")
    parser.add_argument("html", type=Path)
    parser.add_argument("--require", action="append", default=[], help="Text that must appear; repeatable.")
    args = parser.parse_args()

    if not args.html.is_file():
        print(f"ERROR: file not found: {args.html}", file=sys.stderr)
        return 2

    text = args.html.read_text(encoding="utf-8")
    document = DependencyParser()
    document.feed(text)

    css_dependencies = find_css_dependencies(document.style_blocks)
    script_dependencies = find_script_dependencies(document.script_blocks)
    missing = [value for value in args.require if value not in text]
    errors = []

    if document.external_dependencies:
        errors.extend(f"external or relative dependency {kind}: {value}" for kind, value in document.external_dependencies)
    if css_dependencies:
        errors.extend(f"non-embedded {kind}: {value}" for kind, value in css_dependencies)
    if script_dependencies:
        errors.extend(f"non-offline {kind}: {value}" for kind, value in script_dependencies)
    if document.inline_scripts == 0:
        errors.append("no nonempty inline script found")
    if document.inline_styles == 0:
        errors.append("no nonempty inline style found")
    if missing:
        errors.extend(f"missing required text: {value}" for value in missing)

    inline_svg_count = len(re.findall(r"<svg\b", text, re.I))
    print(f"file={args.html}")
    print(f"bytes={len(text.encode('utf-8'))}")
    print(f"inline_scripts={document.inline_scripts}")
    print(f"inline_styles={document.inline_styles}")
    print(f"inline_svg={inline_svg_count}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print("result=passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
