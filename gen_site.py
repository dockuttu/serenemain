#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_site.py — build the new serenemedspas.com from the WordPress snapshot (mirror/) + hand-authored pages.
Usage: python3 gen_site.py mirror bundle/site
"""
import os, re, sys, shutil, json, html, datetime, hashlib
import extract as X
from site_lib import *
import pages_custom as P
from post_overrides import POST_OVERRIDES, AUTHORS, REVIEWER

HERE = os.path.dirname(os.path.abspath(__file__))
MIRROR = sys.argv[1] if len(sys.argv) > 1 else "mirror"
SITE = sys.argv[2] if len(sys.argv) > 2 else "bundle/site"

# ---------------------------------------------------------------- categories
CATS = [
    ("about", "About Serene", r"dr-robin|dr-shweta|founder|serene-med-spa-dr|our-team|welcome|grand-opening|meet-"),
    ("intimate", "Intimate Wellness", r"p-shot|o-shot|prp-(?:womens|mens|intimate)-wellness|vaginal|labial|sexual|alma-duo|empowerrf|erectile|intimate"),
    ("hair", "Hair Restoration", r"hair-restoration|alma-ted|prp-hair|hair-loss|hair-growth"),
    ("wellness", "Wellness & Weight", r"\biv\b|iv-|vitamin|hormone|biote|weight|glp|semaglutide|tirzepatide|peptide|nad|longevity|testosterone|hydration|pro-nox|nitrous|telehealth"),
    ("laser", "Laser & Hair Removal", r"laser-hair|diolaze|tattoo|nail-fungus|vein|spider|laser-vein|hair-removal"),
    ("body", "Body Contouring", r"body|contour|evolve|emsculpt|bodytite|fat-|cellulite|slimming|butt|bbl|sculpt"),
    ("injectables", "Injectables", r"botox|dysport|xeomin|daxxify|filler|juvederm|restylane|radiesse|sculptra|kybella|lip|neurotoxin|jawline|cheek|chin|under-eye|thread|pdo|skinvive|belotero|revanesse|hylenex|tear-trough|wrinkle|frown|forehead|crow|hand-filler|cortisone|kenalog"),
    ("skin", "Skin & Facials", r"facial|hydrafacial|peel|microneedling|dermaplaning|prf|prp|skin|acne|pigment|melasma|rosacea|opus|morpheus|forma|resurfacing|photofacial|ipl|moxi|halo|glow|dermal|scar|micro|plasma|rf"),
]
CAT_NAME = dict((k, n) for k, n, _ in CATS)
def categorize(slug, title):
    hay = (slug + " " + title).lower()
    for key, name, rx in CATS:
        if re.search(rx, hay): return key
    return "skin"

# ---------------------------------------------------------------- redirects (also mirrored in bundle/nginx.conf)
REDIRECTS = {
    "/team/": "/our-providers/", "/treatments/": "/service/", "/about/": "/about-us/",
    "/our-providers/robin-arora/": "/our-providers/robin-arora-md/", "/our-providers/stephanie-welker/": "/our-providers/stephanie-welker-fnp-bc/",
    "/locations/locations/": "/locations/", "/locations/ormond-beach/": "/locations/", "/locations/visit-serene-med-spa-in-paintsville-ky/": "/locations/",
    "/locations/huntington-barboursville-wv/": BARB["site"], "/locations/visit-serene-med-spa-in-hudson-oh/": HUDSON["site"],
    "/cosmetic-filler-injectable-treatment-serene-med-spas/": BARB["site"] + "fillers/", "/juvederm-ultra-plus-filler-treatment/": BARB["site"] + "fillers/",
    "/juvederm-ultra-xc-filler-treatment-serene-med-spas/": BARB["site"] + "fillers/", "/top-filler-injection-treatments-serene-med-spas/": BARB["site"] + "fillers/",
    "/juvederm-volbella-xc-treatment-lip-filler-under-eye/": BARB["site"] + "lip-filler/",
    "/wrinkle-treatments/": HUDSON["site"] + "botox/",   # Hudson pricing menu lives on the Hudson site
    "/semaglutide-weight-loss-program-at-serene-med-spa-in-huntington-and-barboursville-wv/": BARB["site"] + "weight-loss/",  # still gets search clicks (GSC 404)
    "/pro-nox-nitrous-treatment/": "/comfort-options/",  # Pro-Nox retired Sep 2026 -> Journavx comfort page
    # Oct 12, 2026: Search Console "Not found (404)" validation failed on these old WordPress URLs -> 301 to the closest live page
    "/contact/": "/contact-us/", "/treatment/laser-hair-removal/": "/laser-hair-removal/",
    "/treatment/semaglutide-weight-loss-program/": "/weight-loss/", "/locations/hudson-oh/": HUDSON["site"],
    "/jawline-filler-treatment-at-serene-med-spa-in-huntington-barboursville-wv/": BARB["site"] + "jawline-filler/",
    "/laser-vein-removal-treatment-at-serene-med-spa-in-huntington-barboursville-wv/": BARB["site"] + "spider-veins/",
    "/booking/ipl-bbl": BARB["site"] + "photofacial/", "/booking/microneedle": BARB["site"] + "microneedling/",
    "/booking/threads": BARB["site"] + "thread-lift/", "/insider/": "/membership/", "/loyalty/": "/membership/",
    # Nov 12, 2026: peptide menu retired (LegitScript) -> 301 to the longevity page
    "/peptide-therapy-benefits-skin-hair-wellness/": BARB["site"] + "longevity/",
    # Nov 20, 2026: exosome services retired (LegitScript: no FDA-approved exosome products) -> 301 to microneedling
    "/exosome-treatment-skin-hair-rejuvenation/": BARB["site"] + "microneedling/",
    "/author/": "/our-providers/", "/wp-content/uploads/2025/11/SERENE-MED-SPA-IV-INFUSIONS-MENU.pdf": BARB["site"] + "iv-therapy/",
}
# Oct 10, 2026: practice rule — never say "vaginal rejuvenation". Old article URLs are renamed (301 from the old URL)
# and the phrase is replaced sitewide in titles, descriptions and article text at build time.
SLUG_RENAMES = {
    "/empowerrf-vaginal-rejuvenation-treatment/": "/empowerrf-intimate-wellness-treatment/",
    # Nov 30, 2026: trademark notice (BrandShield for Cellular Medicine Association, owner of O-Shot, P-Shot,
    # Priapus Shot and Vampire Facial/Facelift). Robin asked to drop those names everywhere; pages renamed + 301.
    "/prp-vaginal-rejuvenation-o-shot/": "/prp-womens-wellness-injection/",
    "/p-shot-and-o-shot-treatments/": "/prp-intimate-wellness-treatments/",
    "/p-shot-benefits-men/": "/prp-mens-wellness-benefits/",
}
REDIRECTS.update(SLUG_RENAMES)
REDIRECTS["/o-shot-prp-womens-wellness/"] = "/prp-womens-wellness-injection/"   # the Oct 10 name of the page
TM_URLS = {"/o-shot-prp-womens-wellness/": "/prp-womens-wellness-injection/"}
# Trademarked names -> generic wording (order matters: combined phrases first).
TM_TERMS = [
    (r"P-?Shot(?:®|&reg;)?\s*(?:&amp;|&|and)\s*O-?Shot(?:®|&reg;)?", "PRP Intimate Wellness"),
    (r"O-?Shot(?:®|&reg;)?\s*(?:&amp;|&|and)\s*P-?Shot(?:®|&reg;)?", "PRP Intimate Wellness"),
    (r"\bO[- ]?Shot(?:®|&reg;)?", "Women’s PRP Injection"),
    (r"\b(?:P[- ]?Shot|Priapus Shot)(?:®|&reg;)?", "Men’s PRP Injection"),
    (r"\bVampire Facelift(?:®|&reg;)?", "PRP Facelift"),
    (r"\bVampire Facial(?:®|&reg;)?", "PRP Microneedling Facial"),
    (r"\bVampire Breast Lift(?:®|&reg;)?", "PRP Breast Treatment"),
]
def _scrub_tm(v):
    for pat, rep in TM_TERMS:
        def r(m, rep=rep):
            w = m.group(0)
            if w.isupper(): return rep.upper()
            return rep
        # never touch file names / URL paths (e.g. /uploads/P-Shot-Serene-Med-Spa.jpg)
        v = re.sub(r"(?i)(?<![/\w-])" + pat + r"(?![\w-]*\.(?:jpe?g|png|webp|gif|svg|pdf))(?![\w-]*/)", r, v)
    v = re.sub(r"((?:Injection|Wellness|INJECTION|WELLNESS)) PRP\b", r"\1", v)   # "Women's PRP Injection PRP" -> no repeat
    v = re.sub(r"(Women|Men)(’s PRP Injection) for \1\b", r"\1\2", v)          # "...Injection for Women" -> no repeat
    for old, new in TM_URLS.items(): v = v.replace(old, new)
    return v
def _scrub_phrase(v):
    def rep(m):
        w = m.group(0)
        if w.isupper(): return "INTIMATE WELLNESS"
        if w[0].isupper() and w.split()[1][0].isupper(): return "Intimate Wellness"
        if w[0].isupper(): return "Intimate wellness"
        return "intimate wellness"
    v = re.sub(r"(?i)vaginal\s+rejuvenation", rep, v)
    for old, new in SLUG_RENAMES.items(): v = v.replace(old, new)
    return _scrub_tm(v)
SKIP_DIRS = {"wp-content", "wp-includes", "wp-json", "wp-admin", "cart", "checkout", "my-account", "login", "logout", "password-reset", "shop", "product", "feed", "_test"}

def write(path, content):
    dst = os.path.join(SITE, path.strip("/"), "index.html") if path != "/" else os.path.join(SITE, "index.html")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8").write(content)

def redirect_page(target):
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={target}"><link rel="canonical" href="{target}"><title>Redirecting…</title></head><body><p>This page has moved to <a href="{target}">{target}</a>.</p></body></html>'

# ---------------------------------------------------------------- inventory
def inventory():
    posts, pages = [], {}
    for root, dirs, files in os.walk(MIRROR):
        rel = os.path.relpath(root, MIRROR)
        top = rel.split(os.sep)[0]
        if top in SKIP_DIRS: dirs[:] = []; continue
        if "index.html" not in files: continue
        slug = "/" if rel == "." else "/" + rel.replace(os.sep, "/") + "/"
        if re.match(r"^/\d{4}/", slug): continue                       # date archives -> /blogs/
        if re.search(r"/[a-z0-9]/$", slug): continue                    # crawl junk (/page/r/ etc.)
        if slug in REDIRECTS and slug not in SLUG_RENAMES: continue
        rec = X.load(MIRROR, slug)
        for k, v in list(rec.items()):
            if isinstance(v, str): rec[k] = _scrub_phrase(v)
        if slug in SLUG_RENAMES: rec["slug"] = SLUG_RENAMES[slug]
        s = rec["raw"]
        bc = re.search(r'<body[^>]*class="([^"]*)"', s); bc = bc.group(1) if bc else ""
        rec["is_post"] = bool(re.search(r"(^| )single-post( |$)", bc))   # not Astra's "ast-single-post"
        rec["cat"] = categorize(slug, rec["title"])
        if rec["og_image"] and not os.path.exists(os.path.join(MIRROR, rec["og_image"].split("?")[0].lstrip("/"))): rec["og_image"] = ""
        if "password protected" in rec["container"].lower() or "password-protected" in rec["raw"].lower(): continue
        if rec["is_post"]: posts.append(rec)
        else: pages[rec["slug"] if slug in SLUG_RENAMES else slug] = rec   # renamed pages live at the new URL
    posts.sort(key=lambda r: r["published"] or "", reverse=True)
    # duplicates (same title) -> canonical to the primary (earliest published, shortest slug)
    groups = {}
    for r in posts: groups.setdefault(re.sub(r"[^a-z0-9]+", " ", r["title"].lower()).strip(), []).append(r)
    for g in groups.values():
        primary = sorted(g, key=lambda r: (r["published"] or "9", len(r["slug"])))[0]
        for r in g:
            r["canonical"] = primary["slug"]; r["is_dup"] = r is not primary
    return posts, pages

def fmt_date(iso):
    try: return datetime.date.fromisoformat(iso[:10]).strftime("%B %-d, %Y")
    except Exception: return ""

def post_card(r, show_cat=True):
    img = f'<img src="{esc(r["og_image"])}" alt="{esc(r["title"])}" loading="lazy">' if r.get("og_image") else ""
    cat = f'<div class="pc-cat">{CAT_NAME[r["cat"]]}</div>' if show_cat else ""
    return f'''<a class="post-card reveal" href="{r["slug"]}">{img}<div class="pc-body">{cat}<h3>{esc(r["title"])}</h3><p>{esc(X.text_of(r["description"], 150) or X.text_of(r["content"], 150))}</p><span class="more">Read more &rsaquo;</span></div></a>'''

# ---------------------------------------------------------------- renderers

def extract_faq(body_html):
    """FAQ section -> [(question, answer_text)] for FAQPage schema. Handles <h3>Q</h3><p>A</p>, <h2>Q</h2> A, and <p><strong>Q?</strong><br>A</p>."""
    m = re.search(r"<h[2-4][^>]*>[^<]*(?:Frequently asked|FAQ)[^<]*</h[2-4]>", body_html, re.I)
    if not m: return []
    tail = body_html[m.end():]
    qa = []
    for q, a in re.findall(r"<strong>\s*([^<]*\?)\s*</strong>\s*(?:<br\s*/?>)?\s*(.*?)</p>", tail, re.S):
        qt, at = X.text_of(q).strip(), X.text_of(a).strip()
        if qt and len(at) > 20: qa.append((qt, at[:1200]))
    if not qa:
        for q, a in re.findall(r"<h[2-4][^>]*>(.*?)</h[2-4]>\s*((?:(?!<h[2-4]).)*)", tail, re.S):
            qt, at = X.text_of(q).strip(), X.text_of(a).strip()
            if not qt.endswith("?") and not re.match(r"(?i)^(how|what|when|why|is|are|can|do|does|will|should|who|which)\b", qt): break
            if len(at) > 20: qa.append((qt, at[:1200]))
    return qa


def fix_alts(body_html, fallback):
    """Give content images a descriptive alt (from the filename) when the CMS left it empty."""
    def alt_from(src):
        name = re.sub(r"\.(jpe?g|png|webp|gif)$", "", src.rsplit("/", 1)[-1], flags=re.I)
        name = re.sub(r"-\d+x\d+$|-scaled$|-\d+$", "", name)
        words = re.sub(r"[-_]+", " ", name).strip()
        if len(words) < 4 or re.match(r"^(img|image|dsc|screenshot|untitled)", words, re.I): return fallback
        return (words[0].upper() + words[1:]).replace(" serene med spa", " — Serene Med Spa")
    def fix(m):
        tag = m.group(0)
        if re.search(r'alt="[^"]+"', tag): return tag
        src = re.search(r'src="([^"]+)"', tag)
        alt = esc(alt_from(src.group(1)) if src else fallback)
        tag = re.sub(r'\salt=""', "", tag)
        return tag[:-1] + f' alt="{alt}">' if not tag.endswith("/>") else tag[:-2] + f' alt="{alt}">'
    return re.sub(r"<img\b[^>]*>", fix, body_html)

def post_author(body_html):
    m = re.search(r"\bBy\s+(?:Dr\.?\s+)?([A-Z][a-z]+\s+[A-Z][a-z]+)", X.text_of(body_html[:800]))
    if m:
        who = AUTHORS.get(m.group(1).lower())
        if who: return who
    return {"@type": "Organization", "name": "Serene Med Spa", "url": SITE_URL + "/"}

def breadcrumb_ld(items):
    """items: [(url, name), ...] absolute or site-relative urls"""
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": X.text_of(n), "item": (u if u.startswith("http") else SITE_URL + u)} for i, (u, n) in enumerate(items)]}
# Vimeo videos on specific articles (Oct 5 2026). "top": videos above the article text; "bottom": a titled block after it.
def _v(vid, title, desc, thumb, upload, duration, portrait=False):
    return {"id": vid, "title": title, "description": desc, "thumb": thumb, "upload": upload, "duration": duration, "portrait": portrait}
V_DYSPORT = _v("1232974406", "Dysport at Serene Med Spa",
    "Dysport (abobotulinumtoxinA) wrinkle relaxer, offered at Serene Med Spa in Hudson, OH and Barboursville, WV.",
    "https://i.vimeocdn.com/video/2208517564-4b926ede95709102db7b7367225c0bb62811f849587aeedbcc492eccadb28296-d_1280", "2026-10-05T06:35:08-04:00", "PT2M6S")
V_SCULPTRA = _v("1232975341", "Sculptra at Serene Med Spa",
    "Sculptra, the collagen biostimulator from Galderma, offered at Serene Med Spa in Hudson, OH and Barboursville, WV.",
    "https://i.vimeocdn.com/video/2208518999-d1e09c62b7c9e97e63c2293b4bd8ad39168065806f344f6a3c1103c4a79ed093-d_1280", "2026-10-05T06:38:43-04:00", "PT59S")
V_SCULPT_LIFT = _v("1232975343", "After GLP-1 Weight Loss: Sculpt & Lift with Restylane and Sculptra",
    "Sculpt & Lift with Restylane and Sculptra helps restore a youthful-looking face after GLP-1 weight loss.",
    "https://i.vimeocdn.com/video/2208519062-3f0a09019b7da86e102a193bbc8f4b2a43c9247860357b835b6b3c77899ceea3-d_960", "2026-10-05T06:38:43-04:00", "PT1M", True)
V_LAURA = _v("1232975340", "Laura's Story: GLP-1 Weight Loss, Restylane and Sculptra",
    "Laura on pairing GLP-1 weight loss with Restylane and Sculptra.",
    "https://i.vimeocdn.com/video/2208519028-ef821d943daf8536e3f9e310fbedd7580ea496567a74321a591a6a2e8f053e1c-d_1280", "2026-10-05T06:38:43-04:00", "PT26S", True)
V_EVOLVEX = _v("1233802650", "EvolveX Body Contouring on WSAZ Studio 3 — Serene Med Spa (Oct 7, 2026)",
    "Stephanie Welker, FNP-BC explains InMode EvolveX body contouring while Cami, an esthetician at Serene Med Spa, is treated live on WSAZ's Studio 3 (aired October 7, 2026).",
    "https://i.vimeocdn.com/video/2209598942-dafe73dba86e2fc96168df259f5550126eb356274119792f514578bfbde56aad-d_1280", "2026-10-07T13:29:41-04:00", "PT2M50S")
_AFTER_GLP1 = {"eyebrow": "After GLP-1 weight loss", "h": "Your &ldquo;after-after&rdquo;: Sculpt &amp; Lift",
    "p": "Losing weight on a GLP-1 can leave the face looking older or hollow. Restylane and Sculptra restore volume and support your skin&rsquo;s own collagen, so your face catches up with the rest of your results.",
    "links": [("/sculptra-treatment-guide/", "Read the Sculptra guide"), ("/what-are-dermal-fillers/", "Dermal fillers")], "vids": [V_SCULPT_LIFT, V_LAURA]}
POST_VIDEOS = {
    "/5-benefits-of-dysport-treatment/": {"top": [V_DYSPORT]},
    "/inmode-evolvex-body-contouring/": {"top": [V_EVOLVEX]},   # WSAZ Studio 3 segment, Oct 8 2026
    "/sculptra-treatment-guide/": {"top": [V_SCULPTRA], "bottom": dict(_AFTER_GLP1, links=[("/what-are-dermal-fillers/", "Dermal fillers")])},
    "/weight-loss/": {"bottom": _AFTER_GLP1},
    "/weight-loss-injections-guide/": {"bottom": _AFTER_GLP1},
    "/semaglutide-weight-loss-program/": {"bottom": _AFTER_GLP1},
    "/tirzepatide-weight-loss-treatment/": {"bottom": _AFTER_GLP1},
    "/medical-weight-loss-benefits-serene-med-spas/": {"bottom": _AFTER_GLP1},
}
POST_VIDEO_CSS = (".vid-row{display:flex;flex-wrap:wrap;gap:22px;justify-content:center;margin:8px 0 22px}"
                  ".vid-wrap.vid-portrait{padding-top:0;aspect-ratio:9/16;width:300px;max-width:100%;margin:0}"
                  ".post-vids{margin:40px 0 0;padding:28px 24px;border-radius:18px;background:var(--sand,#f6f1ea);text-align:center}"
                  ".post-vids h2{margin:6px 0 10px}.post-vids p{max-width:620px;margin:0 auto 18px}")

def _post_video_html(vids):
    import site_lib as _SLV
    out = []
    for v in vids:
        h = _SLV._vimeo_iframe(v["id"], esc(v["title"]))
        if v.get("portrait"): h = h.replace('class="vid-wrap reveal"', 'class="vid-wrap vid-portrait reveal"', 1)
        out.append(h)
    return ('<div class="vid-row">' + "".join(out) + '</div>') if len(out) > 1 or any(v.get("portrait") for v in vids) else "".join(out)

def _video_ld(v):
    return {"@context": "https://schema.org", "@type": "VideoObject", "name": v["title"], "description": v["description"],
            "thumbnailUrl": v["thumb"], "uploadDate": v["upload"], "duration": v["duration"],
            "embedUrl": "https://player.vimeo.com/video/" + v["id"], "contentUrl": "https://vimeo.com/" + v["id"]}

def render_post(r, posts):
    body_html = r["content"]
    # drop a leading H1/H2 duplicating the title
    body_html = re.sub(r"^\s*<h[12]>[^<]*</h[12]>", "", body_html)
    body_html = fix_alts(body_html, r["title"])
    related = [p for p in posts if p["cat"] == r["cat"] and p["slug"] != r["slug"] and not p.get("is_dup")][:3]
    date = fmt_date(r["published"]); mod = fmt_date(r["modified"])
    author = r["author"] or "Serene Med Spa"
    fig = f'<div class="post-fig reveal"><img src="{esc(r["og_image"])}" alt="{esc(r["title"])}" width="1200" height="675"></div>' if r["og_image"] else ""
    ov = POST_OVERRIDES.get(r["slug"], {})
    seo_title = ov.get("title") or r["title"]
    if "Serene" not in seo_title and len(seo_title) <= 44: seo_title += " | Serene Med Spa"
    seo_desc = ov.get("description") or r["description"] or X.text_of(body_html, 155)
    article = {"@context": "https://schema.org", "@type": "Article", "headline": r["title"], "description": seo_desc,
               "image": (SITE_URL + r["og_image"]) if r["og_image"] else None, "datePublished": r["published"], "dateModified": r["modified"] or r["published"],
               "author": post_author(body_html), "reviewedBy": REVIEWER,
               "publisher": {"@type": "Organization", "name": "Serene Med Spa", "logo": {"@type": "ImageObject", "url": SITE_URL + LOGO}},
               "mainEntityOfPage": SITE_URL + r["slug"], "inLanguage": "en-US"}
    blocks = [article, breadcrumb_ld([("/", "Home"), ("/service/", "Treatments"), ("/service/#" + r["cat"], CAT_NAME[r["cat"]]), (r["slug"], r["title"])])]
    faq = extract_faq(body_html)
    if len(faq) >= 2:
        blocks.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq[:12]]})
    blocks += ov.get("ld_extra", [])
    pv = POST_VIDEOS.get(r["slug"]) or {}   # Vimeo videos (see POST_VIDEOS)
    video_html = video_bottom = ""
    if pv.get("top"):
        video_html = _post_video_html(pv["top"])
        blocks += [_video_ld(v) for v in pv["top"]]
    if pv.get("bottom"):
        b = pv["bottom"]
        links = " ".join(f'<a class="btn btn-sm btn-outline" href="{u}">{t}</a>' for u, t in b.get("links", []))
        video_bottom = (f'<div class="post-vids reveal"><span class="eyebrow">{b["eyebrow"]}</span><h2>{b["h"]}</h2><p>{b["p"]}</p>'
                        + _post_video_html(b["vids"]) + (f'<p>{links}</p>' if links else "") + '</div>')
        blocks += [_video_ld(v) for v in b["vids"]]
    if video_html or video_bottom:
        video_html += f'<style>{VIDEO_CSS}{POST_VIDEO_CSS}</style>'
    ld = json.dumps(blocks, ensure_ascii=False)
    lslug = LOCAL_MAP.get(r["slug"].strip("/"))
    local_card = ""
    if lslug:
        hl = f'<li><a href="/hudson/{lslug}/">Hudson, OH pricing &amp; booking &rsaquo;</a></li>' if lslug not in LOCAL_MISSING["hudson"] else ""
        bl = f'<li><a href="/barboursville/{lslug}/">Barboursville, WV pricing &amp; booking &rsaquo;</a></li>' if lslug not in LOCAL_MISSING["barboursville"] else ""
        local_card = f'<div class="card"><h3>Local pricing</h3><p style="font-size:.95rem">Each office publishes its own menu and prices.</p><ul>{hl}{bl}</ul></div>'
    # sibling guides about the same treatment (priority: cost / what-is / main article first)
    sibs = [p for p in posts if not p.get("is_dup") and p["slug"] != r["slug"] and LOCAL_MAP.get(p["slug"].strip("/")) == lslug] if lslug else []
    sibs.sort(key=lambda p: (0 if "cost" in p["slug"] else 1 if "what-is" in p["slug"] else 2 if p["slug"].strip("/") == lslug else 3, p["title"]))
    guides_card = ('<div class="card"><h3>Related guides</h3><ul>' + "".join(f'<li><a href="{p["slug"]}">{esc(POST_OVERRIDES.get(p["slug"], {}).get("h1") or p["title"])}</a></li>' for p in sibs[:4]) + '</ul></div>') if sibs else ""
    if lslug in ("weight-loss", "medical-weight-loss", "hormone-optimization", "longevity"):
        guides_card += '<div class="card"><h3>Prefer a video visit?</h3><p style="font-size:.95rem">Weight management and hormone care by telehealth in OH, WV, KY and FL.</p><ul><li><a href="/telehealth/">Serene Telehealth &rsaquo;</a></li>' + ('<li><a href="/weight-loss/brand-name-medications/">Brand-name medication self-pay prices &rsaquo;</a></li>' if lslug in ("weight-loss", "medical-weight-loss") else '') + '</ul></div>'
    # partner / verified-provider card for the treatment this guide is about (same badges as the office sites)
    PARTNER_CARDS = {
        "morpheus8": ("inmode-morpheus8-verified.png", "InMode Morpheus8 Verified Provider", "Serene Med Spa is an InMode Morpheus8 Verified Provider: genuine devices and tips, InMode-trained physicians."),
        "empowerrf": ("inmode-morpheus8-verified.png", "InMode Verified Provider", "EmpowerRF (Morpheus8V, FormaV and VTone) by InMode, performed under physician direction."),
        "botox": ("allergan-platinum-2026.png", "Allergan Platinum Partner 2026", "Genuine BOTOX&reg; Cosmetic, Juv&eacute;derm&reg;, SKINVIVE&trade; and Kybella&reg; from Allergan Aesthetics."),
        "fillers": ("allergan-platinum-2026.png", "Allergan Platinum Partner 2026", "Genuine Juv&eacute;derm&reg; fillers from Allergan Aesthetics."),
        "lip-filler": ("allergan-platinum-2026.png", "Allergan Platinum Partner 2026", "Genuine Juv&eacute;derm&reg; fillers from Allergan Aesthetics."),
        "cheek-filler": ("allergan-platinum-2026.png", "Allergan Platinum Partner 2026", "Genuine Juv&eacute;derm&reg; fillers from Allergan Aesthetics."),
        "under-eye-filler": ("allergan-platinum-2026.png", "Allergan Platinum Partner 2026", "Genuine Juv&eacute;derm&reg; fillers from Allergan Aesthetics."),
        "jawline-filler": ("allergan-platinum-2026.png", "Allergan Platinum Partner 2026", "Genuine Juv&eacute;derm&reg; fillers from Allergan Aesthetics."),
        "skinvive": ("allergan-platinum-2026.png", "Allergan Platinum Partner 2026", "Genuine SKINVIVE&trade; by Juv&eacute;derm&reg;."),
        "kybella": ("allergan-platinum-2026.png", "Allergan Platinum Partner 2026", "Genuine Kybella&reg; from Allergan Aesthetics."),
        "sculptra": ("galderma-aspire-president-2026.png", "Galderma ASPIRE President 2026", "Genuine Sculptra&reg;, Restylane&reg; and Dysport&reg; from Galderma."),
        "hormone-optimization": ("biote-certified-provider.webp", "Biote Certified Provider", "Physician-led hormone optimization with Biote lab panels."),
    }
    pc = PARTNER_CARDS.get(lslug or "")
    if pc:
        guides_card = (f'<div class="card" style="text-align:center"><img src="/img/badges/{pc[0]}" alt="{pc[1]}" style="width:120px;height:auto;display:block;margin:0 auto 12px" loading="lazy">'
                       f'<h3>{pc[1]}</h3><p style="font-size:.95rem">{pc[2]}</p></div>') + guides_card
    body = f'''<section class="post-hero"><div class="wrap">
  <div class="crumbs"><a href="/">Home</a> &rsaquo; <a href="/service/">Treatments</a> &rsaquo; <a href="/service/#{r["cat"]}">{CAT_NAME[r["cat"]]}</a></div>
  <h1 style="max-width:24ch">{esc(ov.get("h1") or r["title"])}</h1>
  <div class="post-meta" style="margin-top:14px">{CAT_NAME[r["cat"]]}{(' &middot; ' + date) if date else ''}{(' &middot; Updated ' + mod) if mod and mod != date else ''} &middot; Medically reviewed by Robin Arora, MD</div>
  {fig}
</div></section>
<section style="padding-top:20px"><div class="wrap post-wrap">
  <article class="prose">{video_html}{body_html}{video_bottom}
    <p style="margin-top:34px;font-size:.9rem;color:var(--muted)">Individual results vary. This article is educational and is not a substitute for a consultation with a licensed medical provider. Treatments are performed at Serene Med Spa in Hudson, OH and Barboursville, WV under the medical direction of Robin Arora, MD.</p>
  </article>
  <aside class="side">
    <div class="card"><h3>Book a complimentary consultation</h3><p style="font-size:.95rem">Same-week appointments. Choose the office nearest you.</p>
      <a class="btn btn-sm" href="{HUDSON["book"]}" target="_blank" rel="noopener">Hudson, OH</a>
      <a class="btn btn-sm" href="{BARB["book"]}" target="_blank" rel="noopener">Barboursville, WV</a>
      <a class="btn btn-sm btn-outline" href="/telehealth/">Telehealth visit</a></div>
    {local_card}{guides_card}
    <div class="card"><h3>Call or text</h3><ul><li>Hudson &middot; <a href="tel:{HUDSON["tel"]}">{HUDSON["phone"]}</a></li><li>Barboursville &middot; <a href="tel:{BARB["tel"]}">{BARB["phone"]}</a></li><li>Telehealth &middot; <a href="tel:{TELE["tel"]}">{TELE["phone"]}</a></li></ul></div>
    <div class="card"><h3>Helpful links</h3><ul><li><a href="/post-care-instructions/">Post-care instructions</a></li><li><a href="/specials/">This month&rsquo;s specials</a></li><li><a href="/financing/">Financing &amp; payment plans</a></li><li><a href="/membership/">Membership</a></li><li><a href="/recommendation-webapp/">Treatment finder</a></li></ul></div>
  </aside>
</div></section>
{('<section class="tint-sand related"><div class="wrap"><div class="section-head"><span class="eyebrow">Keep reading</span><h2>Related treatments</h2></div><div class="grid g3">' + "".join(post_card(p, False) for p in related) + '</div></div></section>') if related else ''}
{book_band()}'''
    extra = f'<link rel="canonical" href="{SITE_URL}{r["canonical"]}">' if r.get("is_dup") else ""
    page = shell(r["slug"], seo_title, seo_desc, body, og_image=r["og_image"], ld=ld)
    if extra: page = re.sub(r'<link rel="canonical" href="[^"]*">', extra, page, count=1)
    return page

FILTER_HTML = '''<div class="filter"><input type="search" id="q" placeholder="Search treatments (e.g. Botox, HydraFacial, weight loss)…" aria-label="Search treatments"></div>
<script>document.addEventListener('DOMContentLoaded',function(){var q=document.getElementById('q');if(!q)return;q.addEventListener('input',function(){var v=q.value.trim().toLowerCase();document.querySelectorAll('.post-card').forEach(function(c){c.classList.toggle('hidden',v&&c.textContent.toLowerCase().indexOf(v)<0);});document.querySelectorAll('section[id]').forEach(function(s){var vis=s.querySelectorAll('.post-card:not(.hidden)').length;if(s.querySelector('.post-card'))s.classList.toggle('hidden',vis===0);});});});</script>'''

def render_service(posts):
    groups = {}
    for p in posts:
        if p.get("is_dup") or p["cat"] == "about": continue
        groups.setdefault(p["cat"], []).append(p)
    order = ["injectables", "skin", "laser", "body", "wellness", "intimate", "hair"]
    nav = '<div class="cat-nav">' + "".join(f'<a href="#{k}">{CAT_NAME[k]}</a>' for k in order if k in groups) + '</div>' + FILTER_HTML
    secs = ""
    for i, k in enumerate(order):
        if k not in groups: continue
        items = sorted(groups[k], key=lambda p: p["title"])
        secs += f'''<section id="{k}" class="{'tint-sand' if i % 2 else ''}" style="padding:56px 0"><div class="wrap"><div class="section-head"><span class="eyebrow">{len(items)} treatments</span><h2>{CAT_NAME[k]}</h2></div><div class="grid g3">{"".join(post_card(p, False) for p in items)}</div></div></section>'''
    body = page_hero("Treatments &amp; services", "Physician-led aesthetics and wellness across two offices and by telehealth. Browse by category, or use the <a href='/recommendation-webapp/'>treatment finder</a> if you&rsquo;re not sure where to start.", [("/", "Home"), (None, "Treatments")], "Hudson, OH &middot; Barboursville, WV") + \
        f'<section style="padding:36px 0 0"><div class="wrap">{nav}<p class="lede" style="font-size:1rem">Location-specific pricing and booking: <a href="{HUDSON["site"]}">Hudson</a> &middot; <a href="{BARB["site"]}">Barboursville</a>.</p></div></section>' + secs + book_band()
    return shell("/service/", "Med Spa Treatments & Services | Serene Med Spa – Hudson, OH & Barboursville, WV",
                 "Every treatment at Serene Med Spa — injectables, skin and laser, body contouring, wellness, intimate health and hair restoration — explained by our physician-led team.", body)

def render_blogs(posts):
    cards = "".join(post_card(p) for p in posts if not p.get("is_dup"))
    body = page_hero("Serene Journal", f"Treatment guides, pricing explainers and skin-health notes from our physicians and providers. Our newest articles are published on <a href='{BLOG}'>blog.serenemedspas.com</a>.", [("/", "Home"), (None, "Blog")], f"{len(posts)} articles") + \
        f'<section id="all"><div class="wrap">{FILTER_HTML}<div class="grid g3">{cards}</div></div></section>' + book_band()
    return shell("/blogs/", "Med Spa Blog | Serene Med Spa", "Treatment guides, pricing explainers and skin-health articles from Serene Med Spa in Hudson, OH and Barboursville, WV.", body)

def render_prose(r, path=None, title=None, lede="", eyebrow="", crumbs=None, extra=""):
    """title, lede, eyebrow are HTML (entities allowed); when title is omitted the record title is escaped."""
    path = path or r["slug"]
    title_html = title or esc(r["title"])
    title_txt = X.text_of(title_html)
    content = fix_alts(re.sub(r"^\s*<h[12]>[^<]*</h[12]>", "", r["content"]), title_txt)
    body = page_hero(title_html, lede, crumbs or [("/", "Home"), (None, title_html)], eyebrow) + f'<section><div class="wrap"><article class="prose">{content}{extra}</article></div></section>'
    return shell(path, title_txt + " | Serene Med Spa", r["description"] or X.text_of(content, 155), body, og_image=r.get("og_image"))

def render_embed(r, path=None, title=None, description=None, hero=None, noindex=False):
    """Self-styled block(s) pasted into the WP page -> dropped into the new shell as-is."""
    path = path or r["slug"]
    widgets = X.html_widgets(r["container"])
    inner = "".join(X.widget_body(w) for w in widgets) if widgets else X.simplify(r["container"])
    inner = re.sub(r"<script>(?:(?!</script>).)*?zf-consult(?:(?!</script>).)*?</script>", "", inner, flags=re.S)
    body = (hero or "") + f'<section class="embed"><div class="wrap">{inner}</div></section>'
    return shell(path, (title or r["title"]) + " | Serene Med Spa", description or r["description"] or X.text_of(inner, 155), body, og_image=r.get("og_image"), noindex=noindex)

# ---------------------------------------------------------------- main
def main():
    if os.path.isdir(SITE): shutil.rmtree(SITE, ignore_errors=True)
    os.makedirs(SITE, exist_ok=True)
    posts, pages = inventory()
    for r in posts: r["content"] = X.simplify(r["container"])
    for r in pages.values(): r["content"] = X.simplify(r["container"])
    print(f"gen_site: {len(posts)} posts, {len(pages)} pages")

    # assets: uploads only (images, pdfs); no plugins/themes/wp-includes
    up_src, up_dst = os.path.join(MIRROR, "wp-content", "uploads"), os.path.join(SITE, "wp-content", "uploads")
    shutil.copytree(up_src, up_dst, ignore=shutil.ignore_patterns("elementor", "*.css", "*.js", "._*", ".DS_Store"))
    # brand photos (real office/team shots shared with the location sites) -> /img/
    img_src = os.path.join(HERE, "assets", "img")
    if os.path.isdir(img_src): shutil.copytree(img_src, os.path.join(SITE, "img"), ignore=shutil.ignore_patterns("._*", ".DS_Store"))
    # self-hosted video (social-media source files, WSAZ segments) -> /media/  (assets/media/; keep files < 90 MB for GitHub)
    med_src = os.path.join(HERE, "assets", "media")
    if os.path.isdir(med_src): shutil.copytree(med_src, os.path.join(SITE, "media"), ignore=shutil.ignore_patterns("._*", ".DS_Store"))
    css = CSS
    open(os.path.join(SITE, "main.css"), "w", encoding="utf-8").write(css)
    cssv = hashlib.md5(css.encode()).hexdigest()[:8]
    fav = "/wp-content/uploads/2024/05/cropped-Picsart_24-04-29_23-12-11-081-1.png"
    if os.path.exists(os.path.join(SITE, fav.strip("/"))): shutil.copy(os.path.join(SITE, fav.strip("/")), os.path.join(SITE, "favicon.png"))

    out = {}
    # posts (duplicate-slug copies of the same article become 301s to the primary instead of full pages)
    dup_redirects = {}
    for r in posts:
        if r.get("is_dup"):
            dup_redirects[r["slug"]] = r["canonical"]; out[r["slug"]] = redirect_page(r["canonical"])
        else:
            out[r["slug"]] = render_post(r, posts)
    # guides.json: local treatment slug -> main-site guides (read by the office builds to link back to the articles)
    guides = {}
    for r in posts:
        if r.get("is_dup"): continue
        ls = LOCAL_MAP.get(r["slug"].strip("/"))
        if ls: guides.setdefault(ls, []).append({"url": r["slug"], "title": POST_OVERRIDES.get(r["slug"], {}).get("h1") or r["title"],
                                                  "rank": 0 if "cost" in r["slug"] else 1 if "what-is" in r["slug"] else 2 if r["slug"].strip("/") == ls else 3})
    for ls in guides: guides[ls] = [dict(url=g["url"], title=g["title"], **({"only": GUIDES_ONLY[g["url"].strip("/")]} if g["url"].strip("/") in GUIDES_ONLY else {}))
                       for g in sorted(guides[ls], key=lambda g: (g["rank"], g["title"]))[:3]]
    gj = json.dumps(guides, ensure_ascii=False)
    open(os.path.join(SITE, "guides.json"), "w", encoding="utf-8").write(gj)
    open(os.path.join(HERE, "guides.json"), "w", encoding="utf-8").write(gj)
    # nginx reads this map (see bundle/nginx.conf: map $uri $moved_to { include .../_redirects.map; })
    all_redirects = dict(REDIRECTS); all_redirects.update(dup_redirects)
    os.makedirs(SITE, exist_ok=True)
    with open(os.path.join(SITE, "_redirects.map"), "w", encoding="utf-8") as f:
        for src, dst in sorted(all_redirects.items()):
            f.write(f'"{src}" "{dst}";\n')
            if src.rstrip("/") != src:   # Oct 12, 2026: no duplicate keys (nginx refuses to start on a duplicate map key)
                f.write(f'"{src.rstrip("/")}" "{dst}";\n')
    print(f"gen_site: {len(dup_redirects)} duplicate-slug articles -> 301, {len(all_redirects)} redirects in _redirects.map")
    # generated indexes
    out["/service/"] = render_service(posts)
    out["/blogs/"] = render_blogs(posts)
    # custom pages
    out.update(P.build(pages, posts, render_prose, render_embed))
    # redirects
    for src, dst in REDIRECTS.items(): out[src] = redirect_page(dst)
    for slug, r in pages.items():
        if slug not in out:
            print("gen_site: page without a renderer, falling back to prose:", slug)
            out[slug] = render_prose(r)
    for path, content in out.items():
        write(path, content.replace("%%CSSV%%", cssv))
    print(f"gen_site: wrote {len(out)} pages -> {SITE}")

if __name__ == "__main__":
    main()
