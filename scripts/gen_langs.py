import json, re, os

BASE="https://qyzera.pages.dev"
TOOLS=["jpg-to-pdf","pdf-to-jpg","compress-pdf","compress-image","merge-pdf","edit-pdf","passport-photo","convert-images","resume-builder","qr-generator","invoice-generator"]
LANGS=["ar","bn","de","es","fr","gu","hi","id","it","ja","ko","nl","pl","pt","ru","th","tr","vi","zh"]

def load(lang):
    return json.load(open(f"scripts/tr_{lang}.json"))

def head_fix(t, lang, canonical, title, desc, path=""):
    dirattr=' dir="rtl"' if lang=='ar' else ''
    t=t.replace('<html lang="en">', f'<html lang="{lang}"{dirattr}>')
    t=re.sub(r"<title>.*?</title>", f"<title>{title}</title>", t, flags=re.S)
    t=re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{desc}"', t)
    t=re.sub(r'<link rel="canonical" href="[^"]*"', f'<link rel="canonical" href="{canonical}"', t)
    t=re.sub(r'property="og:url" content="[^"]*"', f'property="og:url" content="{canonical}"', t)
    t=re.sub(r'property="og:title" content="[^"]*"', f'property="og:title" content="{title}"', t)
    t=re.sub(r'property="og:description" content="[^"]*"', f'property="og:description" content="{desc}"', t)
    t=re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\s*', '', t)
    alts=f'<link rel="alternate" hreflang="x-default" href="{BASE}{path}"><link rel="alternate" hreflang="en" href="{BASE}{path}">' + "".join(
        f'<link rel="alternate" hreflang="{l}" href="{BASE}/{l}{path}">' for l in LANGS)
    t=re.sub(r'(<link rel="canonical" href="[^"]*">)', r'\1'+alts, t, count=1)
    return t

def faq_ld(qa_list):
    items=[]
    for q,a in qa_list:
        items.append(json.dumps({"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}}, ensure_ascii=False))
    return '{"@context":"https://schema.org","@type":"FAQPage","mainEntity":['+",".join(items)+"]} "

def fix_website_ld(t, lang, tr):
    t=t.replace('"inLanguage":"en"', '"inLanguage":"%s"'%lang)
    t=re.sub(r'("name":"QYZERA","url":")https://qyzera\.pages\.dev/(")', lambda m: m.group(1)+BASE+"/"+lang+"/"+m.group(2), t)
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
        t=re.sub(r'(<div>)&copy; 2026 QYZERA\.[^<]*(</div>)', lambda m: m.group(1)+tr["footer_line"]+m.group(2), t)
    return t


NATIVENAME={"en":"English","hi":"हिन्दी","gu":"ગુજરાતી","bn":"বাংলা","es":"Español","fr":"Français","de":"Deutsch","pt":"Português","it":"Italiano","nl":"Nederlands","pl":"Polski","ru":"Русский","ar":"العربية","tr":"Türkçe","vi":"Tiếng Việt","id":"Bahasa Indonesia","zh":"中文","ja":"日本語","ko":"한국어","th":"ไทย"}
LANGWORD={"en":"Language","hi":"भाषा","gu":"ભાષા","bn":"ভাষা","es":"Idioma","fr":"Langue","de":"Sprache","pt":"Idioma","it":"Lingua","nl":"Taal","pl":"Język","ru":"Язык","ar":"اللغة","tr":"Dil","vi":"Ngôn ngữ","id":"Bahasa","zh":"语言","ja":"言語","ko":"언어","th":"ภาษา"}
ALL_LANGS=["en"]+LANGS

def lang_switch(t, lang, path):
    t=re.sub(r'<div class="lang-bar">.*?</select></div></div>\s*', '', t, flags=re.S)
    opts=[]
    for l in ALL_LANGS:
        url = path if l=="en" else "/%s%s"%(l,path)
        sel = ' selected' if l==lang else ''
        opts.append(f'<option value="{url}"{sel}>{NATIVENAME[l]}</option>')
    block=('<div class="lang-bar"><div class="wrap langbar-in">'
           f'<label for="langsel">🌐 {LANGWORD[lang]}</label>'
           '<select id="langsel" onchange="if(this.value)location.href=this.value" aria-label="%s">'
           '%s</select></div></div>' % (LANGWORD[lang], "".join(opts)))
    t=t.replace('</header>', '</header>\n'+block, 1)
    return t

def build_home(lang, tr):
    t=open("index.html",encoding="utf-8").read()
    t=head_fix(t, lang, f"{BASE}/{lang}/", tr["home_title"], tr["home_desc"], path="/")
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
    arr='&larr;' if lang in ('ar','he','fa','ur') else '&rarr;'
    t=t.replace('<span class="cta">Open tool &rarr;</span>', f'<span class="cta">{tr["cta_open"]} {arr}</span>')
    t=t.replace('<h2>Why QYZERA is different</h2>', f'<h2>{tr["why_h"]}</h2>')
    t=re.sub(r'<p class="lead">.*?</p>', f'<p class="lead">{tr["why_lead"]}</p>', t, count=1, flags=re.S)
    ws=''.join(f'<li>{s}</li>' for s in tr["why_steps"])
    t=re.sub(r'(<h2>[^<]*QYZERA[^<]*</h2>\s*<p class="lead">.*?</p>\s*<ol class="steps">).*?(</ol>)', lambda m: m.group(1)+ws+m.group(2), t, count=1, flags=re.S)
    t=t.replace('<h2>Frequently asked questions</h2>', f'<h2>{tr["ui"]["faq_h"]}</h2>')
    blocks=[f'<details open><summary>{q}</summary><p>{a}</p></details>' for q,a in qa[:1]]+[f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in qa[1:]]
    allb=''.join(blocks)
    m=re.search(r'(<section class="section wrap faq">\s*<h2>.*?</h2>\s*)(.*?)(</section>)', t, re.S)
    if m: t=t[:m.start(2)]+allb+t[m.start(2):][len(m.group(2)):]
    t=fix_common(t, tr, lang)
    t=lang_switch(t, lang, "/")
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
                return '>' + esc + '<'
            return m.group(0)
        seg = re.sub(r'>([^<>]+)<', rep, seg)
        out.append(seg)
    return ''.join(out)


JS = json.load(open("scripts/js_trans.json", encoding="utf-8"))

def _unescape_js(s):
    def sub(m):
        try:
            return chr(int(m.group(1), 16))
        except Exception:
            return m.group(0)
    return re.sub(r"\\u([0-9a-fA-F]{4})", sub, s)

# convert-images "Done! N photo(s) converted to EXT." per-language corrected lines
CONVERTED_LINE = {
 'bn': "resultLine.textContent = 'হয়ে গেছে! ' + '{n}টি ছবি '.replace('{n}', String(ok)) + ext.toUpperCase() + ' তে রূপান্তরিত হয়েছে.';",
 'de': "resultLine.textContent = 'Fertig! ' + ((ok > 1) ? '{n} Fotos ' : '{n} Foto ').replace('{n}', String(ok)) + 'in ' + ext.toUpperCase() + ' konvertiert.';",
 'es': "resultLine.textContent = '¡Listo! ' + ((ok > 1) ? '{n} fotos convertidas a ' : '{n} foto convertida a ').replace('{n}', String(ok)) + ext.toUpperCase() + '.';",
 'fr': "resultLine.textContent = 'C\\'est fait ! ' + ((ok > 1) ? '{n} photos converties en ' : '{n} photo convertie en ').replace('{n}', String(ok)) + ext.toUpperCase() + '.';",
 'gu': "resultLine.textContent = 'થઈ ગયું! ' + ((ok > 1) ? '{n} ફોટા ' : '{n} ફોટો ').replace('{n}', String(ok)) + ext.toUpperCase() + ((ok > 1) ? ' માં બદલાયા.' : ' માં બદલાયો.');",
 'hi': "resultLine.textContent = 'हो गया! ' + '{n} फ़ोटो '.replace('{n}', String(ok)) + ext.toUpperCase() + ((ok > 1) ? ' में बदली गईं.' : ' में बदली गई.');",
 'it': "resultLine.textContent = 'Fatto! ' + ((ok > 1) ? '{n} foto convertite in ' : '{n} foto convertita in ').replace('{n}', String(ok)) + ext.toUpperCase() + '.';",
 'ja': "resultLine.textContent = '完了！ ' + '写真 {n} 枚を '.replace('{n}', String(ok)) + ext.toUpperCase() + ' に変換しました。';",
 'ko': "resultLine.textContent = '완료! ' + '사진 {n}장 '.replace('{n}', String(ok)) + ext.toUpperCase() + '(으)로 변환했습니다.';",
 'pt': "resultLine.textContent = 'Pronto! ' + ((ok > 1) ? '{n} fotos convertidas para ' : '{n} foto convertida para ').replace('{n}', String(ok)) + ext.toUpperCase() + '.';",
 'tr': "resultLine.textContent = 'Hepsi bu! ' + '{n} fotoğraf '.replace('{n}', String(ok)) + ext.toUpperCase() + ' formatına dönüştürüldü.';",
}

def _jsesc(s, q):
    s = s.replace("\\", "\\\\")
    if q == "'":
        s = s.replace("'", "\\'")
    else:
        s = s.replace('"', '\\"')
    return s

def _pair(lang, k1, k2, var):
    m = JS[lang]
    P = m[k2].replace("2", "{n}", 1)
    S = m[k1].replace("1", "{n}", 1)
    return "((%s > 1) ? '%s' : '%s').replace('{n}', String(%s))" % (var, _jsesc(P, "'"), _jsesc(S, "'"), var)

def _compose(lang, numkey, tail, var):
    m = JS[lang]
    P = m[numkey].replace("2", "{n}", 1)
    P = P + tail
    return "((%s > 1) ? '%s' : '%s').replace('{n}', String(%s))" % (var, _jsesc(P, "'"), _jsesc(P, "'"), var)


AUXNAME={"hi":"आपका नाम","gu":"તમારું નામ","bn":"আপনার নাম","es":"Su nombre","fr":"Votre nom","de":"Ihr Name","pt":"Seu nome","it":"Il tuo nome","nl":"Uw naam","pl":"Twoje imię","ru":"Ваше имя","ar":"اسمك","tr":"Adınız","vi":"Tên của bạn","id":"Nama Anda","zh":"你的名字","ja":"お名前","ko":"이름","th":"ชื่อของคุณ"}
AUXHAS={"hi":"इस PDF में ","gu":"આ PDF માં ","bn":"এই PDF-এ ","es":"Este PDF tiene ","fr":"Ce PDF compte ","de":"Dieses PDF hat ","pt":"Este PDF tem ","it":"Questo PDF ha ","nl":"Dit PDF heeft ","pl":"Ten PDF ma ","ru":"В этом PDF ","ar":"هذا الملف به ","tr":"Bu PDF'te ","vi":"PDF này có ","id":"PDF ini memiliki ","zh":"这个 PDF 有 ","ja":"この PDF は ","ko":"이 PDF에는 ","th":"PDF นี้มี "}
AUXPAGES={"hi":" पेज. पेज चुनें, 1 से","gu":" પેજ. પેજ પસંદ કરો, 1 થી","bn":" পৃষ্ঠা. পৃষ্ঠা বাছুন, 1 থেকে","es":" páginas. Elige páginas del 1 al","fr":" pages. Choisissez les pages de 1 à","de":" Seiten. Seiten wählen von 1 bis","pt":" páginas. Escolha páginas de 1 a","it":" pagine. Scegli pagine da 1 a","nl":" pagina's. Kies pagina's van 1 tot","pl":" stron. Wybierz strony od 1 do","ru":" страниц. Выберите страницы с 1 по","ar":" صفحة. اختر الصفحات من 1 إلى","tr":" sayfa. 1 ile","vi":" trang. Chọn trang từ 1 đến","id":" halaman. Pilih halaman dari 1 sampai","zh":" 页。请选择页面，从 1 到","ja":" ページ。ページを選択：1 から","ko":" 페이지. 1부터","th":" หน้า เลือกหน้าจาก 1 ถึง"}

def _auxmap(lang, m):
    aux = {}
    def stripnum(k):
        v = m[k]
        for p in ("1 ", "2 "):
            if v.startswith(p):
                return v[len(p):]
        return v
    for base in ("photo", "image"):
        aux[base + " added."] = stripnum("1 %s added." % base)
        aux[base + "s added."] = stripnum("2 %ss added." % base)
    aux["Your Name"] = AUXNAME[lang]
    aux["pages. Choose pages from 1 to"] = AUXPAGES[lang]
    aux["This PDF has "] = AUXHAS[lang]
    return aux


# --- grammar pass: singular/plural agreement fixes (applied to every generated script) ---
GRAMMAR_FIXES = [
    ("((okCount > 1) ? '{n} फ़ोटो कंप्रेस की गई · ' : '{n} फ़ोटो कंप्रेस की गईं · ')",
     "((okCount > 1) ? '{n} फ़ोटो कंप्रेस की गईं · ' : '{n} फ़ोटो कंप्रेस की गई · ')"),
    ("'{n} foto comprimidas · '", "'{n} foto comprimida · '"),
    ("'{n} photo compressées · '", "'{n} photo compressée · '"),
    ("'{n} foto compresse · ' : '{n} foto compresse · '", "'{n} foto compresse · ' : '{n} foto compressa · '"),
    ("'{n} фото сжато · ' : '{n} фото сжато · '", "'{n} фото сжаты · ' : '{n} фото сжато · '"),
    ("'{n} ફોટો કોમ્પ્રેસ કરેલા · '", "'{n} ફોટો કોમ્પ્રેસ કરેલો · '"),
    ("((okCount > 1) ? '{n} zdjęcia skompresowano · ' : '{n} zdjęcie skompresowano · ')",
     "((okCount > 1) ? ((okCount % 10 >= 2 && okCount % 10 <= 4 && (okCount % 100 < 12 || okCount % 100 > 14)) ? '{n} zdjęcia skompresowano · ' : '{n} zdjęć skompresowano · ') : '{n} zdjęcie skompresowano · ')"),
    ("((okCount > 1) ? 'صورتان مضغوطة · ' : 'صورة واحدة مضغوطة · ')",
     "((okCount === 2) ? 'صورتان مضغوطة · ' : ((okCount >= 3 && okCount <= 10) ? '{n} صور مضغوطة · ' : ((okCount > 10) ? '{n} صورة مضغوطة · ' : 'صورة واحدة مضغوطة · ')))"),
    ("+ ' конвертировано в '", "+ ((ok > 1) ? ' конвертированы в ' : ' конвертировано в ')"),
    ("((ok > 1) ? '{n} zdjęcia' : '{n} zdjęcie')",
     "((ok > 1) ? ((ok % 10 >= 2 && ok % 10 <= 4 && (ok % 100 < 12 || ok % 100 > 14)) ? '{n} zdjęcia' : '{n} zdjęć') : '{n} zdjęcie')"),
    ("((ok > 1) ? 'صورتان' : 'صورة واحدة')",
     "((ok === 2) ? 'صورتان' : ((ok >= 3 && ok <= 10) ? '{n} صور' : ((ok > 10) ? '{n} صورة' : 'صورة واحدة')))"),
    ("((items.length > 1) ? '{n} страницы' : '{n} страница')",
     "((items.length > 1) ? ((items.length % 10 >= 2 && items.length % 10 <= 4 && (items.length % 100 < 12 || items.length % 100 > 14)) ? '{n} страницы' : '{n} страниц') : '{n} страница')"),
    ("((items.length > 1) ? '{n} strony' : '{n} strona')",
     "((items.length > 1) ? ((items.length % 10 >= 2 && items.length % 10 <= 4 && (items.length % 100 < 12 || items.length % 100 > 14)) ? '{n} strony' : '{n} stron') : '{n} strona')"),
    ("((items.length > 1) ? 'صفحتان' : 'صفحة واحدة')",
     "((items.length === 2) ? 'صفحتان' : ((items.length >= 3 && items.length <= 10) ? '{n} صفحات' : ((items.length > 10) ? '{n} صفحة' : 'صفحة واحدة')))"),
    ("((ranges.length > 1) ? '{n} страницы' : '{n} страница')",
     "((ranges.length > 1) ? ((ranges.length % 10 >= 2 && ranges.length % 10 <= 4 && (ranges.length % 100 < 12 || ranges.length % 100 > 14)) ? '{n} страницы' : '{n} страниц') : '{n} страница')"),
    ("((ranges.length > 1) ? '{n} strony' : '{n} strona')",
     "((ranges.length > 1) ? ((ranges.length % 10 >= 2 && ranges.length % 10 <= 4 && (ranges.length % 100 < 12 || ranges.length % 100 > 14)) ? '{n} strony' : '{n} stron') : '{n} strona')"),
    ("((ranges.length > 1) ? 'صفحتان' : 'صفحة واحدة')",
     "((ranges.length === 2) ? 'صفحتان' : ((ranges.length >= 3 && ranges.length <= 10) ? '{n} صفحات' : ((ranges.length > 10) ? '{n} صفحة' : 'صفحة واحدة')))"),
    ("((out.length > 1) ? '{n} изображения созданы.' : '{n} изображение создано.')",
     "((out.length > 1) ? ((out.length % 10 >= 2 && out.length % 10 <= 4 && (out.length % 100 < 12 || out.length % 100 > 14)) ? '{n} изображения созданы.' : '{n} изображений создано.') : '{n} изображение создано.')"),
    ("((out.length > 1) ? '{n} obrazy utworzone.' : '{n} obraz utworzony.')",
     "((out.length > 1) ? ((out.length % 10 >= 2 && out.length % 10 <= 4 && (out.length % 100 < 12 || out.length % 100 > 14)) ? '{n} obrazy utworzone.' : '{n} obrazów utworzonych.') : '{n} obraz utworzony.')"),
    ("((out.length > 1) ? 'أُنشئت صورتان.' : 'أُنشئت صورة واحدة.')",
     "((out.length === 2) ? 'أُنشئت صورتان.' : ((out.length >= 3 && out.length <= 10) ? 'أُنشئت ' + String(out.length) + ' صور.' : ((out.length > 10) ? 'أُنشئت ' + String(out.length) + ' صورة.' : 'أُنشئت صورة واحدة.')))"),
]

def apply_grammar_fixes(seg):
    for old, new in GRAMMAR_FIXES:
        seg = seg.replace(old, new)
    return seg



JSWORDS = {
  'hi': {'<span>Subtotal</span>': '<span>उप-योग</span>', '<span>Total</span>': '<span>कुल</span>', '<span>Tax (': '<span>कर ('},
  'bn': {'<span>Subtotal</span>': '<span>উপমোট</span>', '<span>Total</span>': '<span>মোট</span>', '<span>Tax (': '<span>কর ('},
  'gu': {'<span>Subtotal</span>': '<span>ઉપકુલ</span>', '<span>Total</span>': '<span>કુલ</span>', '<span>Tax (': '<span>કર ('},
  'de': {'<span>Subtotal</span>': '<span>Zwischensumme</span>', '<span>Total</span>': '<span>Gesamt</span>', '<span>Tax (': '<span>Steuer ('},
  'es': {'<span>Subtotal</span>': '<span>Subtotal</span>', '<span>Total</span>': '<span>Total</span>', '<span>Tax (': '<span>Impuesto ('},
  'fr': {'<span>Subtotal</span>': '<span>Sous-total</span>', '<span>Total</span>': '<span>Total</span>', '<span>Tax (': '<span>Taxe ('},
  'id': {'<span>Subtotal</span>': '<span>Subtotal</span>', '<span>Total</span>': '<span>Total</span>', '<span>Tax (': '<span>Pajak ('},
  'it': {'<span>Subtotal</span>': '<span>Subtotale</span>', '<span>Total</span>': '<span>Totale</span>', '<span>Tax (': '<span>Imposta ('},
  'ja': {'<span>Subtotal</span>': '<span>小計</span>', '<span>Total</span>': '<span>合計</span>', '<span>Tax (': '<span>税 ('},
  'ko': {'<span>Subtotal</span>': '<span>소계</span>', '<span>Total</span>': '<span>합계</span>', '<span>Tax (': '<span>세금 ('},
  'nl': {'<span>Subtotal</span>': '<span>Subtotaal</span>', '<span>Total</span>': '<span>Totaal</span>', '<span>Tax (': '<span>Belasting ('},
  'pl': {'<span>Subtotal</span>': '<span>Suma częściowa</span>', '<span>Total</span>': '<span>Razem</span>', '<span>Tax (': '<span>Podatek ('},
  'pt': {'<span>Subtotal</span>': '<span>Subtotal</span>', '<span>Total</span>': '<span>Total</span>', '<span>Tax (': '<span>Imposto ('},
  'ru': {'<span>Subtotal</span>': '<span>Подытог</span>', '<span>Total</span>': '<span>Итого</span>', '<span>Tax (': '<span>Налог ('},
  'th': {'<span>Subtotal</span>': '<span>ยอดรวมย่อย</span>', '<span>Total</span>': '<span>รวมทั้งหมด</span>', '<span>Tax (': '<span>ภาษี ('},
  'tr': {'<span>Subtotal</span>': '<span>Ara toplam</span>', '<span>Total</span>': '<span>Toplam</span>', '<span>Tax (': '<span>Vergi ('},
  'vi': {'<span>Subtotal</span>': '<span>Tạm tính</span>', '<span>Total</span>': '<span>Tổng cộng</span>', '<span>Tax (': '<span>Thuế ('},
  'zh': {'<span>Subtotal</span>': '<span>小计</span>', '<span>Total</span>': '<span>总计</span>', '<span>Tax (': '<span>税 ('},
  'ar': {'<span>Subtotal</span>': '<span>المجموع الفرعي</span>', '<span>Total</span>': '<span>الإجمالي</span>', '<span>Tax (': '<span>الضريبة ('},
}

try:
    import json as _fjson
    _fbw = _fjson.load(open("scripts/fb_jswords.json", encoding="utf-8"))
    for _fl, _fw in _fbw.items():
        JSWORDS.setdefault(_fl, {}).update(_fw)
except Exception:
    pass


def apply_js(t, lang):
    m = JS.get(lang)
    if not m:
        return t
    aux = _auxmap(lang, m)
    parts = re.split(r'(<script.*?</script>)', t, flags=re.S)
    out = []
    for i, seg in enumerate(parts):
        if i % 2 == 0:
            out.append(seg); continue
        # dynamic plural expressions first (exact source patterns)
        seg = seg.replace("accepted.length + ' image' + (accepted.length > 1 ? 's' : '') + ' added.'",
                          _pair(lang, "1 image added.", "2 images added.", "accepted.length"))
        seg = seg.replace("mergeFiles.length + ' PDF' + (mergeFiles.length === 1 ? '' : 's') + ' added.'",
                          _pair(lang, "1 PDF added.", "2 PDFs added.", "mergeFiles.length"))
        seg = seg.replace("out.length + ' image' + (out.length > 1 ? 's' : '') + ' created.'",
                          _pair(lang, "1 image created.", "2 images created.", "out.length"))
        comp = m["compressed"]
        seg = seg.replace("okCount + ' photo' + (okCount > 1 ? 's' : '') + ' compressed \\u00b7 '",
                          "((okCount > 1) ? '%s' : '%s').replace('{n}', String(okCount))" % (
                              _jsesc(m["2 photos"].replace("2", "{n}", 1) + " " + comp + " · ", "'"),
                              _jsesc(m["1 photo"].replace("1", "{n}", 1) + " " + comp + " · ", "'")))
        if lang == 'hi':
            seg = seg.replace("'{n} फ़ोटो कंप्रेस की गईं · ' : '{n} फ़ोटो कंप्रेस की गईं · '", "'{n} फ़ोटो कंप्रेस की गईं · ' : '{n} फ़ोटो कंप्रेस की गई · '")
        seg = re.sub(re.escape("okCount + ' photo' + (okCount > 1 ? 's' : '') + ' compressed \\u00b7 '"),
                     "MARKER1", seg)
        seg = seg.replace("MARKER1", _pair(lang, "1 photo", "2 photos", "okCount") + " + ' " + _jsesc(comp, "'") + " \\u00b7 '")
        # convert-images result line: per-language corrected wording (word order / agreement)
        _conv = CONVERTED_LINE.get(lang)
        if _conv:
            seg = seg.replace("resultLine.textContent = 'Done! ' + ok + ' photo' + (ok > 1 ? 's' : '') + ' converted to ' + ext.toUpperCase() + '.';", _conv)
        seg = seg.replace("ok + ' photo' + (ok > 1 ? 's' : '') + ' converted to '",
                          _pair(lang, "1 photo", "2 photos", "ok") + " + ' " + _jsesc(m["converted to"], "'") + " '")
        seg = seg.replace("fails + ' photo' + (fails > 1 ? 's' : '') + ' could not be compressed. Try a higher target for them.'",
                          _pair(lang, "1 photo", "2 photos", "fails") + " + '" + _jsesc(m[" could not be compressed. Try a higher target for them."], "'") + "'")
        seg = seg.replace("fails + ' file' + (fails > 1 ? 's' : '') + ' could not be converted. They may be corrupted.'",
                          "((fails > 1) ? '{n} ' : '{n} ').replace('{n}', String(fails))".replace("{n} ", "'+fails+' ") if False else
                          "fails + ' ' + '" + _jsesc(m["file"], "'") + "' + '" + _jsesc(m[" could not be converted. They may be corrupted."], "'") + "'")
        seg = seg.replace("items.length + ' page' + (items.length > 1 ? 's' : '') + ' \\u00b7 '",
                          _pair(lang, "1 page", "2 pages", "items.length") + " + ' \\u00b7 '")
        seg = seg.replace("ranges.length + ' page' + (ranges.length > 1 ? 's' : '') + ' \\u00b7 '",
                          _pair(lang, "1 page", "2 pages", "ranges.length") + " + ' \\u00b7 '")
        for _s2, _d2 in JSWORDS.get(lang, {}).items():
            seg = seg.replace(_s2, _d2)
        seg = apply_grammar_fixes(seg)
        # literal replacement
        def lit(mm):
            q, content = mm.group(1), mm.group(2)
            if not content or len(content) > 140:
                return mm.group(0)
            content2 = _unescape_js(content)
            cands = [content2]
            if content.endswith(" "):
                cands.append(content[:-1])
            if content.startswith(" "):
                cands.append(content[1:])
            cands.append(content2.rstrip() + " ")
            tr = None
            for c in cands + [content2.strip()]:
                if tr is None and c in m:
                    tr = m[c]
                if tr is None and c in aux:
                    tr = aux[c]
                if tr is not None:
                    if c != content2:
                        if content2.endswith(" ") and not tr.endswith(" "):
                            tr = tr + " "
                        if content2.startswith(" ") and not tr.startswith(" "):
                            tr = " " + tr
                    break
            if not tr:
                return mm.group(0)
            return q + _jsesc(tr, q) + q
        seg = re.sub(r"(['\"])((?:\\.|(?!(?<!\\)\1)[^\n]){1,140}?)\1", lit, seg)
        out.append(seg)
    return "".join(out)

def build_tool(lang, tr, tool):
    t=open(f"tools/{tool}/index.html",encoding="utf-8").read()
    c=tr["tools"][tool]
    t=head_fix(t, lang, f"{BASE}/{lang}/tools/{tool}/", c["title"], c["desc"], path=f"/tools/{tool}/")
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
    t=apply_js(t, lang)
    t=fix_common(t, tr, lang)
    t=lang_switch(t, lang, f"/tools/{tool}/")
    t=re.sub(r'<script type="application/ld\+json">\s*\{"@context":\s*"https://schema\.org",\s*"@type":\s*"HowTo".*?</script>\s*', '', t, flags=re.S)
    if not re.search(r'"@type":\s*"HowTo"', t):
        steps_txt=[re.sub(r'<[^>]+>','',x).strip() for x in c["steps"]]
        howto={"@context":"https://schema.org","@type":"HowTo","name":re.sub(r'<[^>]+>','',c["h1"]).strip(),
               "step":[{"@type":"HowToStep","text":x} for x in steps_txt if x]}
        t=t.replace('</body>', '<script type="application/ld+json">'+json.dumps(howto, ensure_ascii=False)+'</script>\n</body>')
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
