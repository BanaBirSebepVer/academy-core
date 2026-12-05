#!/usr/bin/env python3
"""
Academy Theme - Automated JavaScript Module Bundler
Location: scripts/bundle_js.py (exposed as `bundle exec academy-bundle-js`)
-----------------------------------------------------------------------------
Concatenates and scopes capability-specific JavaScript modules into a single
`assets/js/bundle.js` without requiring Node.js. When invoked in a downstream
repository, any matching file in `<site>/assets/js/modules/` overrides the
default module from `academy-theme`.
"""

import argparse
import os
import re
import sys
from pathlib import Path

GEM_ROOT = Path(__file__).resolve().parent.parent

# Strict concatenation order respecting inter-module dependencies
MODULE_ORDER = [
    "navigation.js",
    "scroll.js",
    "citation/apa.js",
    "citation/ieee.js",
    "citation/oxford.js",
    "citation/bibtex.js",
    "citation/index.js",
    "publications.js",
    "archive.js",
    "network.js",
    "lesson.js",
    "contact/clipboard.js",
    "contact/index.js",
    "schema.js",
    "analytics.js",
]


def indent_code(code: str, spaces: int = 2) -> str:
    prefix = " " * spaces
    return "\n".join(prefix + line if line.strip() else line for line in code.splitlines())


def process_module(file_path: Path, mod_name: str) -> str:
    if not file_path.exists():
        print(f"[ERROR] Required module not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    content = file_path.read_text(encoding="utf-8")

    lines = []
    for line in content.splitlines():
        if re.match(r"^\s*import\s+", line):
            continue
        if re.match(r"^\s*export\s+default\s+[a-zA-Z0-9_$]+;\s*$", line):
            continue
        if re.match(r"^\s*export\s*\{[^}]+\};\s*$", line):
            continue
        line = re.sub(r"^\s*export\s+default\s+function\s+", "function ", line)
        line = re.sub(r"^\s*export\s+function\s+", "function ", line)
        lines.append(line)

    code = "\n".join(lines).strip()

    prepends = []
    if mod_name == "citation/index.js":
        prepends.extend([
            "const formatApa = window.formatApa;",
            "const formatIeee = window.formatIeee;",
            "const formatOxford = window.formatOxford;",
            "const generateBibTeX = window.generateBibTeX;",
        ])
    elif mod_name == "publications.js":
        prepends.append("const initCitationModule = window.initCitationModule;")
    elif mod_name == "contact/index.js":
        prepends.append("const setupClipboard = window.setupClipboard;")

    if prepends:
        code = "\n".join(prepends) + "\n\n" + code

    exposures = []
    if mod_name == "citation/apa.js":
        exposures.append("window.formatApa = formatApa;")
    elif mod_name == "citation/ieee.js":
        exposures.append("window.formatIeee = formatIeee;")
    elif mod_name == "citation/oxford.js":
        exposures.append("window.formatOxford = formatOxford;")
    elif mod_name == "citation/bibtex.js":
        exposures.append("window.generateBibTeX = generateBibTeX;")
        exposures.append("window.CitationFormats = window.CitationFormats || {}; window.CitationFormats.bibtex = generateBibTeX;")
    elif mod_name == "citation/index.js":
        exposures.extend([
            "window.initCitationModule = initCitationModule;",
            "window.registerCitationStyle = registerCitationStyle;",
            "window.generateCitation = generateCitation;",
            "window.copyBibTeXAction = copyBibTeXAction;",
            "window.exportBibTeXAction = exportBibTeXAction;",
        ])
    elif mod_name == "publications.js":
        exposures.append("window.initPublications = initPublications;")
    elif mod_name == "contact/clipboard.js":
        exposures.append("window.setupClipboard = setupClipboard;")
    elif mod_name == "contact/index.js":
        exposures.append("window.initContact = initContact;")
    elif mod_name == "network.js":
        exposures.append("window.initNetwork = initNetwork;")
    elif mod_name == "analytics.js":
        exposures.append("window.initAnalytics = initAnalytics;")

    if exposures:
        code = code + "\n\n  // Global module bridge\n  " + "\n  ".join(exposures)

    return (
        f"// =============================================================================\n"
        f"// Module: {mod_name}\n"
        f"// =============================================================================\n"
        f"(function () {{\n"
        f"{indent_code(code, 2)}\n"
        f"}})();\n"
    )


def build_bundle(site_root: Path) -> None:
    site_modules_dir = site_root / "assets" / "js" / "modules"
    gem_modules_dir = GEM_ROOT / "assets" / "js" / "modules"
    bundle_output = site_root / "assets" / "js" / "bundle.js"

    print(f"[INFO] Bundling JavaScript modules for {site_root}...")
    bundle_parts = [
        "/**",
        " * Academy Theme - Unified JavaScript Bundle",
        " * Generated automatically by academy-bundle-js (scripts/bundle_js.py)",
        " * DO NOT EDIT DIRECTLY. Edit individual modules under assets/js/modules/",
        " */",
        "",
    ]

    for mod in MODULE_ORDER:
        candidate = site_modules_dir / mod
        if candidate.is_file():
            source_label = "site" if site_root.resolve() != GEM_ROOT.resolve() else "theme"
            file_path = candidate
        else:
            source_label = "theme"
            file_path = gem_modules_dir / mod
        print(f"  -> Adding {mod} ({source_label})")
        bundle_parts.append(process_module(file_path, mod))

    final_content = "\n".join(bundle_parts)
    bundle_output.parent.mkdir(parents=True, exist_ok=True)
    bundle_output.write_text(final_content, encoding="utf-8")
    print(f"[SUCCESS] Generated {bundle_output} ({len(final_content):,} bytes, {len(MODULE_ORDER)} modules).")


def main(argv=None) -> int:
    default_root = os.environ.get("ACADEMY_SITE_ROOT") or str(Path.cwd())
    parser = argparse.ArgumentParser(description="Bundle Academy JavaScript modules into assets/js/bundle.js.")
    parser.add_argument("--root", default=default_root, help="Target site or theme root directory.")
    args = parser.parse_args(argv)
    build_bundle(Path(args.root).resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
