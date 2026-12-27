#!/usr/bin/env python3
"""Validate the plugin: manifests, every SKILL.md, script paths and offline examples.

Standard library only. Exit code 1 on any failure.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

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
    # every script compiles
    sdir = os.path.join(folder, "scripts")
    if os.path.isdir(sdir):
        for fn in sorted(os.listdir(sdir)):
            if not fn.endswith(".py"):
                continue
            with open(os.path.join(sdir, fn), encoding="utf-8") as f:
                source = f.read()
            try:
                compile(source, fn, "exec")
            except SyntaxError as e:
                fail(f"{name}/{fn}: does not compile: {e}")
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
            s("cannibalization", "examples", "gsc-export-example.csv")], "split query(ies)")
    expect("cannibalization: serp overlap",
           [s("cannibalization", "scripts", "serp_overlap.py"),
            s("cannibalization", "examples", "busca-a.json"),
            s("cannibalization", "examples", "busca-b.json")], "shared ->")
    expect("cannibalization: dominant type",
           [s("cannibalization", "scripts", "serp_dominant_type.py"),
            s("cannibalization", "examples", "serp-mista.json")], "/10")
    expect("pt-br-prose-lint: patterns",
           [s("pt-br-prose-lint", "scripts", "ai_prose_patterns_pt.py"),
            s("pt-br-prose-lint", "examples", "texto-exemplo.md")], "WARNING")
    expect("topical-map: validate template",
           ["-m", "topicalmap", "validate", os.path.join("templates", "topical-map.json")],
           "0 error(s)", cwd=s("topical-map"), codes=(0,))
    expect("ai-readiness: robots against bot list",
           [s("ai-readiness", "scripts", "ai_bots_check.py"),
            os.path.join(ROOT, "tests", "fixtures", "robots.txt")], "GPTBot")
    page = os.path.join(ROOT, "tests", "fixtures", "page.html")
    for script, needle in (("citability_lint.py", "paragraph(s)"), ("chunk_boundary_lint.py", "section(s)"),
                           ("heading_structure_lint.py", "heading(s)"), ("faq_schema_parity_check.py", "visible:"),
                           ("anti_citation_directives_check.py", "directive")):
        expect(f"geo-lint: {script}", [s("geo-lint", "scripts", script), page], needle)
    expect("schema-graph: jsonld graph", [s("schema-graph", "scripts", "jsonld_graph_check.py"), page], "")
    expect("schema-graph: .jsonld file",
           [s("schema-graph", "scripts", "jsonld_graph_check.py"),
            s("schema-graph", "templates", "advocacia.jsonld")], "1 graph(s) in 1 file(s)")
    expect("ai-traffic: crawler log",
           [s("ai-traffic", "scripts", "ai_crawler_log_parser.py"),
            s("ai-traffic", "examples", "access-example.log")], "GPTBot", codes=(0,))
    expect("ai-traffic: GA4 referrers",
           [s("ai-traffic", "scripts", "ai_referrer_report.py"),
            s("ai-traffic", "examples", "ga4-traffic-acquisition-example.csv")], "chatgpt", codes=(0,))
    expect("ai-traffic: GA4 regex",
           [s("ai-traffic", "scripts", "ai_referrer_report.py"), "--print-regex"], "perplexity", codes=(0,))
    expect("snippet-check: pixel width",
           [s("snippet-check", "scripts", "snippet_pixel_measure.py"), "--title", "Example title"],
           "within the limit", codes=(0,))
    expect("snippet-check: Portuguese option name as alias",
           [s("snippet-check", "scripts", "snippet_pixel_measure.py"), "--titulo", "Example title"],
           "within the limit", codes=(0,))
    expect("ai-readiness: llms.txt lint",
           [s("ai-readiness", "scripts", "llms_txt_lint.py"),
            os.path.join(ROOT, "tests", "fixtures", "llms.txt")], "")


def check_quality_rater():
    """Whole flow of the quality-rater on a local HTML file, with no network."""
    qr = os.path.join(SKILLS, "quality-rater", "scripts", "qr.py")
    page = os.path.join(ROOT, "tests", "fixtures", "page.html")
    answer = ('tp=biz pr=3 ym=0 yc=n fl=- ef=1 or=2 sk=1 ac=2 mp=2 ti=2 ad=2 xp=2 es=2 au=2 tr=2 wi=1 cr=1 '
              '| "Example builds websites"')
    with tempfile.TemporaryDirectory() as tmp:
        out = ["--out", os.path.join(tmp, "out")]
        for label, args, needle in (
                ("collect", ["collect", "--url", "https://example.com/", "--html", page, "--locale", "en-US"],
                 "collected 1 of 1"),
                ("triage", ["triage"], "judge (ids): 1"),
                ("sheet", ["sheet", "1"], "F: 48 words"),
                ("answer", ["answer", "1", answer], "1 ok (17 answers)"),
                ("rate", ["rate", "1"], "PQ Low |"),
                ("report", ["report"], "1 judged | Low 1"),
                ("Portuguese command name as alias", ["notar", "1"], "PQ Low |")):
            expect(f"quality-rater: {label}", [qr] + args + out, needle, codes=(0,))
        for fn in ("site-report.md", "site-report.html"):
            if not any(fn in files for _p, _d, files in os.walk(tmp)):
                fail(f"quality-rater: {fn} not written")


def check_help_language():
    """--help of every script runs and is in English (Portuguese aliases aside)."""
    portuguese = re.compile(r"[ãõç]|\b(arquivo|padrão|não|uma|para|página|código|saída|limiar|grava|mostra)\b", re.I)
    for name in sorted(os.listdir(SKILLS)):
        folder = os.path.join(SKILLS, name, "scripts")
        for fn in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            if not fn.endswith(".py") or fn.startswith("qr_"):
                continue
            code, out = run([os.path.join(folder, fn), "--help"])
            hit = portuguese.search(re.sub(r"--[\w-]+", "", out))
            if code != 0 or hit:
                fail(f"{name}/{fn} --help: exit {code}, Portuguese text: {hit and hit.group(0)!r}")
    print("ok   --help of every script")


def check_data():
    """Counts stated in the README and in SKILL.md must match the data."""
    def load(*p):
        with open(os.path.join(SKILLS, *p), encoding="utf-8") as f:
            return json.load(f)

    def count(label, value, expected):
        if value != expected:
            fail(f"{label}: {value}, the documentation says {expected}")

    directories = load("local-seo", "data", "directories.json")["directories"]
    count("directories", len(directories), 326)
    count("directory countries", len({d["country"] for d in directories} - {"INTL"}), 14)
    count("profile fields", len(load("local-seo", "data", "business-profile-fields.json")["fields"]), 26)
    count("review platforms", len(load("local-seo", "data", "review-policies.json")["platforms"]), 11)
    count("international cases", len(load("international-seo", "data", "cases.json")["cases"]), 16)
    count("url structures", len(load("international-seo", "data", "url-structures.json")["sites"]), 14)
    count("backlink types", len(load("backlink-types", "data", "backlinks.json")["types"]), 29)
    count("prompts", len(load("ai-visibility-measure", "data", "prompts.json")["prompts"]), 374)
    count("councils", len(load("brazil-compliance", "data", "professions.json")["councils"]), 11)
    count("sectors", len(load("brazil-compliance", "data", "sectors.json")["sectors"]), 14)
    count("requirements", len(load("brazil-compliance", "data", "website-obligations.json")["requirements"]), 39)
    count("checklists", len(os.listdir(os.path.join(SKILLS, "website-checklists", "checklists"))), 20)
    templates = os.path.join(SKILLS, "schema-graph", "templates")
    count("Brazilian templates", len([f for f in os.listdir(templates) if f.endswith(".jsonld")]), 12)
    count("international templates",
          sum(len(f) for _p, _d, f in os.walk(os.path.join(templates, "international"))), 35)
    # every file named in the website-checklists tables exists
    folder = os.path.join(SKILLS, "website-checklists")
    existing = {f for _p, _d, files in os.walk(folder) for f in files}
    with open(os.path.join(folder, "SKILL.md"), encoding="utf-8") as f:
        for name in set(re.findall(r"`([\w-]+\.md)`", f.read())):
            if name not in existing:
                fail(f"website-checklists: {name} not found")


def main():
    check_manifests()
    check_data()
    names = sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d)))
    for name in names:
        check_skill(name)
    print(f"{len(names)} skills checked")
    check_examples()
    check_quality_rater()
    check_help_language()
    if errors:
        print(f"\n{len(errors)} failure(s)")
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
