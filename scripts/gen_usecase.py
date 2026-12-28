# -*- coding: utf-8 -*-
"""Generate programmatic SEO use-case pages (sample batch, English only).
Each page is a standalone copy of its tool page with a unique title/H1/intro/FAQ,
a preset that pre-selects the right options, self-canonical (no hreflang),
BreadcrumbList + FAQPage + SoftwareApplication JSON-LD, and a sitemap entry.
Run from repo root: python3 scripts/gen_usecase.py
"""
import json, os, re, html

BASE = "https://zentrafile.pages.dev"

def faq_ld(qa):
    ents = ",".join(
        '{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}'
        % (json.dumps(q), json.dumps(a)) for q, a in qa)
    return ('{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[%s]}' % ents)

def crumb_ld(tool_name, tool_slug, h1, url):
    return json.dumps({
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ZentraFile", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": tool_name, "item": "%s/tools/%s/" % (BASE, tool_slug)},
            {"@type": "ListItem", "position": 3, "name": h1, "item": url},
        ]})

PAGES = [
 # --- compress-pdf ---
 dict(tool="compress-pdf", slug="compress-pdf-to-100kb", parent="PDF Compressor",
  preset='var r=document.querySelector(\'input[name="target"][value="100"]\');if(r)r.checked=true;',
  title="Compress PDF to 100KB - Free & Private | ZentraFile",
  h1="Compress PDF to 100KB",
  sub="Visa portals, job application forms and university upload boxes often cap PDFs at 100KB. The 100KB target is already selected below: add your file, press Compress, and the tool works down through quality levels until it fits. Everything runs in your browser, nothing is uploaded.",
  appd="Compress any PDF to under 100KB right in your browser. Free, no upload, no watermark, no sign-up.",
  faqs=[("How do I make a PDF under 100KB?",
         "Add your PDF to the compressor on this page. The 100KB target is already selected for you, so just press Compress. The tool steps down through quality levels until the file is under 100KB and saves the best-looking version that fits."),
        ("Will a 100KB PDF still be readable?",
         "Yes. To hit a tight target the pages are re-drawn as sharp images, so the text looks the same and prints fine, but it can no longer be selected or searched after compression."),
        ("Does it work on my phone?",
         "Yes. It runs in any mobile browser on Android and iPhone, and on Windows, Mac and Linux. There is nothing to install and your file never leaves your device.")]),
 dict(tool="compress-pdf", slug="compress-pdf-to-200kb", parent="PDF Compressor",
  preset='var r=document.querySelector(\'input[name="target"][value="200"]\');if(r)r.checked=true;',
  title="Compress PDF to 200KB - Free & Private | ZentraFile",
  h1="Compress PDF to 200KB",
  sub="200KB is the limit many online forms put on uploads. This page opens the compressor with 200KB already chosen: add your PDF, press Compress, and it finds the best-looking version that fits under the limit. Nothing is uploaded anywhere.",
  appd="Compress any PDF to under 200KB in your browser. Free, private, no upload and no sign-up.",
  faqs=[("Why compress to 200KB instead of smaller?",
         "200KB keeps noticeably better image quality than a 50KB or 100KB target while still fitting most upload boxes. If your form allows it, 200KB is usually the sweet spot between size and readability."),
        ("Is my file uploaded to a server?",
         "No. The compressor runs entirely inside your browser. Your PDF is read from your device, compressed on your device and saved straight back to it."),
        ("What if my PDF cannot reach 200KB?",
         "If the file is already small, you get it back as it is. If a huge photo-heavy PDF still will not fit, the tool tells you the smallest size it could reach instead of guessing.")]),
 dict(tool="compress-pdf", slug="compress-pdf-to-1mb", parent="PDF Compressor",
  preset='var r=document.querySelector(\'input[name="target"][value="1024"]\');if(r)r.checked=true;',
  title="Compress PDF to 1MB - Free & Private | ZentraFile",
  h1="Compress PDF to 1MB",
  sub="Email attachments and many application portals accept up to 1MB. This page opens the compressor with the 1MB target pre-selected: add your file, press Compress, and get the best quality that fits under 1MB. It all happens in your browser.",
  appd="Shrink any PDF to under 1MB in your browser. Free, private, no upload, no watermark.",
  faqs=[("How do I get a PDF under 1MB?",
         "Add the PDF here. The 1MB target is already selected, so press Compress and the tool works down through quality levels until the file is under 1MB, keeping the best quality it can."),
        ("Will the text still be sharp at 1MB?",
         "Usually yes, and often the text stays selectable too. Larger targets give the compressor room to keep pages as real text instead of re-drawing them as images, which only happens at tight targets like 50KB or 100KB."),
        ("Is there a file size limit?",
         "No hard limit. Because everything runs on your own device, the practical limit is your device's memory. Very large PDFs simply take a little longer.")]),

 # --- compress-image ---
 dict(tool="compress-image", slug="compress-jpg-to-20kb", parent="Image Compressor",
  preset='var r=document.querySelector(\'input[name="target"][value="custom"]\');if(r)r.checked=true;var k=document.getElementById("customKB");if(k)k.value="20";',
  title="Compress JPG to 20KB - Free & Private | ZentraFile",
  h1="Compress JPG to 20KB",
  sub="Government forms and exam portals often ask for a photo under 20KB. This page opens the image compressor with a 20KB target already set: add your JPG, press Compress, and download a photo that fits. The image never leaves your device.",
  appd="Compress any JPG to 20KB or smaller in your browser. Free, no upload, no watermark.",
  faqs=[("How do I shrink a photo to 20KB?",
         "Add your JPG on this page. The 20KB target is pre-set for you, so just press Compress. The tool tries quality levels until the file is 20KB or smaller and saves the sharpest one that fits."),
        ("Will my photo still look good at 20KB?",
         "For a face photo or a document scan, yes, the result stays clear enough for forms. Fine details soften a little because 20KB is a very small budget, but the picture remains sharp where it matters."),
        ("Can I compress other sizes too?",
         "Yes. The full compressor lets you pick 50KB, 100KB, 200KB, 500KB, 1MB, 2MB or any custom size. This page just starts you at 20KB because that is the size most often asked for.")]),
 dict(tool="compress-image", slug="compress-image-to-50kb", parent="Image Compressor",
  preset='var r=document.querySelector(\'input[name="target"][value="50"]\');if(r)r.checked=true;',
  title="Compress Image to 50KB - Free & Private | ZentraFile",
  h1="Compress Image to 50KB",
  sub="Signature files, profile photos and form uploads often must stay under 50KB. The 50KB target is already chosen here: drop in your image, press Compress, and download a file that fits. Nothing is uploaded to any server.",
  appd="Compress any image to under 50KB in your browser. Free, private, no sign-up.",
  faqs=[("Which formats can I compress to 50KB?",
         "JPG, PNG, WebP and the other common image formats all work. The output keeps your original format where possible, or the closest efficient one."),
        ("Does compression reduce the resolution?",
         "No. Your image keeps its original dimensions. The compressor only lowers the file size by adjusting quality, so the picture stays the same size on screen."),
        ("Is my photo uploaded anywhere?",
         "No. Compression happens entirely inside your browser, on your own device. The file is read locally and saved back locally.")]),
 dict(tool="compress-image", slug="compress-image-to-100kb", parent="Image Compressor",
  preset='var r=document.querySelector(\'input[name="target"][value="100"]\');if(r)r.checked=true;',
  title="Compress Image to 100KB - Free & Private | ZentraFile",
  h1="Compress Image to 100KB",
  sub="100KB is the most common upload cap on forms, portals and profile pages. This page opens the compressor with 100KB pre-selected: add your image, press Compress, and get the best-looking file that fits. Everything runs locally in your browser.",
  appd="Compress any image to under 100KB in your browser. Free, private, no upload.",
  faqs=[("How do I compress a photo to 100KB?",
         "Add the image on this page and press Compress. The 100KB target is already selected for you, so no settings to change. You get the sharpest version that fits under 100KB."),
        ("Will a 100KB image look blurry?",
         "No. 100KB leaves plenty of quality for photos and scans. Faces, text and edges stay clear; only very fine texture softens slightly."),
        ("Does it work for PNG files too?",
         "Yes. PNG, JPG and WebP images all compress. PNGs with flat colours often shrink dramatically; photos usually become JPG-quality files that stay sharp.")]),

 # --- passport-photo ---
 dict(tool="passport-photo", slug="us-passport-photo", parent="Passport Photo Maker",
  preset='var r=document.querySelector(\'input[name="psize"][value="us"]\');if(r)r.checked=true;',
  title="US Passport Photo 2x2 - Make It Free Online | ZentraFile",
  h1="US passport photo, 2 x 2 inch",
  sub="The US passport and visa photo standard is 2 x 2 inches (51 x 51 mm) on a plain white background. The size is pre-selected on this page: add your photo, position your face in the frame, and download a printable sheet. Nothing is uploaded.",
  appd="Make a 2x2 inch US passport or visa photo in your browser. Free, no upload, printable sheet.",
  faqs=[("What are the US passport photo rules?",
         "2 x 2 inches (51 x 51 mm), plain white or off-white background, head between 1 and 1 3/8 inches from chin to crown, no glasses glare, neutral expression, taken within the last 6 months."),
        ("Can I print it at a pharmacy or shop?",
         "Yes. The tool makes a standard 4x6 inch sheet with several copies, so any photo printer, pharmacy kiosk or home printer can print it at passport quality."),
        ("Is the photo really not uploaded?",
         "Correct. Your photo is processed entirely inside your browser. It is never sent to any server, which is also why the tool is completely free.")]),
 dict(tool="passport-photo", slug="india-passport-photo", parent="Passport Photo Maker",
  preset='var r=document.querySelector(\'input[name="psize"][value="in"]\');if(r)r.checked=true;',
  title="India Passport Photo 35x45mm - Free Online | ZentraFile",
  h1="India passport photo, 35 x 45 mm",
  sub="Indian passport, OCI and most visa applications need a 35 x 45 mm photo on a white background. That size is already selected below: add your picture, line up your face, and download a print-ready sheet. Everything runs on your own device.",
  appd="Create a 35x45mm India passport or OCI photo online, free, private, printable sheet.",
  faqs=[("What size is an Indian passport photo?",
         "35 x 45 mm (3.5 x 4.5 cm) with the face covering roughly 70-80% of the frame, on a plain white background with no shadows. The tool crops to exactly this ratio."),
        ("Can I use a phone selfie?",
         "Yes, if it is taken straight on in good light against a plain wall, with your whole head and shoulders visible. Avoid filters, hats and heavy shadows; the background is whitened for you."),
        ("How do I print the sheet?",
         "Download the 4x6 sheet, send it to any printer or photo shop, and cut out the copies. Standard photo paper at 300 DPI gives passport-quality results.")]),
 dict(tool="passport-photo", slug="eu-visa-photo", parent="Passport Photo Maker",
  preset='var r=document.querySelector(\'input[name="psize"][value="eu"]\');if(r)r.checked=true;',
  title="Schengen Visa Photo 35x45mm - Free Online | ZentraFile",
  h1="Schengen / EU visa photo, 35 x 45 mm",
  sub="Schengen and most European visas require a 35 x 45 mm photo with the head centred and a light background. The size is pre-selected on this page: add your photo, adjust the crop, and download a printable sheet. Nothing leaves your device.",
  appd="Make a 35x45mm Schengen or EU visa photo in your browser. Free, private, printable.",
  faqs=[("What are the Schengen visa photo rules?",
         "35 x 45 mm, taken within the last 6 months, plain light background, face centred and taking up about 70-80% of the photo, neutral expression, no head covering unless worn for religious reasons."),
        ("Is this the same photo as for an Indian passport?",
         "The size is the same (35 x 45 mm), so one picture can serve both. The background and framing rules are also the same, which makes this tool work for both applications."),
        ("Can I make several copies?",
         "Yes. The tool produces a standard 4x6 inch print sheet with multiple identical photos, so a single print covers your whole application.")]),

 # --- jpg-to-pdf ---
 dict(tool="jpg-to-pdf", slug="jpg-to-pdf-letter", parent="JPG to PDF",
  preset='var s=document.getElementById("pageSize");if(s)s.value="letter";',
  title="JPG to PDF in US Letter Size - Free & Private | ZentraFile",
  h1="JPG to PDF, US Letter size",
  sub="US offices, schools and agencies expect Letter (8.5 x 11 inch) pages. This page opens the converter with Letter already selected: add your JPGs in order, press Convert, and download one Letter-size PDF. Your images stay on your device.",
  appd="Convert JPG images into a US Letter-size PDF in your browser. Free, no upload.",
  faqs=[("Why choose Letter instead of A4?",
         "Letter is the standard paper size in the United States and Canada. If your document is going to a US school, employer or government office, Letter avoids awkward scaling when it is printed."),
        ("Can I mix portrait and landscape images?",
         "Yes. Keep the orientation on Auto and each image fills its page in the direction that suits it, all inside the same Letter-size PDF."),
        ("How many images can I add?",
         "There is no fixed limit. You can reorder the list before converting, and everything is processed locally, so the practical limit is your device's memory.")]),
 dict(tool="jpg-to-pdf", slug="jpg-to-pdf-without-margins", parent="JPG to PDF",
  preset='var s=document.getElementById("margin");if(s)s.value="none";',
  title="JPG to PDF Without Margins - Full-bleed Pages | ZentraFile",
  h1="JPG to PDF without margins",
  sub="Want your images to fill the whole page edge to edge? This page opens the converter with margins already set to None: add your JPGs, press Convert, and download a PDF where every image goes borderless. Nothing is uploaded anywhere.",
  appd="Convert JPGs to a borderless, full-bleed PDF in your browser. Free, private, no sign-up.",
  faqs=[("What does no margin do to the page?",
         "The image is placed to cover the entire page with no white border. If the image's shape differs from the page's, it is centred with the smallest possible border, or you can pick Fit to image so the page matches the picture exactly."),
        ("When is this useful?",
         "Photo albums, scanned art, comics and any document where a white frame would look wrong. It is also handy when the receiving side will print borderless."),
        ("Can I switch back to margins later?",
         "Yes. The margin option is right there in the tool; Small or Normal adds a clean white frame around each image instead.")]),

 # --- qr-generator ---
 dict(tool="qr-generator", slug="wifi-qr-code-generator", parent="QR Code Generator",
  preset='var b=document.getElementById("mWifi");if(b)b.click();',
  title="WiFi QR Code Generator - Free & Printable | ZentraFile",
  h1="Wi-Fi QR code generator",
  sub="Turn your network name and password into a QR code guests can scan to connect, no typing the password. The Wi-Fi mode is already open on this page: fill in your network name and password, generate, and download the code as PNG or SVG.",
  appd="Create a Wi-Fi QR code guests can scan to join your network. Free, no sign-up, PNG or SVG.",
  faqs=[("How does a Wi-Fi QR code work?",
         "It encodes your network name, password and security type in the standard format phones understand. When someone scans it with their camera, the phone offers to join that network with the password already filled in."),
        ("Is it safe to share my password this way?",
         "The password is inside the code, so anyone who scans it can join. That is exactly what you want for guests and cafe tables, but do not print it where strangers pass by your home network."),
        ("Can guests without the password type it instead?",
         "Of course. The QR code is a convenience, not a replacement: guests who prefer typing can still use the password normally.")]),
 dict(tool="qr-generator", slug="qr-code-for-website", parent="QR Code Generator",
  preset='/* website-link mode is the default */',
  title="QR Code for a Website Link - Free & No Sign-up | ZentraFile",
  h1="QR code for a website link",
  sub="Paste any web address and download a clean, high-resolution QR code that opens it when scanned. Great for menus, posters, business cards and product packaging. Generate and download right in your browser, nothing is uploaded.",
  appd="Turn any website URL into a high-resolution QR code. Free, no sign-up, PNG or SVG download.",
  faqs=[("Does the QR code expire?",
         "No. A plain link QR code never expires and never stops working, because the address is stored inside the code itself. There is no account and no redirect service in the middle."),
        ("What size should I print it?",
         "Rule of thumb: the code should be at least 1/10th of the scanning distance. On a business card 2 cm is plenty; on a poster, go bigger. Download the SVG for perfectly sharp printing at any size."),
        ("Can I change the colours?",
         "Yes. Pick a dark code colour and a light background, keep the contrast strong, and the code stays easy to scan.")]),

 # --- convert-images ---
 dict(tool="convert-images", slug="convert-jpg-to-png", parent="Image Converter",
  preset='var r=document.querySelector(\'input[name="fmt"][value="png"]\');if(r)r.checked=true;',
  title="Convert JPG to PNG - Free & Private | ZentraFile",
  h1="Convert JPG to PNG",
  sub="Need a PNG from your JPGs, for transparency support or a platform that asks for it? This page opens the converter with PNG already selected: drop in your JPGs, press Convert, and download them as PNGs. Files never leave your device.",
  appd="Convert JPG images to PNG format in your browser. Free, private, batch-friendly.",
  faqs=[("Why convert a JPG to PNG?",
         "PNG is lossless and supports transparency, and some tools, upload forms and design apps accept only PNG. Converting does not add lost detail back, but it stops any further quality loss from re-editing."),
        ("Will the file get bigger?",
         "Usually yes. PNG stores more information than JPG, so the same picture becomes a larger file. That is the trade-off for lossless quality."),
        ("Can I convert many JPGs at once?",
         "Yes. Add all of them, and they are converted in one pass and offered for download together. Everything happens locally in your browser.")]),
 dict(tool="convert-images", slug="convert-png-to-jpg", parent="Image Converter",
  preset='var r=document.querySelector(\'input[name="fmt"][value="jpeg"]\');if(r)r.checked=true;',
  title="Convert PNG to JPG - Free & Private | ZentraFile",
  h1="Convert PNG to JPG",
  sub="Forms and upload boxes that reject PNG or demand small files want JPG. This page opens the converter with JPG already selected: drop in your PNGs, press Convert, and download lightweight JPGs. Your images never leave your device.",
  appd="Convert PNG images to JPG in your browser. Free, private, smaller files instantly.",
  faqs=[("Why convert PNG to JPG?",
         "JPG files are much smaller, which matters when a form has a size limit or you are sending many pictures. JPG is also the format most photo printers and older systems expect."),
        ("What happens to transparency?",
         "JPG cannot store transparency, so transparent areas are filled with white (or the background you choose). If you need to keep transparency, keep the file as PNG."),
        ("Is quality lost?",
         "JPG is a compressed format, so at normal quality settings the difference is invisible in everyday use. The converter uses a high-quality setting to keep photos looking clean.")]),
]

def esc(s):
    return html.escape(s, quote=True)

def build_page(spec):
    tool, slug = spec["tool"], spec["slug"]
    src = open("tools/%s/index.html" % tool, encoding="utf-8").read()
    url = "%s/tools/%s/%s/" % (BASE, tool, slug)

    h = src
    # 1) title
    h = re.sub(r"<title>.*?</title>", "<title>%s</title>" % esc(spec["title"]), h, count=1, flags=re.S)
    # 2) meta description
    h = re.sub(r'<meta name="description" content="[^"]*">',
               '<meta name="description" content="%s">' % esc(spec["sub"][:155]), h, count=1)
    # 3) og tags
    h = re.sub(r'<meta property="og:title" content="[^"]*">',
               '<meta property="og:title" content="%s">' % esc(spec["title"].split(" | ")[0]), h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">',
               '<meta property="og:description" content="%s">' % esc(spec["sub"][:155]), h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">',
               '<meta property="og:url" content="%s">' % url, h, count=1)
    # 4) drop all hreflang links, rewrite canonical to self
    h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">',
               '<link rel="canonical" href="%s">' % url, h, count=1)
    # 5) SoftwareApplication description
    h = re.sub(r'("description":)"(?:[^"\\]|\\.)*("})',
               lambda m: m.group(1) + json.dumps(spec["appd"]) + m.group(2), h, count=1)
    # 6) H1 + sub
    h = re.sub(r"<h1>.*?</h1>", "<h1>%s</h1>" % esc(spec["h1"]), h, count=1, flags=re.S)
    h = re.sub(r'<p class="sub">.*?</p>',
               '<p class="sub">%s</p>' % esc(spec["sub"]), h, count=1, flags=re.S)
    # 7) breadcrumb link above H1
    crumb = ('<p class="crumbs" style="font-size:13px;margin:0 0 8px">'
             '<a href="/tools/%s/" style="color:#4f46e5;text-decoration:none">&#8592; Back to %s</a>'
             '</p>\n    ' % (tool, esc(spec["parent"])))
    h = h.replace("<h1>", crumb + "<h1>", 1)
    # 8) FAQ section: rebuild whole block
    faq_html = ['<section class="section faq">', '      <h2>Questions people ask</h2>']
    for i, (q, a) in enumerate(spec["faqs"]):
        faq_html.append('      <details%s><summary>%s</summary><p>%s</p></details>'
                        % (" open" if i == 0 else "", esc(q), esc(a)))
    faq_html.append("    </section>")
    h = re.sub(r'<section class="section faq">.*?</section>',
               "\n".join(faq_html), h, count=1, flags=re.S)
    # 9) FAQPage JSON-LD: replace existing FAQPage block
    new_faq = "<script type=\"application/ld+json\">\n%s\n</script>" % faq_ld(spec["faqs"])
    h = re.sub(r'<script type="application/ld\+json">\s*\{"@context":"https://schema\.org","@type":"FAQPage".*?</script>',
               new_faq, h, count=1, flags=re.S)
    # 10) BreadcrumbList JSON-LD after the FAQ LD
    bld = "<script type=\"application/ld+json\">\n%s\n</script>" % crumb_ld(spec["parent"], tool, spec["h1"], url)
    h = h.replace(new_faq, new_faq + "\n" + bld, 1)
    # 11) preset script before </body>
    preset = ("<script>\n(function(){'use strict';\nfunction go(){try{\n%s\n}catch(e){}}\n"
              "if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',"
              "function(){setTimeout(go,60);});}else{setTimeout(go,60);}\n})();\n</script>\n"
              % spec["preset"])
    h = h.replace("</body>", preset + "</body>", 1)
    return h

def update_sitemap(urls):
    s = open("sitemap.xml", encoding="utf-8").read()
    add = []
    for u in urls:
        add.append("  <url>\n    <loc>%s</loc>\n    <changefreq>weekly</changefreq>\n"
                   "    <priority>0.8</priority>\n"
                   "    <xhtml:link rel=\"alternate\" hreflang=\"x-default\" href=\"%s\"/>\n"
                   "    <xhtml:link rel=\"alternate\" hreflang=\"en\" href=\"%s\"/>\n  </url>"
                   % (u, u, u))
    block = "\n".join(add) + "\n"
    if "<loc>%s</loc>" % PAGES[0] and any(("tools/%s/%s/" % (p["tool"], p["slug"])) in s for p in PAGES):
        print("sitemap: use-case URLs already present, skipping")
        return 0
    s = s.replace("</urlset>", block + "</urlset>")
    open("sitemap.xml", "w", encoding="utf-8").write(s)
    return len(urls)

if __name__ == "__main__":
    urls = []
    for spec in PAGES:
        d = "tools/%s/%s" % (spec["tool"], spec["slug"])
        os.makedirs(d, exist_ok=True)
        out = build_page(spec)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(out)
        urls.append("%s/tools/%s/%s/" % (BASE, spec["tool"], spec["slug"]))
        print("built", d)
    n = update_sitemap(urls)
    print("sitemap entries added:", n)
