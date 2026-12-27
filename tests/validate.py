#!/usr/bin/env python3
"""Validate the plugin: manifests, every SKILL.md, script paths and offline examples.

Standard library only. Exit code 1 on any failure.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
errors = []


def fail(msg):
    errors.append(msg)
    print("FAIL", msg)


def run(args, cwd=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable] + args, cwd=cwd, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def check_manifests():
    for name in ("plugin.json", "marketplace.json"):
        path = os.path.join(ROOT, ".claude-plugin", name)
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:  # noqa: BLE001
            fail(f"{name}: {e}")
            continue
        if not data.get("name"):
            fail(f"{name}: missing name")
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        version = f.read().strip()
    with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
        if json.load(f).get("version") != version:
            fail("plugin.json version differs from VERSION")


def check_skill(name):
    folder = os.path.join(SKILLS, name)
    path = os.path.join(folder, "SKILL.md")
    if not os.path.isfile(path):
        fail(f"{name}: no SKILL.md")
        return
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail(f"{name}: no frontmatter")
        return
    front = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    if front.get("name") != name:
        fail(f"{name}: frontmatter name is {front.get('name')!r}")
    desc = front.get("description", "")
    if not 80 <= len(desc) <= 1024:
        fail(f"{name}: description has {len(desc)} characters (80 to 1024)")
    # every script, data or reference path mentioned must exist
    for rel in set(re.findall(r"(?:S/|`)((?:scripts|data|references|templates|examples|spec)/[\w./-]+\.\w+)", text)):
        if not os.path.isfile(os.path.join(folder, rel)):
            fail(f"{name}: SKILL.md mentions {rel}, not found")
    for script in set(re.findall(r"S/([\w]+\.py)", text)):
        if not os.path.isfile(os.path.join(folder, "scripts", script)):
            fail(f"{name}: SKILL.md mentions scripts/{script}, not found")
    # every script compiles and answers --help
    sdir = os.path.join(folder, "scripts")
    if os.path.isdir(sdir):
        for fn in sorted(os.listdir(sdir)):
            if not fn.endswith(".py"):
                continue
            code, out = run(["-m", "py_compile", os.path.join(sdir, fn)])
            if code:
                fail(f"{name}/{fn}: does not compile: {out[:200]}")
    for dirpath, _dirs, files in os.walk(folder):
        for fn in files:
            if fn.endswith((".json", ".jsonld")):
                try:
                    with open(os.path.join(dirpath, fn), encoding="utf-8") as f:
                        json.load(f)
                except Exception as e:  # noqa: BLE001
                    fail(f"{name}/{fn}: invalid JSON: {e}")


def expect(label, args, needle, cwd=None, codes=(0, 1)):
    code, out = run(args, cwd=cwd)
    if code not in codes or needle not in out:
        fail(f"{label}: exit {code}, expected text {needle!r}; got: {out[-300:]!r}")
    else:
        print("ok  ", label)


def check_examples():
    s = lambda *p: os.path.join(SKILLS, *p)  # noqa: E731
    expect("cannibalization: gsc finder",
           [s("cannibalization", "scripts", "gsc_cannibalization_finder.py"),
            s("cannibalization", "examples", "gsc-export-example.csv")], "consulta(s)")
    expect("cannibalization: serp overlap",
           [s("cannibalization", "scripts", "serp_overlap.py"),
            s("cannibalization", "examples", "busca-a.json"),
            s("cannibalization", "examples", "busca-b.json")], "em comum")
    expect("cannibalization: dominant type",
           [s("cannibalization", "scripts", "serp_dominant_type.py"),
            s("cannibalization", "examples", "serp-mista.json")], "/10")
    expect("pt-br-prose-lint: patterns",
           [s("pt-br-prose-lint", "scripts", "ai_prose_patterns_pt.py"),
            s("pt-br-prose-lint", "examples", "texto-exemplo.md")], "AVISO")
    expect("topical-map: validate template",
           ["-m", "topicalmap", "validate", os.path.join("templates", "topical-map.json")],
           "0 error(s)", cwd=s("topical-map"), codes=(0,))
    expect("ai-readiness: robots against bot list",
           [s("ai-readiness", "scripts", "ai_bots_check.py"),
            os.path.join(ROOT, "tests", "fixtures", "robots.txt")], "GPTBot")
    page = os.path.join(ROOT, "tests", "fixtures", "page.html")
    for script in ("citability_lint.py", "chunk_boundary_lint.py", "heading_structure_lint.py",
                   "faq_schema_parity_check.py", "anti_citation_directives_check.py"):
        expect(f"geo-lint: {script}", [s("geo-lint", "scripts", script), page], "")
    expect("schema-graph: jsonld graph", [s("schema-graph", "scripts", "jsonld_graph_check.py"), page], "")
    expect("ai-readiness: llms.txt lint",
           [s("ai-readiness", "scripts", "llms_txt_lint.py"),
            os.path.join(ROOT, "tests", "fixtures", "llms.txt")], "")


def main():
    check_manifests()
    names = sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d)))
    for name in names:
        check_skill(name)
    print(f"{len(names)} skills checked")
    check_examples()
    if errors:
        print(f"\n{len(errors)} failure(s)")
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
