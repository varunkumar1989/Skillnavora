"""Complete guides (Claude, ChatGPT, Git & GitHub): hub pages, one page per lesson, the PDFs and the artifact sources.
Content: tools/aiguides/*.py. Renderer: tools/aiguides/render.py. Called from tools/gen_site.py."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "aiguides"))
import render as R


def pages():
    """(path, title, description, body, active) for every guide page."""
    out = []
    for g in R.guides():
        n = len(g["lessons"])
        out.append((f"{g['id']}-guide.html", f"{g['title']} · SkillNavora",
                    f"{g['title']}: {g['subtitle'].lower()}. {n} lessons with steps, real examples, quick checks and official sources, checked {g['checked']}.",
                    R.hub_body(g), g.get("active", "tools.html")))
        for i, l in enumerate(g["lessons"], 1):
            out.append((f"{g['id']}-{l['slug']}.html", f"{l['title']} · {g['title']} · SkillNavora",
                        l["lead"][:155], R.lesson_page_body(g, i), g.get("active", "tools.html")))
        out.append((f"{g['id']}-complete-guide-interactive.html", f"{g['title']}: interactive · SkillNavora",
                    f"The {g['title']} as one interactive page, with progress you can mark in this browser.",
                    R.book_html(g, interactive=True), g.get("active", "tools.html")))
    return out


def build_pdfs(root):
    """Writes handbook/<Guide>.pdf for each guide (A4, page numbers, real footer)."""
    rendered = R.write_all()
    made = {}
    for g in R.guides():
        src = rendered[g["id"]][0]
        dst = os.path.join(root, g["pdf"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run(["node", os.path.join(root, "tools", "aihandbook", "render_pdf.js"), src, dst, "", g["title"]],
                       check=True, timeout=600)
        made[g["id"]] = dst
    return made


def hub_card():
    """A banner for the Tool tutorials page linking the three guides."""
    cards = "".join(
        f'<a class="g-card" href="{g["id"]}-guide.html" style="text-decoration:none;color:inherit;display:block;border:1px solid var(--line);border-radius:16px;padding:16px;background:var(--surface)">'
        f'<small style="color:var(--mu)">{len(g["lessons"])} lessons · checked {g["checked"]}</small><b style="display:block;font-size:17px;margin:4px 0">{g["title"]}</b>'
        f'<small style="color:var(--mu)">{g["subtitle"]}</small></a>'
        for g in R.guides() if g.get("tools_card", True))
    return ('<section id="complete-guides" style="padding:24px 0 0;scroll-margin-top:90px"><div class="wrap"><div class="kicker">New · complete guides</div>'
            '<h2 style="margin:4px 0 6px">Claude, ChatGPT, and Git &amp; GitHub: complete guides</h2>'
            '<p class="meta" style="margin:0 0 14px;max-width:70ch">Step-by-step lessons on memory, skills, connectors, plugins, Projects, plugins for ChatGPT, Codex, Git and GitHub, checked against official documentation in November 2026. Each guide has a PDF and an interactive version.</p>'
            f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px">{cards}</div></div></section>')





def tech101_card(wrap=True):
    """A card for the Tech 101 session (PM course and AI Master Course)."""
    g = next(x for x in R.guides() if x["id"] == "tech101")
    items = "".join(f'<li><a href="/{g["id"]}-{l["slug"]}.html">{R.E(l["title"].split(":")[0])}</a></li>' for l in g["lessons"])
    inner = ('<div id="tech-101" style="border:1px solid var(--line);border-radius:16px;padding:18px;background:var(--surface);margin:18px 0;scroll-margin-top:90px">'
             '<div class="kicker">PM course · Tech 101 session</div>'
             f'<h2 style="margin:4px 0 6px">{g["title"]}: complete notes</h2>'
             f'<p class="meta" style="margin:0 0 10px;max-width:75ch">{R.E(g["intro"])}</p>'
             f'<ol style="columns:2 260px;margin:0 0 12px;padding-left:20px">{items}</ol>'
             f'<p style="margin:0;display:flex;flex-wrap:wrap;gap:8px"><a class="btn btn-primary" href="/{g["id"]}-guide.html">Read the lessons</a>'
             f'<a class="btn btn-line" href="/{g["pdf"]}">Download the PDF</a>'
             f'<a class="btn btn-line" href="/{g["id"]}-complete-guide-interactive.html">Interactive version</a></p></div>')
    return f'<section style="padding:8px 0 0"><div class="wrap">{inner}</div></section>' if wrap else inner


def link_module9(out):
    """Adds the Tech 101 card to PM handbook Module 9 (a copied page, so this runs on every build)."""
    p = os.path.join(out, "handbooks", "pm", "m09.html")
    if not os.path.exists(p):
        return 0
    s = open(p, encoding="utf-8").read()
    a, b = "<!--tech101-->", "<!--/tech101-->"
    if a in s:
        s = s[:s.index(a)] + s[s.index(b) + len(b):]
    btn = 'style="display:inline-block;padding:8px 14px;border-radius:999px;border:1px solid var(--accent);text-decoration:none;font-weight:600"'
    card = (a + tech101_card(wrap=False).replace('href="/', 'href="../../').replace('class="btn btn-primary"', btn).replace('class="btn btn-line"', btn)
            .replace('class="kicker"', 'style="font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)"').replace('class="meta"', '') + b)
    i = s.index("</header>", s.index('class="page-head"')) + len("</header>")
    s = s[:i] + card + s[i:]
    open(p, "w", encoding="utf-8").write(s)
    n = 1
    p = os.path.join(out, "handbooks", "index.html")
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        if a in s:
            s = s[:s.index(a)] + s[s.index(b) + len(b):]
        g = next(x for x in R.guides() if x["id"] == "tech101")
        rows = "".join(f'<li data-s="tech 101 {R.E(l["title"].lower())}"><span class="n">T{i:02d}</span><span class="t"><a href="../{g["id"]}-{l["slug"]}.html">{R.E(l["title"])}</a></span></li>'
                       for i, l in enumerate(g["lessons"], 1))
        blk = (f'{a}<details class="blk" open id="tech-101"><summary><span class="bt">Tech 101 session (Module 9 companion)</span><span class="bm">{len(g["lessons"])} lessons · PDF</span></summary>'
               f'<p style="margin:8px 0">{R.E(g["intro"])}</p><p class="acts" style="margin:8px 0"><a class="btn p" href="../{g["id"]}-guide.html">Read the Tech 101 lessons</a>'
               f'<a class="btn" href="../read.html?doc={g["pdf"]}">Tech 101 PDF</a><a class="btn" href="../{g["id"]}-complete-guide-interactive.html">Interactive version</a></p>'
               f'<ol class="rows">{rows}</ol></details>{b}')
        i = s.index('<details class="blk"', s.index('id="tab-pm"'))
        s = s[:i] + blk + s[i:]
        open(p, "w", encoding="utf-8").write(s)
        n += 1
    return n


if __name__ == "__main__":
    root = os.path.dirname(HERE)
    print(build_pdfs(root))
