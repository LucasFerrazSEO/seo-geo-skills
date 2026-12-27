#!/usr/bin/env python3
"""Validate the plugin: manifests, every SKILL.md, script paths and offline examples.

Standard library only. Exit code 1 on any failure.
"""
import gzip
import http.server
import json
import os
import re
import subprocess
import sys
import tempfile
import threading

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
    templates = sorted(os.path.join(p, f) for p, _d, files in os.walk(s("schema-graph", "templates"))
                       for f in files if f.endswith((".json", ".jsonld")))
    expect("schema-graph: every template, .jsonld included",
           [s("schema-graph", "scripts", "jsonld_graph_check.py")] + templates,
           "47 graph(s) in 47 file(s)", codes=(0,))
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


def check_round_logger():
    logger = os.path.join(SKILLS, "ai-visibility-measure", "scripts", "citation_round_logger.py")
    with tempfile.TemporaryDirectory() as tmp:
        rounds = os.path.join(tmp, "rounds.json")
        log = [logger, "--file", rounds, "log", "--assistant", "chatgpt", "--prompt", "p", "--brand", "A"]
        expect("round logger: brand without position", log, "needs a matching --position", codes=(2,))
        expect("round logger: position and absent", log + ["--position", "1", "--absent"], "not both", codes=(2,))
        if os.path.exists(rounds):
            fail("round logger: refused round was written")
        expect("round logger: valid round", log + ["--position", "2"], "Round recorded", codes=(0,))
        expect("round logger: absent", log + ["--absent"], "Round recorded", codes=(0,))
        expect("round logger: report", [logger, "--file", rounds, "report"], "1/2 round(s) (50%", codes=(0,))


ACCENTED = "Manutenção e criação de páginas"


class AccentedSite(http.server.BaseHTTPRequestHandler):
    """/ is UTF-8 and /latin is Windows-1252, both without charset in the HTTP header."""

    def do_GET(self):  # noqa: N802
        path = self.path.split("?")[0]
        body = ""
        if path != "/robots.txt":
            body = ("<html><head><title>%s</title></head><body><main><h1>%s</h1><p>%s</p>"
                    '<a href="/latin">%s</a></main></body></html>' % ((ACCENTED,) * 4))
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(body.encode("cp1252" if path == "/latin" else "utf-8"))

    def log_message(self, *_args):
        pass


def check_encoding():
    """Pages with no charset in the HTTP header keep their accents."""
    copies = {}
    for folder, _d, files in os.walk(SKILLS):
        for fn in files:
            if fn.endswith(".py"):
                with open(os.path.join(folder, fn), encoding="utf-8") as f:
                    m = re.search(r"^def decode_html\(.*?(?=^\S)", f.read(), re.S | re.M)
                if m:
                    copies[fn] = m.group(0).strip()
    if len(copies) != 6 or len(set(copies.values())) != 1:
        fail(f"decode_html: expected 6 identical copies, found {sorted(copies)}")
        return
    scope = {"re": re}
    exec(next(iter(copies.values())), scope)  # noqa: S102
    decode, text = scope["decode_html"], "ação"
    for label, raw, header, expected in (
            ("utf-8, nothing declared", text.encode(), "text/html", text),
            ("utf-8 with BOM", text.encode("utf-8-sig"), "text/html", text),
            ("utf-8 under a Latin-1 header", text.encode(), "text/html; charset=ISO-8859-1", text),
            ("Windows-1252, nothing declared", "ação “x”".encode("cp1252"), "", "ação “x”"),
            ("charset in the header", "日本".encode("shift_jis"), 'text/html; charset="Shift_JIS"', "日本"),
            ("charset in the meta", b"<meta charset=iso-8859-2>" + "łó".encode("iso-8859-2"), "text/html",
             "<meta charset=iso-8859-2>łó"),
            ("unknown charset", text.encode(), "text/html; charset=nope", text)):
        if decode(raw, header) != expected:
            fail(f"decode_html, {label}: {decode(raw, header)!r}")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), AccentedSite)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % server.server_port
    s = lambda *p: os.path.join(SKILLS, *p)  # noqa: E731
    try:
        with tempfile.TemporaryDirectory() as tmp:
            qr, out = s("quality-rater", "scripts", "qr.py"), os.path.join(tmp, "qr")
            for page in ("/", "/latin"):
                expect(f"encoding: page to markdown {page}",
                       [s("ai-readiness", "scripts", "page_to_ai_markdown.py"), base + page], ACCENTED,
                       cwd=tmp, codes=(0,))
                run([qr, "collect", "--url", base + page, "--out", out])
            for page_id in ("1", "2"):
                expect(f"encoding: quality-rater page {page_id}", [qr, "sheet", page_id, "--out", out],
                       "T: " + ACCENTED, codes=(0,))
            links = os.path.join(tmp, "links.json")
            run([s("site-structure", "scripts", "internal_link_audit.py"), base + "/", "--delay", "0",
                 "--max-urls", "3", "--json", links])
            with open(links, encoding="utf-8") as f:
                anchors = [e["anchor"] for e in json.load(f)["edges"]]
            if len(anchors) < 2 or set(anchors) != {ACCENTED}:
                fail(f"internal_link_audit: anchors {anchors}")
            else:
                print("ok   encoding: internal link anchors")
    finally:
        server.shutdown()


class LinkSite(http.server.BaseHTTPRequestHandler):
    """/ is a page; /down fails; /file is not HTML; /sitemap.xml.gz is an index of a sitemap with an image."""

    def do_GET(self):  # noqa: N802
        base = "http://127.0.0.1:%d" % self.server.server_port
        ns = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
        status, kind, body = 200, "text/html", b'<main><a href="/linked">Linked page</a> <a href="http://x:bad/">x</a></main>'
        if self.path == "/robots.txt":
            kind, body = "text/plain", b"User-agent: *\nDisallow: /private\n"
        elif self.path == "/down":
            status, body = 500, b""
        elif self.path == "/file":
            kind, body = "application/pdf", b"%PDF"
        elif self.path == "/sitemap.xml.gz":
            kind = "application/gzip"
            body = gzip.compress(f"<sitemapindex {ns}><sitemap><loc>{base}/pages.xml</loc></sitemap></sitemapindex>".encode())
        elif self.path == "/cut.xml.gz":
            kind, body = "application/gzip", gzip.compress(b"<urlset></urlset>")[:12]
        elif self.path == "/pages.xml":
            kind = "application/xml"
            body = (f'<urlset {ns} xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'
                    f"<url><loc>{base}/</loc></url><url><loc>{base}/linked</loc></url><url><loc>{base}/orphan</loc>"
                    f"<image:image><image:loc>{base}/photo</image:loc></image:image></url></urlset>").encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    do_HEAD = do_GET  # noqa: N815

    def log_message(self, *_args):
        pass


def check_link_audit():
    """An unread start page is an error, and the sitemap gives pages only, also when compressed."""
    audit = os.path.join(SKILLS, "site-structure", "scripts", "internal_link_audit.py")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), LinkSite)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % server.server_port
    try:
        for path, reason in (("/down", "HTTP 500"), ("/private", "blocked by robots.txt"), ("/file", "not an HTML page")):
            expect(f"link audit: start page {path}", [audit, base + path, "--delay", "0"],
                   f"could not read the start page {base}{path}: {reason}", codes=(2,))
        expect("link audit: truncated sitemap", [audit, base + "/", "--sitemap", base + "/cut.xml.gz", "--delay", "0"],
               "invalid gzip data", codes=(0,))
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "links.json")
            expect("link audit: compressed sitemap", [audit, "--sitemap", base + "/sitemap.xml.gz", "--delay", "0",
                                                      "--json", out], "sitemap: 3 URL(s)", codes=(0,))
            if os.path.exists(out):
                with open(out, encoding="utf-8") as f:
                    data = json.load(f)
                if data["sitemap"] != [base + p for p in ("/", "/linked", "/orphan")]:
                    fail(f"link audit: sitemap {data['sitemap']}")
                orphans = [x for x in data["findings"] if x["rule"].startswith("orphan")]
                if len(orphans) != 1 or "/orphan" not in orphans[0]["message"]:
                    fail(f"link audit: orphans {orphans}")
    finally:
        server.shutdown()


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
        empty = os.path.join(tmp, "empty")
        expect("quality-rater: triage of an empty folder", [qr, "triage", "--out", empty], "run collect first",
               codes=(1,))
        if os.path.exists(os.path.join(empty, "triage.csv")):
            fail("quality-rater: triage of an empty folder wrote a file")
        # --query is per page: page 2 has one, page 1 (collected before) and page 3 do not
        for url, query in (("b", ["--query", "example term"]), ("c", [])):
            run([qr, "collect", "--url", "https://example.com/" + url, "--html", page] + query + out)
        for page_id, expected in (("1", False), ("2", True), ("3", False)):
            _code, sheet = run([qr, "sheet", page_id] + out)
            if ('Q: "example term"' in sheet) != expected:
                fail(f"quality-rater: query in the sheet of page {page_id} should be {expected}")
        expect("quality-rater: answer of a page without query", [qr, "answer", "3", answer] + out,
               "3 ok (17 answers)", codes=(0,))
        expect("quality-rater: new query on a collected page",
               [qr, "collect", "--url", "https://example.com/", "--html", page, "--query", "other"] + out,
               "collected 1 of 1", codes=(0,))
        expect("quality-rater: new query discards the old answer", [qr, "rate", "1"] + out,
               "no rubric answer", codes=(0,))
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
    check_round_logger()
    check_encoding()
    check_link_audit()
    check_quality_rater()
    check_help_language()
    if errors:
        print(f"\n{len(errors)} failure(s)")
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
