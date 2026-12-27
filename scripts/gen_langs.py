import json, re, os

BASE="https://thepixtool.pages.dev"
TOOLS=["jpg-to-pdf","pdf-to-jpg","compress-pdf","compress-image","merge-pdf","edit-pdf","passport-photo","convert-images","resume-builder","qr-generator","invoice-generator"]
LANGS=["ar","bn","de","es","fr","gu","hi","id","it","ja","ko","nl","pl","pt","ru","th","tr","vi","zh"]

def load(lang):
    return json.load(open(f"scripts/tr_{lang}.json"))

def head_fix(t, lang, canonical, title, desc):
    t=t.replace('<html lang="en">', f'<html lang="{lang}">')
    t=re.sub(r"<title>.*?</title>", f"<title>{title}</title>", t, flags=re.S)
    t=re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{desc}"', t)
    t=re.sub(r'<link rel="canonical" href="[^"]*"', f'<link rel="canonical" href="{canonical}"', t)
    t=re.sub(r'property="og:url" content="[^"]*"', f'property="og:url" content="{canonical}"', t)
    t=re.sub(r'property="og:title" content="[^"]*"', f'property="og:title" content="{title}"', t)
    t=re.sub(r'property="og:description" content="[^"]*"', f'property="og:description" content="{desc}"', t)
    alts=f'<link rel="alternate" hreflang="en" href="{BASE}/">' + "".join(
        f'<link rel="alternate" hreflang="{l}" href="{BASE}/{l}/">' for l in LANGS)
    t=re.sub(r'(<link rel="canonical" href="[^"]*">)', r'\1'+alts, t, count=1)
    return t

def faq_ld(qa_list):
    items=[]
    for q,a in qa_list:
        items.append(json.dumps({"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}}, ensure_ascii=False))
    return '{"@context":"https://schema.org","@type":"FAQPage","mainEntity":['+",".join(items)+"]} "

def fix_website_ld(t, lang, tr):
    t=t.replace('"inLanguage":"en"', '"inLanguage":"%s"'%lang)
    t=re.sub(r'("name":"ThePixtool","url":")https://thepixtool\.pages\.dev/(")', lambda m: m.group(1)+BASE+"/"+lang+"/"+m.group(2), t)
    if "home_desc" in tr:
        def rep(m): return '"description": '+json.dumps(tr["home_desc"], ensure_ascii=False)
        t=re.sub(r'"description":\s*"(?:[^"\\]|\\.)*"', rep, t, count=1)
    return t

def replace_faq_ld(t, qa):
    m=re.search(r'<script type="application/ld\+json">\s*\{"@context":"https://schema\.org","@type":"FAQPage".*?</script>', t, re.S)
    if m:
        t=t[:m.start()]+'<script type="application/ld+json">'+faq_ld(qa)+'</script>'+t[m.end():]
    return t

def sd_desc(t, desc):
    # SoftwareApplication "description" inside JSON-LD
    def rep(m):
        return '"description": '+json.dumps(desc, ensure_ascii=False)
    return re.sub(r'"description":\s*"(?:[^"\\]|\\.)*"', rep, t, count=1)

def fix_common(t, tr, lang):
    # nav links with tool names -> localized name + localized href
    if "tool_names" in tr:
        for tool,name in tr["tool_names"].items():
            t=re.sub(r'(<a class="nav-link" href="/tools/%s/">)[^<]*(</a>)'%tool, lambda m, n=name: m.group(1)+n+m.group(2), t)
            t=re.sub(r'(href="/tools/%s/">)[^<]*(</a>)'%tool, lambda m, n=name: '/%s/tools/%s/">'+n+m.group(2) if False else m.group(1)+n+m.group(2), t)
    # rewrite remaining internal tool hrefs to localized versions
    for tool in TOOLS:
        t=t.replace('href="/tools/%s/"'%tool, 'href="/%s/tools/%s/"'%(lang,tool))
    t=re.sub(r'(<a class="nav-link" href="/">)[^<]*(</a>)', lambda m: m.group(1)+tr["nav_all_tools"]+m.group(2), t)
    t=t.replace('<a class="nav-link" href="/">', '<a class="nav-link" href="/%s/">'%lang)
    for href,key in [("/about/","nav_about"),("/privacy/","nav_privacy"),("/contact/","nav_contact"),("/terms/","nav_terms")]:
        t=re.sub(r'(<a class="nav-link" href="%s">)[^<]*(</a>)'%href, lambda m, k=key: m.group(1)+tr.get(k,"") +m.group(2), t)
        t=re.sub(r'(<a href="%s">)[^<]*(</a>)'%href, lambda m, k=key: m.group(1)+tr.get(k,"") +m.group(2), t)
    if "footer_line" in tr:
        t=re.sub(r'(<div>)&copy; 2026 ThePixtool\.[^<]*(</div>)', lambda m: m.group(1)+tr["footer_line"]+m.group(2), t)
    return t

def build_home(lang, tr):
    t=open("index.html",encoding="utf-8").read()
    t=head_fix(t, lang, f"{BASE}/{lang}/", tr["home_title"], tr["home_desc"])
    qa=[(tr["faq_is_free_q"],tr["faq_is_free_a"]),(tr["faq_upload_q"],tr["faq_upload_a"]),(tr["faq_account_q"],tr["faq_account_a"]),(tr["faq_size_q"],tr["faq_size_a"])]
    t=fix_website_ld(t, lang, tr)
    t=replace_faq_ld(t, qa)
    t=t.replace('<h1>Free online tools that never upload your files</h1>', f'<h1>{tr["hero_h1"]}</h1>')
    t=re.sub(r'<p class="sub">.*?</p>', f'<p class="sub">{tr["hero_sub"]}</p>', t, count=1, flags=re.S)
    badges=[tr["badge1"],tr["badge2"],tr["badge3"],tr["badge4"]]
    t=re.sub(r'<div class="trust-badge">(.*?)</div>', lambda m: '<div class="trust-badge">'+''.join(f'<span>{b}</span>' for b in badges)+'</div>', t, count=1, flags=re.S)
    # cards
    order=["jpg-to-pdf","compress-pdf","compress-image","merge-pdf","edit-pdf","passport-photo","convert-images","resume-builder","invoice-generator","pdf-to-jpg","qr-generator"]
    for tool in order:
        nm=tr["tool_names"][tool]; de=tr["card_desc"][tool]
        t=re.sub(r'(<a class="card" href="/tools/%s/">.*?<h3>).*?(</h3>\s*<p>).*?(</p>)'%tool, lambda m,a=nm,b=de: m.group(1)+a+m.group(2)+b+m.group(3), t, flags=re.S)
    t=t.replace('<span class="cta">Open tool &rarr;</span>', f'<span class="cta">{tr["cta_open"]} &rarr;</span>')
    t=t.replace('<h2>Why ThePixtool is different</h2>', f'<h2>{tr["why_h"]}</h2>')
    t=re.sub(r'<p class="lead">.*?</p>', f'<p class="lead">{tr["why_lead"]}</p>', t, count=1, flags=re.S)
    ws=''.join(f'<li>{s}</li>' for s in tr["why_steps"])
    t=re.sub(r'(<h2>[^<]*ThePixtool[^<]*</h2>\s*<p class="lead">.*?</p>\s*<ol class="steps">).*?(</ol>)', lambda m: m.group(1)+ws+m.group(2), t, count=1, flags=re.S)
    t=t.replace('<h2>Frequently asked questions</h2>', f'<h2>{tr.get("faq_h","FAQ")}</h2>')
    blocks=[f'<details open><summary>{q}</summary><p>{a}</p></details>' for q,a in qa[:1]]+[f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in qa[1:]]
    allb=''.join(blocks)
    m=re.search(r'(<section class="section wrap faq">\s*<h2>.*?</h2>\s*)(.*?)(</section>)', t, re.S)
    if m: t=t[:m.start(2)]+allb+t[m.start(2):][len(m.group(2)):]
    t=fix_common(t, tr, lang)
    return t


def apply_toolui(t, tr, lang):
    import html as H
    mp = tr.get("toolui") or {}
    if not mp:
        return t
    parts = re.split(r'(<script.*?</script>)', t, flags=re.S)
    out = []
    for i, seg in enumerate(parts):
        if i % 2 == 1:
            out.append(seg)
            continue
        def rep(m):
            raw = m.group(1)
            s = H.unescape(raw)
            s = re.sub(r'\s+', ' ', s).strip()
            v = mp.get(s)
            if v:
                esc = v.replace('&', '&amp;').replace('<', '&lt;')
                return esc
            return m.group(0)
        seg = re.sub(r'>([^<>]+)<', rep, seg)
        out.append(seg)
    return ''.join(out)

def build_tool(lang, tr, tool):
    t=open(f"tools/{tool}/index.html",encoding="utf-8").read()
    c=tr["tools"][tool]
    t=head_fix(t, lang, f"{BASE}/{lang}/tools/{tool}/", c["title"], c["desc"])
    t=fix_website_ld(t, lang, tr)
    t=sd_desc(t, c["desc"])
    qa=[(c["q1"],c["a1"]),(c["q2"],c["a2"]),(c["q3"],c["a3"]),(tr["faq_mobile_q"],tr["faq_mobile_a"])]
    t=replace_faq_ld(t, qa)
    t=t.replace(f'<h1>{re.findall(r"<h1>(.*?)</h1>", open(f"tools/{tool}/index.html",encoding="utf-8").read())[0]}</h1>', f'<h1>{c["h1"]}</h1>')
    t=re.sub(r'<p class="sub">.*?</p>', f'<p class="sub">{c["sub"]}</p>', t, count=1, flags=re.S)
    if "ui" in tr:
        t=re.sub(r'(<div id="dropzone"[^>]*>.*?)<h2[^>]*>[^<]*</h2>\s*<p[^>]*>[^<]*</p>', lambda m: m.group(1)+f'<h2>{tr["ui"]["drop_big"]}</h2><p>{tr["ui"]["drop_small"]}</p>', t, count=1, flags=re.S)
        t=re.sub(r'<legend>[^<]*</legend>', f'<legend>{tr["ui"]["legend"]}</legend>', t, count=1)
    t=re.sub(r'<h2>How to[^<]*</h2>', f'<h2>{tr["ui"]["howto"]}</h2>', t, count=1)
    steps=''.join(f'<li>{s}</li>' for s in c["steps"])
    m=re.search(r'(<h2>[^<]*</h2>\s*<ol class="steps">)(.*?)(</ol>)', t, re.S)
    if m: t=t[:m.start(2)]+steps+t[m.start(2):][len(m.group(2)):]
    t=re.sub(r'<h2>Questions people ask</h2>', f'<h2>{tr["ui"]["faq_h"]}</h2>', t)
    t=re.sub(r'<h2>Related free tools</h2>', f'<h2>{tr["ui"]["related"]}</h2>', t)
    blocks=[f'<details open><summary>{qa[0][0]}</summary><p>{qa[0][1]}</p></details>']+[f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in qa[1:]]
    m=re.search(r'(<h2>[^<]*</h2>\s*)(<details .*?</section>)', t, re.S)
    if m:
        # keep footer etc. safe: replace only details blocks region
        t=t[:m.start(2)]+''.join(blocks)+'\n    '+t[m.start(2):][len(m.group(2)):]
    t=apply_toolui(t, tr, lang)
    t=fix_common(t, tr, lang)
    return t

for lang in LANGS:
    os.makedirs(f"{lang}/tools", exist_ok=True)
    tr=load(lang)
    open(f"{lang}/index.html","w",encoding="utf-8").write(build_home(lang,tr))
    for tool in TOOLS:
        os.makedirs(f"{lang}/tools/{tool}", exist_ok=True)
        open(f"{lang}/tools/{tool}/index.html","w",encoding="utf-8").write(build_tool(lang,tr,tool))
    print(lang,"built")
print("ALL LANGS DONE")
