# -*- coding: utf-8 -*-
"""site_lib.py — shared shell (head/nav/footer), brand constants and helpers for serenemedspas.com (static)."""
import re, html, os, json
import seo_meta as SEO

SITE_URL = "https://serenemedspas.com"
LOGO = "/wp-content/uploads/2024/11/Serene_Logo-1024x574.png"
HUDSON = {"name": "Hudson, OH", "addr1": "50 W Streetsboro St, Suite 2", "addr2": "Hudson, OH 44236", "tel": "+13304605915",
          "phone": "(330) 460-5915", "book": "https://booking.mangomint.com/serenemedspa/Hudson", "site": "/hudson/",  # folded into the main domain (Phase 3, Sep 2026)
          "map": "https://maps.google.com/maps?q=50+W+Streetsboro+St+Suite+2,+Hudson,+OH+44236", "state": "Ohio",
          "sms": "+13303032031", "text": "(330) 303-2031"}  # Mangomint two-way texting number (Robin, Oct 10 2026: Text before Call)
BARB = {"name": "Barboursville, WV", "addr1": "1 Chateau Grove Ln", "addr2": "Barboursville, WV 25504", "tel": "+13045200461",
        "phone": "(304) 520-0461", "book": "https://booking.mangomint.com/serenemedspa/Barboursville", "site": "/barboursville/",  # folded into the main domain (Phase 2, Sep 2026)
        "map": "https://maps.google.com/maps?q=1+Chateau+Grove+Ln,+Barboursville,+WV+25504", "state": "West Virginia",
        "sms": "+13043960295", "text": "(304) 396-0295"}  # Mangomint two-way texting number
TELE = {"phone": "(330) 775-2452", "tel": "+13307752452", "spruce": "https://spruce.care/serene-telehealth", "consent": "https://form.jotform.com/262647300953054"}
BLOG = "https://blog.serenemedspas.com/"
GTAG = "AW-788907512"
META_PIXEL = "475660982946848"

# ------------------------------------------------------------------ CSS
CSS = r"""
:root{
  /* Serene design system v2 — modeled on the top US med spa sites (serif display + geometric sans, forest green + lavender + white) */
  --forest:#10322F;--forest-700:#1B4A44;--forest-500:#3E7F78;--mint:#DDEBE5;
  --lav:#C4C7E6;--lav-100:#ECEDF7;--grey:#F5F7FA;--white:#fff;
  --ink:#121417;--ink-soft:#4B5563;--muted:#8E919C;--rule:#E5E7EB;--gold:#C9A56B;
  /* legacy aliases used across templates */
  --teal-900:var(--forest);--teal-700:var(--forest-700);--teal-500:var(--forest-500);--teal-100:var(--mint);
  --sage:#6F9A8F;--sage-100:var(--lav-100);--sand:var(--grey);--paper:#fff;--rose:#D98A8A;
  --shadow:0 20px 50px -24px rgba(16,50,47,.35);
  --r:20px;
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{font-family:'Poppins',system-ui,-apple-system,'Segoe UI',sans-serif;color:var(--ink);background:#fff;line-height:1.7;font-weight:400;font-size:16px;overflow-x:hidden}
h1,h2,h3,h4{font-family:'Noto Serif Display',Georgia,serif;font-weight:400;line-height:1.08;color:var(--forest)}
h1,h2{text-transform:uppercase;letter-spacing:.035em}
h1{font-size:clamp(2.4rem,5.2vw,4.4rem)}h2{font-size:clamp(1.85rem,3.3vw,2.75rem)}h3{font-size:1.5rem;letter-spacing:.01em}h4{font-size:1.05rem;font-family:'Poppins',sans-serif;font-weight:600}
p{margin:0 0 1em}
a{color:var(--forest-700);text-decoration:none}
img{max-width:100%;height:auto;display:block}
.wrap{max-width:1240px;margin:0 auto;padding:0 24px}
.narrow{max-width:820px}
section{padding:84px 0}
.script{font-family:'Oooh Baby',cursive;font-size:clamp(1.6rem,2.6vw,2.3rem);color:var(--forest-500);text-transform:none;letter-spacing:0;line-height:1.1;display:block;margin-bottom:6px}
.eyebrow{display:inline-block;font-size:.68rem;letter-spacing:.24em;text-transform:uppercase;font-weight:600;color:var(--forest);background:var(--lav-100);padding:7px 14px;border-radius:4px;margin-bottom:18px}
.lede{font-size:1.1rem;color:var(--ink-soft);max-width:62ch;line-height:1.75}
.section-head{max-width:760px;margin-bottom:44px}
.section-head.center{margin-left:auto;margin-right:auto;text-align:center}
.section-head.center .lede{margin:0 auto}
.btn{display:inline-block;background:var(--forest);color:#fff;padding:17px 34px;border-radius:40px;font-size:.76rem;letter-spacing:.2em;text-transform:uppercase;font-weight:600;transition:.25s;border:1.5px solid var(--forest);cursor:pointer;line-height:1.2;text-align:center;font-family:'Poppins',sans-serif}
.btn:hover{background:var(--forest-700);border-color:var(--forest-700);transform:translateY(-2px);box-shadow:var(--shadow)}
.btn-outline{background:transparent;color:var(--forest)}
.btn-outline:hover{background:var(--forest);color:#fff}
.btn-ghost{background:transparent;border-color:rgba(255,255,255,.85);color:#fff}
.btn-ghost:hover{background:#fff;color:var(--forest);border-color:#fff}
.btn-lav{background:var(--lav);border-color:var(--lav);color:var(--forest)}
.btn-lav:hover{background:#fff;border-color:#fff;color:var(--forest)}
.btn-sm{padding:12px 22px;font-size:.7rem}
.tint-sand{background:var(--grey)}.tint-teal{background:var(--forest);color:#fff}.tint-teal h2,.tint-teal h3{color:#fff}.tint-teal .eyebrow{background:rgba(255,255,255,.12);color:#fff}.tint-teal .lede{color:rgba(255,255,255,.82)}
.tint-sage{background:var(--lav-100)}
.tint-lav{background:var(--lav)}
.grid{display:grid;gap:24px}
.g2{grid-template-columns:repeat(2,minmax(0,1fr))}.g3{grid-template-columns:repeat(3,minmax(0,1fr))}.g4{grid-template-columns:repeat(4,minmax(0,1fr))}.g6{grid-template-columns:repeat(6,minmax(0,1fr))}
.card{background:#fff;border:1px solid var(--rule);border-radius:var(--r);padding:30px;transition:.25s}
.card:hover{transform:translateY(-3px);box-shadow:var(--shadow);border-color:transparent}
.card h3{margin-bottom:8px}
.card p{color:var(--ink-soft);margin-bottom:12px}
.card .more{font-size:.72rem;letter-spacing:.18em;text-transform:uppercase;font-weight:600}
/* promo + header */
.promo{background:var(--lav);color:var(--forest);text-align:center;font-size:.8rem;letter-spacing:.02em;padding:9px 16px;font-weight:500}
.promo a{color:var(--forest);text-decoration:underline;text-underline-offset:3px}
header{position:sticky;top:0;z-index:60;background:#fff;border-bottom:1px solid var(--rule)}
/* ABIM board-certification bar at the bottom of the header (every page, all three sites) */
.cred-bar{border-top:1px solid var(--rule);background:#fff}
.cred-bar .wrap{display:flex;justify-content:center;align-items:center;min-height:34px;padding-top:4px;padding-bottom:4px}
.cred-link{display:inline-flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:6px 10px;font-size:.72rem;line-height:1.3;color:var(--ink-soft);text-decoration:none;text-align:center}
.cred-link b{color:var(--forest);font-weight:600}
.cred-link img{width:26px;height:26px;display:block;flex:0 0 auto}
.cred-verify{color:var(--forest);text-decoration:underline;text-underline-offset:2px}
.cred-short{display:none}
@media (max-width:640px){.nav~.cred-bar .cred-long{display:none}.nav~.cred-bar .cred-short{display:inline}.nav~.cred-bar .cred-link{flex-wrap:nowrap;font-size:.68rem;gap:8px}.nav~.cred-bar .wrap{min-height:30px}}

.nav{display:flex;align-items:center;justify-content:space-between;height:84px;gap:18px;position:relative}
.nav .logo img{height:50px;width:auto}
.nav ul{display:flex;gap:2px;list-style:none;align-items:center;flex:1;justify-content:center}
.nav ul li{position:relative}
.nav ul a{font-size:.72rem;letter-spacing:.18em;text-transform:uppercase;color:var(--ink);font-weight:600;padding:12px 13px;display:block;white-space:nowrap;transition:.2s;border-bottom:2px solid transparent}
.car{display:inline-block;width:5px;height:5px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:rotate(45deg);margin:0 0 3px 7px;opacity:.7;vertical-align:middle;transition:.2s}
.nav ul li:hover>a>.car{transform:rotate(225deg);margin-bottom:0}
.drop a .car{display:none}
.nav ul li:hover>a,.nav ul a:hover{color:var(--forest-500)}
.drop{position:absolute;top:100%;left:0;min-width:250px;background:#fff;border:1px solid var(--rule);border-radius:0 0 16px 16px;padding:12px;box-shadow:var(--shadow);display:none;z-index:70}
.nav ul li.has-mega{position:static}.drop.mega{min-width:0;width:min(1000px,calc(100vw - 32px));display:none;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px 28px;padding:26px 30px 28px;left:50%;transform:translateX(-50%)}
.nav li:hover>.drop{display:block}.nav li:hover>.drop.mega{display:grid}
.drop.mega::before{content:"";position:absolute;left:0;right:0;top:-48px;height:48px}
.nav .drop a{text-transform:none;letter-spacing:0;font-size:.9rem;line-height:1.35;padding:7px 8px;font-weight:400;border:0;color:var(--ink-soft);white-space:normal}
.nav .drop a:hover{color:var(--forest);background:var(--grey);border-radius:6px;border-bottom-color:transparent}
.drop h5{font-family:'Poppins',sans-serif;font-size:.66rem;letter-spacing:.22em;text-transform:uppercase;color:var(--muted);margin:4px 8px 8px}
.nav .drop .view-all{font-weight:600;color:var(--forest);margin-top:4px}
.nav-right{display:flex;align-items:center;gap:10px;flex:0 0 auto}
.nav .btn{padding:14px 26px;font-size:.7rem}
.locpick{position:relative}
.locpick>button{font:inherit;font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;font-weight:600;color:var(--forest);background:#fff;border:1.5px solid var(--forest);border-radius:40px;padding:13px 20px;cursor:pointer;display:flex;align-items:center;gap:8px;line-height:1.2}
.locpick>button:hover{background:var(--grey)}
.locpick .drop{left:auto;right:0;min-width:300px;border-radius:16px;top:calc(100% + 8px);padding:16px}
.locpick.open .drop{display:block}
.locpick .drop b{display:block;font-size:.66rem;letter-spacing:.22em;text-transform:uppercase;color:var(--muted);margin:0 8px 8px;font-weight:600}
.locpick .drop button{display:block;width:100%;text-align:left;font:inherit;font-size:.95rem;padding:10px 12px;border:0;background:none;cursor:pointer;border-radius:8px;color:var(--ink)}
.locpick .drop button:hover{background:var(--grey)}
.locpick .drop button small{display:block;font-size:.78rem;color:var(--muted)}
.locpick .drop button.on{background:var(--lav-100)}
.menu-toggle{display:none;background:none;border:0;font-size:1.8rem;color:var(--forest);cursor:pointer}
/* hero */
.hero{position:relative;min-height:86vh;display:flex;align-items:center;color:#fff;
  background:linear-gradient(90deg,rgba(16,50,47,.78) 0%,rgba(16,50,47,.45) 55%,rgba(16,50,47,.1) 100%),url('/wp-content/uploads/2024/07/IMG_0253-1.webp') center/cover no-repeat}
.hero h1{color:#fff;max-width:15ch}
.hero .script{color:#DDE0F5}
.hero .lede{color:rgba(255,255,255,.9);font-size:1.15rem;margin:22px 0 32px}
.hero .eyebrow{background:rgba(255,255,255,.14);color:#fff}
.hero-cta{display:flex;gap:12px;flex-wrap:wrap}
.hero-chips{display:flex;gap:10px;flex-wrap:wrap;margin-top:36px}
.chip{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.4);padding:8px 14px;border-radius:30px;font-size:.74rem;letter-spacing:.08em;text-transform:uppercase;font-weight:500;backdrop-filter:blur(4px)}
/* trust strip */
.trust{background:var(--lav);padding:16px 0}
.trust .wrap{display:flex;justify-content:space-around;gap:16px;flex-wrap:wrap}
.trust span{font-size:.7rem;letter-spacing:.22em;text-transform:uppercase;font-weight:600;color:var(--forest);display:flex;align-items:center;gap:10px}
.trust span::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--forest)}
/* page hero (interior) */
.page-hero{background:var(--grey);padding:72px 0 56px;text-align:center}
.page-hero h1{max-width:22ch;margin:0 auto}
.page-hero .lede{margin:18px auto 0}
.crumbs{font-size:.68rem;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin-bottom:20px}
.crumbs a{color:var(--muted)}
/* treatment category arches */
.arch{display:block;text-align:center;position:relative;transition:.3s}
.arch img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:999px 999px 26px 26px;filter:saturate(.9)}
.arch span{display:inline-block;background:var(--forest);color:#fff;font-size:.66rem;letter-spacing:.22em;text-transform:uppercase;font-weight:600;padding:10px 16px;border-radius:30px;margin-top:-22px;position:relative;box-shadow:0 8px 20px -10px rgba(0,0,0,.5)}
.arch:hover{transform:translateY(-6px)}
/* locations */
.loc{display:grid;grid-template-columns:1.05fr .95fr;overflow:hidden;background:#fff;border:1px solid var(--rule);border-radius:var(--r)}
.loc .loc-body{padding:36px}
.loc .map{width:100%;height:100%;min-height:280px;border:0;display:block}
.loc dl{margin:14px 0 22px}.loc dt{font-size:.66rem;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);font-weight:600;margin-top:12px}
.loc dd{font-size:1.02rem;font-weight:500}
.loc .state,.state{font-size:.66rem;letter-spacing:.24em;text-transform:uppercase;color:var(--forest-500);font-weight:600}
.actions{display:flex;gap:10px;flex-wrap:wrap}
/* location tiles (home) */
.loctile{position:relative;display:flex;flex-direction:column;justify-content:flex-end;min-height:420px;border-radius:var(--r);overflow:hidden;color:#fff;padding:34px;background:var(--forest)}
.loctile img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:.6s}
.loctile:hover img{transform:scale(1.04)}
.loctile::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(16,50,47,0) 30%,rgba(16,50,47,.92) 100%)}
.loctile>*:not(img){position:relative;z-index:1}
.loctile h3{color:#fff;font-size:2.1rem;text-transform:uppercase;letter-spacing:.04em;margin:6px 0 6px}
.loctile p{color:rgba(255,255,255,.85);margin-bottom:16px;max-width:40ch}
.loctile .state{color:#DDE0F5}
/* concern tiles */
.tile{position:relative;border-radius:var(--r);overflow:hidden;aspect-ratio:4/3;display:block}
.tile img{width:100%;height:100%;object-fit:cover;transition:.5s}
.tile:hover img{transform:scale(1.05)}
.tile span{position:absolute;left:0;right:0;bottom:0;padding:18px 20px;color:#fff;font-family:'Noto Serif Display',serif;font-size:1.35rem;text-transform:uppercase;letter-spacing:.04em;background:linear-gradient(transparent,rgba(16,50,47,.9))}
/* tools */
.tool{display:flex;gap:16px;align-items:flex-start;background:#fff;border:1px solid var(--rule);border-radius:16px;padding:20px 22px;transition:.25s}
.tool:hover{border-color:var(--forest-500);box-shadow:var(--shadow);transform:translateY(-2px)}
.tool b{display:inline-flex;width:40px;height:40px;border-radius:50%;background:var(--lav-100);color:var(--forest);align-items:center;justify-content:center;font-family:'Noto Serif Display',serif;font-size:1.2rem;flex:0 0 40px}
.tool>div{min-width:0}.tool h4{margin-bottom:2px;color:var(--forest)}.tool p{font-size:.9rem;color:var(--ink-soft);margin:0}
/* stats */
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px;text-align:center}
.stat b{display:block;font-family:'Noto Serif Display',serif;font-size:3rem;color:var(--forest);line-height:1;font-weight:400}
.stat span{font-size:.68rem;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);font-weight:600}
/* providers */
.prov{display:grid;grid-template-columns:1fr 1.2fr;gap:0;overflow:hidden;background:#fff;border-radius:var(--r);border:1px solid var(--rule)}
.prov img{width:100%;height:100%;object-fit:cover;min-height:360px;max-height:520px}
.prov .pbody{padding:36px}
.prov .creds{list-style:none;margin:14px 0 20px;display:flex;flex-wrap:wrap;gap:8px}
.prov .creds li{font-size:.74rem;background:var(--lav-100);color:var(--forest);padding:6px 12px;border-radius:30px}
.provcard{text-align:center}
.provcard img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:var(--r);margin-bottom:18px}
.provcard h3{font-size:1.4rem}
.provcard .role{font-size:.68rem;letter-spacing:.22em;text-transform:uppercase;color:var(--muted);font-weight:600;display:block;margin-bottom:8px}
/* reviews */
.rev{background:#fff;border:1px solid var(--rule);border-radius:var(--r);padding:34px 30px 28px;position:relative;text-align:center}
.rev::before{content:"\201C";font-family:'Noto Serif Display',serif;font-size:4rem;line-height:1;color:var(--lav);display:block;margin-bottom:-10px}
.rev .stars{color:var(--gold);letter-spacing:2px;margin-bottom:8px}
.rev p{font-size:1rem;color:var(--ink);line-height:1.7}
.rev .who{font-size:.68rem;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);font-weight:600}
.tint-teal .rev{border-color:transparent}
/* faq */
.faq{border-top:1px solid var(--rule)}
.faq details{border-bottom:1px solid var(--rule);padding:20px 0}
.faq summary{cursor:pointer;font-family:'Poppins',sans-serif;font-size:1.05rem;font-weight:600;color:var(--forest);list-style:none;display:flex;justify-content:space-between;gap:16px}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";color:var(--forest-500);font-size:1.5rem;line-height:1}
.faq details[open] summary::after{content:"\2013"}
.faq details p{margin-top:10px;color:var(--ink-soft)}
/* band */
.band{display:grid;grid-template-columns:1.2fr .8fr;gap:48px;align-items:center}
/* consult form */
.zf{max-width:760px}
.zf-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px 18px}
.zf-full{grid-column:1/-1}
.zf-field label{display:block;font-size:.68rem;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:var(--forest);margin-bottom:6px}
.zf-field label span{color:#b0163f}
.zf-field input,.zf-field select,.zf-field textarea{width:100%;font:inherit;font-size:1rem;padding:14px 16px;border:1.5px solid var(--rule);border-radius:12px;background:#fff;color:var(--ink);-webkit-appearance:none;appearance:none}
.zf-field input:focus,.zf-field select:focus,.zf-field textarea:focus{outline:none;border-color:var(--forest-500)}
.zf-field textarea{min-height:110px;resize:vertical}
.zf-hp{position:absolute!important;left:-9999px!important;width:1px;height:1px;opacity:0}
.zf-actions{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin-top:18px}
.zf-err{color:#b0163f;font-weight:600;font-size:.95rem}
.zf-done{border:1.5px solid var(--forest-500);background:#fff;padding:28px 30px;border-radius:var(--r);max-width:760px}
.zf-fine{font-size:.84rem;color:var(--muted);margin-top:14px}
/* article / prose */
.prose{max-width:760px}
.prose h2{margin:44px 0 14px;font-size:1.7rem}.prose h3{margin:30px 0 10px}.prose h4{margin:22px 0 8px}
.prose p,.prose li{font-size:1.05rem;color:var(--ink);line-height:1.8}
.prose ul,.prose ol{margin:0 0 1.2em 1.4em}
.prose img{border-radius:14px;margin:26px 0}
.prose a{text-decoration:underline;text-underline-offset:3px}
.prose blockquote{border-left:4px solid var(--lav);padding:8px 20px;margin:24px 0;color:var(--ink-soft);font-style:italic}
.prose table{width:100%;border-collapse:collapse;margin:20px 0;font-size:.98rem}
.prose th,.prose td{border:1px solid var(--rule);padding:10px 12px;text-align:left}
.prose th{background:var(--grey)}
.post-hero{padding:56px 0 30px}
.post-hero h1{text-transform:none;letter-spacing:0;font-size:clamp(2rem,4vw,3.2rem)}
.post-meta{font-size:.68rem;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);margin-bottom:14px;font-weight:600}
.post-fig img{width:100%;max-height:520px;object-fit:cover;border-radius:var(--r)}
.post-wrap{display:grid;grid-template-columns:1fr 320px;gap:48px;align-items:start}
.side{position:sticky;top:104px}
.side .card{margin-bottom:18px}
.side .card h3{font-size:1.2rem}
.side .card .btn{width:100%;margin-top:8px}
.side .card ul{list-style:none}
.side .card li{padding:6px 0;border-bottom:1px dashed var(--rule);font-size:.95rem}
.related{margin-top:56px}
/* post cards */
.post-card{background:#fff;border:1px solid var(--rule);border-radius:var(--r);overflow:hidden;display:flex;flex-direction:column;transition:.25s}
.post-card:hover{transform:translateY(-3px);box-shadow:var(--shadow)}
.post-card img{width:100%;aspect-ratio:16/10;object-fit:cover}
.post-card .pc-body{padding:22px 24px 24px;display:flex;flex-direction:column;flex:1}
.post-card .pc-cat{font-size:.64rem;letter-spacing:.22em;text-transform:uppercase;color:var(--forest-500);font-weight:600;margin-bottom:8px}
.post-card h3{font-size:1.2rem;margin-bottom:8px;line-height:1.3}
.post-card p{font-size:.92rem;color:var(--ink-soft);flex:1}
.post-card .more{font-size:.68rem;letter-spacing:.2em;text-transform:uppercase;font-weight:600}
.cat-nav{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 30px;justify-content:center}
.cat-nav a{font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;padding:10px 18px;border-radius:30px;border:1.5px solid var(--rule);background:#fff;color:var(--ink-soft);font-weight:600}
.cat-nav a:hover,.cat-nav a.on{border-color:var(--forest);color:var(--forest);background:var(--lav-100)}
/* embedded legacy widgets (contact, telehealth, tools) */
.embed{padding:32px 0 60px}
.embed .wrap>*{margin-left:auto;margin-right:auto}
/* prose accordions (post-care etc.) */
.prose details{border:1px solid var(--rule);border-radius:12px;padding:14px 18px;margin:12px 0;background:#fff}
.prose details summary{cursor:pointer;font-family:'Poppins',sans-serif;font-size:1.02rem;font-weight:600;color:var(--forest);list-style:none;display:flex;justify-content:space-between;gap:16px}
.prose details summary::-webkit-details-marker{display:none}
.prose details summary::after{content:"+";color:var(--forest-500);font-size:1.5rem;line-height:1}
.prose details[open] summary::after{content:"\2013"}
.prose details>*:not(summary){margin-top:10px}
.loc.compact{grid-template-columns:1fr}
.loc.compact .map{display:none}
.filter{display:flex;gap:10px;align-items:center;margin:0 0 22px}
.filter input{flex:1;font:inherit;font-size:1rem;padding:14px 18px;border:1.5px solid var(--rule);border-radius:30px;background:#fff}
.filter input:focus{outline:none;border-color:var(--forest-500)}
.hidden{display:none!important}
/* offer panel */
.offer{background:var(--lav-100);border-radius:var(--r);padding:44px;display:grid;grid-template-columns:1.1fr .9fr;gap:36px;align-items:center}
.offer h2{font-size:clamp(1.8rem,3vw,2.5rem)}
.offer .big{font-family:'Noto Serif Display',serif;font-size:clamp(3rem,6vw,5.5rem);line-height:1;color:var(--forest);text-transform:uppercase}
/* your-location strip (home) */
.yourloc{background:var(--forest);color:#fff;padding:22px 0}
.yourloc .wrap{display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap}
.yourloc h3{color:#fff;font-size:1.35rem;margin:0}
.yourloc .meta{display:flex;gap:26px;flex-wrap:wrap;font-size:.92rem;color:rgba(255,255,255,.85)}
.yourloc .meta b{display:block;font-size:.64rem;letter-spacing:.22em;text-transform:uppercase;color:#DDE0F5;font-weight:600}
.yourloc a{color:#fff}
.yourloc .actions .btn{padding:12px 22px;font-size:.68rem}
/* partner / technology logos */
.logos{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:22px 44px}
.logos img{height:34px;width:auto;opacity:.82;filter:grayscale(1) contrast(1.05);transition:.25s}
.logos img:hover{opacity:1;filter:none}
.logos img.tall{height:56px}
.badges{display:flex;flex-wrap:wrap;justify-content:center;gap:18px;margin-top:34px}
.badge{display:flex;align-items:center;gap:12px;background:#fff;border:1px solid var(--rule);border-radius:60px;padding:8px 18px 8px 8px}
.badge img{height:44px;width:auto}
.badge b{display:block;font-size:.86rem;color:var(--forest)}
.badge small{font-size:.72rem;color:var(--muted)}
.shopband{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center;background:var(--lav-100);border-radius:var(--r);padding:44px}
.shopband .products{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.shopband .products img{width:100%;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:14px;padding:10px}
/* footer */
footer{background:var(--forest);color:rgba(255,255,255,.82);padding:72px 0 28px;margin-top:0}
.foot-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1fr) minmax(0,1.35fr) minmax(0,1.6fr);gap:36px}
footer h4{color:#fff;font-family:'Poppins',sans-serif;font-size:.66rem;letter-spacing:.24em;text-transform:uppercase;margin-bottom:16px}
footer ul{list-style:none}footer li{margin:7px 0;font-size:.92rem}
footer a{color:rgba(255,255,255,.82)}footer a:hover{color:#fff}
footer img{height:54px;width:auto;margin-bottom:14px;filter:brightness(0) invert(1)}
.newsletter{display:flex;gap:8px;margin:10px 0 8px;min-width:0}
.newsletter input{flex:1 1 0;width:0;font:inherit;font-size:.95rem;padding:13px 16px;border:1.5px solid rgba(255,255,255,.35);border-radius:30px;background:rgba(255,255,255,.06);color:#fff;min-width:0}
.newsletter input::placeholder{color:rgba(255,255,255,.5)}
.newsletter input:focus{outline:none;border-color:#fff}
.newsletter .btn{background:var(--lav);border-color:var(--lav);color:var(--forest);padding:13px 20px;font-size:.66rem}
.newsletter .btn:hover{background:#fff;border-color:#fff}
.foot-brand{grid-column:1/-1;display:flex;gap:28px;align-items:flex-start;flex-wrap:wrap;padding-bottom:36px;border-bottom:1px solid rgba(255,255,255,.14);margin-bottom:36px}
.foot-brand p{max-width:540px;font-size:.95rem}
.foot-bottom{border-top:1px solid rgba(255,255,255,.14);margin-top:40px;padding-top:22px;font-size:.78rem;color:rgba(255,255,255,.6);display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px}
.foot-bottom a{color:rgba(255,255,255,.7);margin-right:14px}
/* sticky mobile bar */
.mbar{display:none;position:fixed;bottom:0;left:0;right:0;z-index:80;background:#fff;border-top:1px solid var(--rule);padding:10px 12px;gap:10px}
.mbar a{flex:1;text-align:center;padding:14px 6px;border-radius:30px;font-size:.72rem;letter-spacing:.1em;text-transform:uppercase;font-weight:600}
.mbar-call{border:1.5px solid var(--forest);color:var(--forest)}.mbar-book{background:var(--forest);color:#fff}
/* reveal */
.reveal{opacity:0;transform:translateY(24px);transition:opacity .7s ease,transform .7s ease}
.reveal.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.reveal{opacity:1;transform:none;transition:none}}
/* responsive */
@media (max-width:1180px){.g6{grid-template-columns:repeat(3,minmax(0,1fr))}.drop.mega{grid-template-columns:repeat(3,minmax(0,1fr))}.foot-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.nav ul a{padding:12px 8px;letter-spacing:.1em;font-size:.68rem}}
@media (max-width:1024px){.shopband{grid-template-columns:1fr}.g4{grid-template-columns:repeat(2,minmax(0,1fr))}.foot-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}.post-wrap{grid-template-columns:1fr}.side{position:static}.offer{grid-template-columns:1fr}}
@media (max-width:1040px){
  .nav ul{display:none;position:absolute;top:100%;left:0;right:0;background:#fff;flex-direction:column;align-items:stretch;padding:12px 16px 20px;border-bottom:1px solid var(--rule);gap:2px;max-height:calc(100vh - 84px);overflow:auto}
  .nav ul.open{display:flex}
  .nav ul a{padding:12px 6px;border-bottom:1px solid var(--rule);font-size:.72rem;letter-spacing:.14em;display:flex;align-items:center;justify-content:space-between}
  .nav ul li:hover>.drop,.nav ul li:hover>.drop.mega{display:none}
  .nav ul li.open>.drop,.nav ul li.open>.drop.mega{display:block;position:static;transform:none;min-width:0;box-shadow:none;border:0;padding:6px 0 10px 14px}
  .nav ul li.open>a>.car{transform:rotate(225deg);margin-bottom:0}.nav ul li:hover>a>.car{transform:rotate(45deg);margin-bottom:3px}
  .menu-toggle{display:block}
}
@media (max-width:900px){
  section{padding:56px 0}
  .g2,.g3{grid-template-columns:1fr}.loc,.prov,.band{grid-template-columns:1fr}.loc .map{min-height:220px}
  .nav{height:72px}.nav .logo img{height:42px}
  .nav ul{max-height:calc(100vh - 72px)}
  .nav .btn{display:none}
  .locpick>button{padding:11px 14px}
  .hero{min-height:72vh}
  .zf-grid{grid-template-columns:1fr}
  .mbar{display:flex}body{padding-bottom:66px}.promo-more{display:none}
  .foot-bottom{flex-direction:column}
  .trust .wrap{justify-content:flex-start}
  .loctile{min-height:320px;padding:26px}
  .yourloc .wrap{flex-direction:column;align-items:flex-start}.logos img{height:26px}.logos img.tall{height:44px}.shopband{padding:26px}
}
@media (max-width:560px){.locpick>button span{display:none}.g6{grid-template-columns:repeat(2,minmax(0,1fr))}.g4{grid-template-columns:1fr}.hero-chips{display:none}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}.foot-grid{grid-template-columns:minmax(0,1fr)}.offer{padding:28px}.arch span{font-size:.58rem;padding:8px 12px}}
"""

# ------------------------------------------------------------------ video blocks (shared by the main site and both office builds via v2_merge)
# Manufacturer (Galderma) videos embedded on treatment pages: never shown as "Our newest video" on the home page
VIMEO_NOT_LATEST = ["1232974406", "1232975341", "1232975343", "1232975340"]
VIMEO_USER = "221277662"   # Robin Arora, MD — Serene Med Spa on Vimeo
FEATURED_VIDEO = {"id": "1228988348", "through": "2026-10-31",
                  "eyebrow": "As seen on WSAZ Studio 3", "title": "Watch Dr. Arora&rsquo;s live Ultherapy demo",
                  "lede": "Dr. Robin Arora demonstrated Ultherapy PRIME live on WSAZ&rsquo;s Studio 3 on September 18, 2026 &mdash; see what a treatment looks like, how the ultrasound imaging guides each pass, and why there&rsquo;s no downtime.",
                  "offer_h": "Studio 3 special: 20% off Ultherapy",
                  "offer_p": "The first 20 clients who book Ultherapy after the segment save <strong>20%</strong> on any Ultherapy PRIME treatment at either Serene office &mdash; Hudson or Barboursville. Use code <strong>STUDIO3</strong> when you book online, or mention &ldquo;Studio 3&rdquo; when you call. Offer ends <strong>October 31, 2026</strong>; can&rsquo;t be combined with other discounts."}
VIDEO_CSS = ('.vid-wrap{position:relative;padding-top:56.25%;border-radius:18px;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.12);margin:0 auto 28px;max-width:960px;background:#000}'
             '.vid-wrap iframe{position:absolute;inset:0;width:100%;height:100%;border:0}'
             '.vid-offer{max-width:760px;margin:0 auto;text-align:center}.vid-offer .btn{margin:6px 4px 0}'
             '#studio3 .section-head,.vid-latest .section-head{text-align:center;margin-left:auto;margin-right:auto}#studio3 .section-head p,.vid-latest .section-head p{margin-left:auto;margin-right:auto}#studio3 .section-head h2,.vid-latest .section-head h2{margin-left:auto;margin-right:auto}'
             '.vid-latest .vid-meta{max-width:760px;margin:0 auto;text-align:center}.vid-latest .vid-meta h3{margin:0 0 8px}.vid-latest .vid-meta p{color:var(--ink-soft)}')

def _vimeo_iframe(vid, title):
    return (f'<div class="vid-wrap reveal"><iframe src="https://player.vimeo.com/video/{vid}?dnt=1&amp;title=0&amp;byline=0&amp;portrait=0" title="{title}" '
            f'loading="lazy" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe></div>')

def featured_video_section(book_href="/#book", book_attrs=' data-loc-book', pricing_href="/barboursville/ultherapy/#pricing", pricing_label="See Ultherapy pricing"):
    """Top-of-home block (WSAZ Studio 3 demo + October offer). Empty string after FEATURED_VIDEO['through']."""
    import datetime as _d
    F = FEATURED_VIDEO
    if _d.date.today() > _d.date.fromisoformat(F["through"]): return ""
    return (f'<section id="studio3" class="tint-sand"><div class="wrap"><div class="section-head reveal"><span class="eyebrow">{F["eyebrow"]}</span><h2>{F["title"]}</h2>'
            f'<p style="max-width:720px;margin:10px auto 0">{F["lede"]}</p></div>'
            + _vimeo_iframe(F["id"], "Ultherapy live demo on WSAZ Studio 3 with Dr. Robin Arora") +
            f'<div class="card reveal vid-offer"><div class="ico">&#10022;</div><h3>{F["offer_h"]}</h3><p>{F["offer_p"]}</p>'
            f'<p><a class="btn" href="{book_href}"{book_attrs}>Book a Consultation</a> <a class="btn btn-outline" href="{pricing_href}">{pricing_label}</a></p></div>'
            f'<style>{VIDEO_CSS}</style></div></section>\n')

EVOLVEX_VIDEO = {"id": "1233802650", "aired": "2026-10-07", "upload": "2026-10-07T13:29:41-04:00", "duration": "PT2M50S",
                 "thumb": "https://i.vimeocdn.com/video/2209598942-dafe73dba86e2fc96168df259f5550126eb356274119792f514578bfbde56aad-d_1280",
                 "title": "EvolveX Body Contouring on WSAZ Studio 3 — Serene Med Spa (Oct 7, 2026)"}

def evolvex_video_ld(page_url):
    V = EVOLVEX_VIDEO
    return {"@context": "https://schema.org", "@type": "VideoObject", "name": V["title"],
            "description": "Stephanie Welker, FNP-BC explains InMode EvolveX body contouring while Cami, an esthetician at Serene Med Spa, is treated live on WSAZ's Studio 3 (aired October 7, 2026).",
            "thumbnailUrl": [V["thumb"]], "uploadDate": V["upload"], "duration": V["duration"],
            "embedUrl": "https://player.vimeo.com/video/" + V["id"], "contentUrl": "https://vimeo.com/" + V["id"], "url": page_url,
            "publisher": {"@type": "Organization", "name": "Serene Med Spa", "url": SITE_URL}}

def evolvex_video_section(loc=None, prefix=""):
    """Home-page block right after the Ultherapy demo: WSAZ Studio 3 EvolveX segment (Oct 7, 2026). loc = None (main site) | 'hudson' | 'barboursville'."""
    V = EVOLVEX_VIDEO
    hud = ('<li><strong>Hudson</strong><span>$250 a session &middot; series of 6 for $1,350</span></li>', '/hudson/evolve-x/', HUDSON["book"])
    bv = ('<li><strong>Barboursville</strong><span>$149 a session &middot; series of 6 for $799</span></li>', '/barboursville/evolve-x/', BARB["book"])
    offices = {"hudson": [hud], "barboursville": [bv]}.get(loc, [hud, bv])
    rows = "".join(o[0] for o in offices)
    if loc:
        btns = (f'<a class="btn" href="{offices[0][2]}" target="_blank" rel="noopener">Book a Consultation</a> '
                f'<a class="btn btn-outline" href="{prefix}/evolve-x/">About EvolveX</a>')
    else:
        btns = (f'<a class="btn" href="/hudson/evolve-x/">EvolveX &middot; Hudson</a> <a class="btn" href="/barboursville/evolve-x/">EvolveX &middot; Barboursville</a> '
                f'<a class="btn btn-outline" href="/#book" data-loc-book>Book a Consultation</a>')
    ld = json.dumps(evolvex_video_ld(SITE_URL + (prefix or "") + "/"), ensure_ascii=False)
    return (f'<section id="evolvex-video" class="vid-latest"><div class="wrap"><div class="section-head reveal"><span class="eyebrow">As seen on WSAZ Studio 3</span>'
            f'<h2>EvolveX body contouring, live on TV</h2>'
            f'<p style="max-width:720px;margin:10px auto 0">On WSAZ&rsquo;s Studio 3 on October 7, 2026, Stephanie Welker, FNP-BC explained InMode EvolveX while Cami, our esthetician, was treated live on air. '
            f'Hands-free radiofrequency heat works on skin and stubborn fat while muscle stimulation tones the muscle underneath &mdash; most often on the abdomen, but also the arms, thighs and buttocks.</p></div>'
            + _vimeo_iframe(V["id"], "EvolveX body contouring demo on WSAZ Studio 3 with Serene Med Spa") +
            f'<div class="card reveal vid-offer"><div class="ico">&#10022;</div><h3>EvolveX at Serene</h3>'
            f'<ul class="deal-list" style="list-style:none;padding:0;margin:0 0 14px;display:grid;gap:8px">{rows}</ul>'
            f'<p style="font-size:.9rem;color:var(--ink-soft)">Complimentary consultation. Most people do a series of about six sessions; results build over the series and vary from person to person.</p>'
            f'<p>{btns}</p></div>'
            f'<style>{VIDEO_CSS}#evolvex-video .section-head{{text-align:center;margin-left:auto;margin-right:auto}}#evolvex-video .section-head h2,#evolvex-video .section-head p{{margin-left:auto;margin-right:auto}}'
            f'#evolvex-video .deal-list li{{display:grid;gap:2px}}#evolvex-video .deal-list span{{font-size:.92rem;color:var(--ink-soft)}}</style>'
            f'<script type="application/ld+json">{ld}</script></div></section>\n')

# ------------------------------------------------------------------ "Watch Serene" video carousel (Tesla-style cards; Oct 16, 2026)
# Curated TV segments, newest first. Newer public uploads on Serene's Vimeo are prepended client-side (skip list below).
# links: per site -> [(label, href, primary?)]; href is absolute-path on serenemedspas.com
VIDEO_CARDS = [
    {"id": "1247335324", "date": "2026-11-11", "upload": "2026-11-16T12:25:19-05:00", "kicker": "WSAZ Studio 3 &middot; Nov 11, 2026",
     "thumb": "2227075254-89b652f27a08abe36dd45607a5624809071383baa65cf32cf495df8253439726",
     "title": "Morpheus8, live on TV",
     "line": "Stephanie Welker, FNP-BC shows how Morpheus8 (microneedling with heat) treats sun damage, fine lines and loose skin, with Michelle treated live on air.",
     "links": {None: [("Morpheus8 &middot; Barboursville", "/barboursville/morpheus8/", True), ("Morpheus8 &middot; Hudson", "/hudson/morpheus8/", False)],
               "barboursville": [("About Morpheus8", "/barboursville/morpheus8/", True)],
               "hudson": [("About Morpheus8", "/hudson/morpheus8/", True)]}},
    {"id": "1236722003", "date": "2026-10-15", "upload": "2026-10-16T21:07:06-04:00", "kicker": "WSAZ Studio 3 &middot; Oct 15, 2026",
     "thumb": "2213306362-28c50eb179f0d08371f7a48bc85b18bdc25b76b563838191e0d5520b0483ba07",
     "title": "Alma Hybrid laser, live on TV",
     "line": "Dr. Robin Arora and Stephanie Welker, NP demonstrate the two-wavelength Alma Hybrid laser: CO&#8322; plus 1570&nbsp;nm in one treatment.",
     "links": {None: [("Alma Hybrid &middot; Barboursville", "/barboursville/alma-hybrid/", True), ("CO&#8322; laser &middot; Hudson", "/hudson/deka-co2-laser/", False)],
               "barboursville": [("About Alma Hybrid", "/barboursville/alma-hybrid/", True)],
               "hudson": [("CO&#8322; laser in Hudson", "/hudson/deka-co2-laser/", True)]}},
    {"id": "1233802650", "date": "2026-10-07", "upload": "2026-10-07T13:29:41-04:00", "kicker": "WSAZ Studio 3 &middot; Oct 7, 2026",
     "thumb": "2209598942-dafe73dba86e2fc96168df259f5550126eb356274119792f514578bfbde56aad",
     "title": "EvolveX body contouring, live on TV",
     "line": "Stephanie Welker, FNP-BC explains InMode EvolveX while Cami, our esthetician, is treated live on air.",
     "links": {None: [("EvolveX &middot; Hudson", "/hudson/evolve-x/", True), ("EvolveX &middot; Barboursville", "/barboursville/evolve-x/", False)],
               "barboursville": [("About EvolveX", "/barboursville/evolve-x/", True)],
               "hudson": [("About EvolveX", "/hudson/evolve-x/", True)]}},
    {"id": "1228988348", "date": "2026-09-18", "upload": "2026-09-21T18:27:07-04:00", "kicker": "WSAZ Studio 3 &middot; Sept 18, 2026",
     "thumb": "2203534769-9df18cf4bcf6ef3f14c3a1ce6c37a5fdaa4957b5937dff689e47836bf0f9886f",
     "title": "Dr. Arora&rsquo;s live Ultherapy demo",
     "line": "See how real-time ultrasound imaging guides each pass of an Ultherapy PRIME treatment, with no downtime.",
     "note": "Studio 3 special: 20% off Ultherapy with code STUDIO3 (first 20 clients), through Oct 31, 2026.", "note_through": "2026-10-31",
     "links": {None: [("Ultherapy &middot; Hudson", "/hudson/ultherapy/", True), ("Ultherapy &middot; Barboursville", "/barboursville/ultherapy/", False)],
               "barboursville": [("Ultherapy pricing", "/barboursville/ultherapy/#pricing", True)],
               "hudson": [("Ultherapy pricing", "/hudson/ultherapy/#pricing", True)]}},
]
# Newest segment leads the slider and stays first until the next one airs; older ones move down (Robin, Nov 16 2026 - replaces the Oct 17 Ultherapy pin).
# A card with "pin": True would still lead.
VIDEO_CARDS = [c for c in VIDEO_CARDS if c.get("pin")] + sorted([c for c in VIDEO_CARDS if not c.get("pin")], key=lambda c: c["date"], reverse=True)

CAROUSEL_CSS = (
 '#watch-serene{overflow:hidden}#watch-serene .section-head{text-align:center;margin-left:auto;margin-right:auto}'
 '#watch-serene .section-head h2,#watch-serene .section-head p{margin-left:auto;margin-right:auto}'
 '.wsc-track{display:flex;gap:18px;overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;scrollbar-width:none;'
 'padding:4px max(16px,calc((100vw - 1100px)/2)) 8px;scroll-padding:0 max(16px,calc((100vw - 1100px)/2))}'
 '.wsc-track::-webkit-scrollbar{display:none}'
 '.wsc-card{flex:0 0 min(86vw,900px);scroll-snap-align:start;position:relative;border-radius:18px;overflow:hidden;background:#0b1413;color:#fff;'
 'aspect-ratio:16/9;box-shadow:0 18px 50px rgba(0,0,0,.14)}'
 '@media (max-width:640px){.wsc-card{aspect-ratio:4/5}}'
 '.wsc-card img.wsc-thumb{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}'
 '.wsc-card .wsc-shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 35%,rgba(0,0,0,.78) 100%)}'
 '.wsc-play{position:absolute;left:50%;top:42%;transform:translate(-50%,-50%);width:76px;height:76px;border-radius:50%;border:0;cursor:pointer;'
 'background:rgba(255,255,255,.92);box-shadow:0 8px 24px rgba(0,0,0,.25);display:grid;place-items:center}'
 '.wsc-play:hover{background:#fff}.wsc-play svg{width:28px;height:28px;margin-left:4px;fill:#10322f}'
 '.wsc-body{position:absolute;left:0;right:0;bottom:0;padding:22px 26px 24px}'
 '.wsc-kicker{font-size:.72rem;letter-spacing:.18em;text-transform:uppercase;opacity:.85;margin:0 0 6px}'
 '.wsc-body h3{color:#fff;margin:0 0 6px;font-size:clamp(1.25rem,2.4vw,1.9rem)}'
 '.wsc-body p{color:rgba(255,255,255,.88);margin:0 0 12px;max-width:640px;font-size:.95rem}'
 '.wsc-note{display:inline-block;background:rgba(255,255,255,.14);border-radius:6px;padding:6px 10px;font-size:.85rem;margin:0 0 12px}'
 '.wsc-btns{display:flex;flex-wrap:wrap;gap:10px}.wsc-btns a{display:inline-block;padding:10px 18px;border-radius:6px;font-size:.88rem;font-weight:600;text-decoration:none}'
 '.wsc-btns a.p{background:#fff;color:#10322f}.wsc-btns a.s{background:rgba(255,255,255,.16);color:#fff;border:1px solid rgba(255,255,255,.4)}'
 '.wsc-card.playing .wsc-shade,.wsc-card.playing .wsc-body,.wsc-card.playing .wsc-play,.wsc-card.playing img.wsc-thumb{display:none}'
 '.wsc-card iframe{position:absolute;inset:0;width:100%;height:100%;border:0}'
 '@media (max-width:640px){.wsc-body{padding:18px}.wsc-body p{font-size:.9rem}}'
 '.wsc-nav{display:flex;align-items:center;justify-content:center;gap:14px;margin-top:16px}'
 '.wsc-arrow{width:42px;height:42px;border-radius:50%;border:1px solid var(--rule);background:#fff;cursor:pointer;font-size:1.1rem;line-height:1;color:var(--ink)}'
 '.wsc-arrow:disabled{opacity:.35;cursor:default}'
 '.wsc-dots{display:flex;gap:8px;align-items:center}.wsc-dots button{position:relative;overflow:hidden;width:10px;height:6px;border-radius:3px;border:0;padding:0;background:var(--rule);cursor:pointer;transition:width .35s ease}'
 '.wsc-dots button.on{width:52px}.wsc-dots button i{position:absolute;left:0;top:0;bottom:0;width:0;background:var(--forest);border-radius:inherit}'
 '.wsc-dots.static button.on i{width:100%}'
)

def _wsc_card(c, loc, extra_cls=""):
    import datetime as _d
    btns = "".join(f'<a class="{"p" if prim else "s"}" href="{href}">{label}</a>' for label, href, prim in c["links"].get(loc, c["links"][None]))
    note = ""
    if c.get("note") and _d.date.today().isoformat() <= c.get("note_through", "9999"):
        note = f'<div class="wsc-note" data-through="{c["note_through"]}">{c["note"]}</div>'
    return (f'<article class="wsc-card{extra_cls}" data-vid="{c["id"]}">'
            f'<img class="wsc-thumb" src="https://i.vimeocdn.com/video/{c["thumb"]}-d_1280x720" alt="{c["title"]}" loading="lazy" width="1280" height="720">'
            f'<div class="wsc-shade"></div>'
            f'<button class="wsc-play" type="button" aria-label="Play video: {c["title"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></button>'
            f'<div class="wsc-body"><p class="wsc-kicker">{c["kicker"]}</p><h3>{c["title"]}</h3><p>{c["line"]}</p>{note}<div class="wsc-btns">{btns}</div></div></article>')

def video_carousel_ld(page_url):
    return [{"@context": "https://schema.org", "@type": "VideoObject", "name": re.sub(r"&[a-z#0-9]+;", "'", c["title"]).replace("'", "’"),
             "description": re.sub(r"&[a-z#0-9]+;", " ", c["line"]), "thumbnailUrl": ["https://i.vimeocdn.com/video/%s-d_1280x720" % c["thumb"]],
             "uploadDate": c.get("upload") or (c["date"] + "T12:00:00-04:00"),  # full ISO 8601 with timezone (Search Console, Oct 17 2026)
             "embedUrl": "https://player.vimeo.com/video/" + c["id"], "contentUrl": "https://vimeo.com/" + c["id"], "url": page_url,
             "publisher": {"@type": "Organization", "name": "Serene Med Spa", "url": SITE_URL}} for c in VIDEO_CARDS]

CAROUSEL_AUTO_MS = 10000   # auto-advance every 10 s (timer bar fills in the active dot), looping back to the first card (Oct 16, 2026); 0 = off

def video_carousel_section(loc=None, prefix="", sec_id="watch-serene", with_ld=True):
    """Tesla-style card slider of Serene's TV segments. loc = None (main site) | 'hudson' | 'barboursville'."""
    cards = "".join(_wsc_card(c, loc) for c in VIDEO_CARDS)
    skip = VIMEO_NOT_LATEST + [c["id"] for c in VIDEO_CARDS]
    ld = ('<script type="application/ld+json">' + json.dumps(video_carousel_ld(SITE_URL + (prefix or "") + "/"), ensure_ascii=False) + '</script>') if with_ld else ""
    js = ("<script>(function(){var S=document.getElementById('" + sec_id + "');if(!S)return;var T=S.querySelector('.wsc-track'),D=S.querySelector('.wsc-dots'),"
          "P=S.querySelector('.wsc-prev'),N=S.querySelector('.wsc-next');var today=new Date().toISOString().slice(0,10);"
          "S.querySelectorAll('.wsc-note[data-through]').forEach(function(n){if(today>n.dataset.through)n.remove();});"
          "function cards(){return Array.prototype.slice.call(T.querySelectorAll('.wsc-card'));}"
          "function play(c){if(c.classList.contains('playing'))return;cards().forEach(function(o){if(o!==c&&o.classList.contains('playing')){o.classList.remove('playing');var f=o.querySelector('iframe');if(f)f.remove();}});"
          "var f=document.createElement('iframe');f.src='https://player.vimeo.com/video/'+c.dataset.vid+'?autoplay=1&dnt=1&title=0&byline=0&portrait=0';"
          "f.allow='autoplay; fullscreen; picture-in-picture';f.allowFullscreen=true;f.title=(c.querySelector('h3')||{}).textContent||'Video';c.appendChild(f);c.classList.add('playing');}"
          "function wire(c){var b=c.querySelector('.wsc-play');if(b)b.addEventListener('click',function(){play(c);});}"
          "function idx(){var cs=cards(),x=T.scrollLeft,best=0,bd=1e9;cs.forEach(function(c,i){var d=Math.abs(c.offsetLeft-T.offsetLeft-x-parseFloat(getComputedStyle(T).paddingLeft)+0);if(d<bd){bd=d;best=i;}});return best;}"
          "function dots(){var cs=cards();D.innerHTML='';cs.forEach(function(c,i){var b=document.createElement('button');b.type='button';b.setAttribute('aria-label','Go to video '+(i+1));b.appendChild(document.createElement('i'));"
          "b.addEventListener('click',function(){go(i);el=0;});D.appendChild(b);});upd();}"
          "function go(i){var cs=cards();i=Math.max(0,Math.min(cs.length-1,i));T.scrollTo({left:cs[i].offsetLeft-cs[0].offsetLeft,behavior:'smooth'});}"
          "function upd(){var i=idx(),cs=cards();Array.prototype.forEach.call(D.children,function(b,j){b.classList.toggle('on',j===i);});}"
          "function step(d){var n=cards().length,i=idx()+d;go(i<0?n-1:(i>=n?0:i));el=0;}"
          "P.addEventListener('click',function(){step(-1);});N.addEventListener('click',function(){step(1);});"
          "var t;T.addEventListener('scroll',function(){clearTimeout(t);t=setTimeout(upd,80);},{passive:true});"
          "cards().forEach(wire);dots();"
          "var AUTO=" + str(CAROUSEL_AUTO_MS) + ",el=0,prev=0,hov=false,vis=true,touch=0;"
          "var rm=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;"
          "S.addEventListener('mouseenter',function(){hov=true;});S.addEventListener('mouseleave',function(){hov=false;});"
          "S.addEventListener('focusin',function(){hov=true;});S.addEventListener('focusout',function(){hov=false;});"
          "T.addEventListener('touchstart',function(){touch=Date.now()+8000;el=0;},{passive:true});"
          "if('IntersectionObserver' in window){new IntersectionObserver(function(e){vis=e[0].isIntersecting;},{threshold:.4}).observe(T);}"
          "if(rm||!(AUTO>0)){D.classList.add('static');}else{"
          "var loop=function(now){var dt=prev?Math.min(now-prev,100):0;prev=now;"
          "if(T.querySelector('.wsc-card.playing')){el=0;}else if(!(hov||!vis||document.hidden||Date.now()<touch)){el+=dt;}"
          "if(el>=AUTO){el=0;step(1);}"
          "Array.prototype.forEach.call(D.children,function(btn){var f=btn.firstChild;if(f)f.style.width=btn.classList.contains('on')?(el/AUTO*100)+'%':'0';});"
          "requestAnimationFrame(loop);};requestAnimationFrame(loop);}"
          "var skip=" + json.dumps(skip) + ";"
          "fetch('https://vimeo.com/api/v2/user" + VIMEO_USER + "/videos.json').then(function(r){return r.json();}).then(function(a){"
          "var fresh=(a||[]).filter(function(v){return skip.indexOf(String(v.id))<0&&v.upload_date>'" + max(c["date"] for c in VIDEO_CARDS) + "';}).slice(0,3).reverse();var npin=" + str(sum(1 for c in VIDEO_CARDS if c.get("pin"))) + ";"
          "fresh.forEach(function(v){var el=document.createElement('article');el.className='wsc-card';el.dataset.vid=v.id;"
          "var esc=function(s){return String(s||'').replace(/[&<>\"]/g,function(ch){return {'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[ch];});};"
          "el.innerHTML='<img class=\"wsc-thumb\" src=\"'+esc(v.thumbnail_large)+'\" alt=\"'+esc(v.title)+'\" loading=\"lazy\"><div class=\"wsc-shade\"></div>'+"
          "'<button class=\"wsc-play\" type=\"button\" aria-label=\"Play video\"><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M8 5v14l11-7z\"/></svg></button>'+"
          "'<div class=\"wsc-body\"><p class=\"wsc-kicker\">New from Serene</p><h3>'+esc(v.title)+'</h3><p>'+esc((v.description||'').split(String.fromCharCode(10))[0].slice(0,160))+'</p></div>';"
          "T.insertBefore(el,cards()[npin]||null);wire(el);});if(fresh.length){dots();T.scrollLeft=0;}}).catch(function(){});"
          "})();</script>")
    legacy = '<a id="studio3" aria-hidden="true"></a><a id="evolvex-video" aria-hidden="true"></a>' if sec_id == "watch-serene" else ""  # old #studio3 / #evolvex-video links still land here
    return (f'<section id="{sec_id}" class="wsc">{legacy}<div class="wrap"><div class="section-head reveal"><span class="eyebrow">As seen on WSAZ Studio 3</span>'
            f'<h2>Watch Serene</h2><p style="max-width:680px;margin:10px auto 0">Live treatment demos from our physician-led team. Swipe or use the arrows to see more.</p></div></div>'
            f'<div class="wsc-track" tabindex="0" aria-label="Serene videos">{cards}</div>'
            f'<div class="wsc-nav"><button class="wsc-arrow wsc-prev" type="button" aria-label="Previous video">&#8592;</button><div class="wsc-dots"></div>'
            f'<button class="wsc-arrow wsc-next" type="button" aria-label="Next video">&#8594;</button></div>'
            f'<style>{CAROUSEL_CSS}</style>{ld}{js}</section>\n')

PRESS_LOGO = "/img/press/wsaz-logo.svg"   # WSAZ NewsChannel 3 masthead logo (white type: needs a dark background)
def press_strip(abs_urls=False, anchors=True):
    """'As featured on WSAZ' strip shown above the TV segments on the home pages. Hidden until the logo file exists in assets/img/press/."""
    if not os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "img", "press", "wsaz-logo.svg")): return ""
    logo = (SITE_URL if abs_urls else "") + PRESS_LOGO
    w = '#watch-serene' if anchors else SITE_URL + '/#watch-serene'
    return (f'<section id="press" style="background:#0b1f3a;padding:26px 0"><div class="wrap" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:18px 34px;text-align:center">'
            f'<span style="color:#c9d3e6;text-transform:uppercase;letter-spacing:.18em;font-size:.78rem;font-weight:600">As featured on</span>'
            f'<a href="https://www.wsaz.com/" target="_blank" rel="noopener" aria-label="WSAZ NewsChannel 3"><img src="{logo}" alt="WSAZ NewsChannel 3" width="190" height="56" style="height:56px;width:auto;display:block"></a>'
            f'<span style="color:#fff;font-size:.95rem">Studio 3 segments: <a href="{w}" style="color:#fff;text-decoration:underline">Morpheus8, Alma Hybrid, EvolveX and Ultherapy live demos</a></span></div></section>\n')

_OLD_VIDEO_IDS = ("press", "studio3", "evolvex-video", "latest-video")
def strip_old_video_blocks(s):
    """Remove the pre-carousel home video blocks (press strip, Ultherapy, EvolveX, newest video) from an already-built page (Oct 16, 2026)."""
    for i in _OLD_VIDEO_IDS:
        s = re.sub(r'<section id="' + i + r'"[^>]*>.*?</section>\n?', "", s, count=1, flags=re.S)
    return s

def home_video_block(loc=None, prefix=""):
    """WSAZ press strip + 'Watch Serene' card slider, shared by the three home pages."""
    return press_strip(abs_urls=bool(loc)) + video_carousel_section(loc, prefix)

def _vimeo_latest():
    """Newest public video on the account at build time (fallback: the featured video). The page also refreshes itself client-side."""
    try:
        import urllib.request, json as _j
        with urllib.request.urlopen(f"https://vimeo.com/api/v2/user{VIMEO_USER}/videos.json", timeout=6) as r:
            _skip = set(VIMEO_NOT_LATEST) | {FEATURED_VIDEO["id"], EVOLVEX_VIDEO["id"]}
            v = [x for x in _j.loads(r.read().decode("utf-8")) if str(x["id"]) not in _skip][0]
        return {"id": str(v["id"]), "title": v.get("title", ""), "desc": (v.get("description") or "").split("\n")[0][:220]}
    except Exception:
        return None  # nothing newer than the videos already featured on the page (or Vimeo unreachable): hide the block

def latest_video_section():
    """Mid-page block that always shows the newest video on Serene's Vimeo (rendered at build, refreshed in the browser)."""
    import html as _h
    v = _vimeo_latest()
    if not v: return ""
    _skip = VIMEO_NOT_LATEST + [FEATURED_VIDEO["id"], EVOLVEX_VIDEO["id"]]
    js = ("<script>(function(){var s=document.getElementById('latest-video');if(!s)return;fetch('https://vimeo.com/api/v2/user" + VIMEO_USER + "/videos.json').then(function(r){return r.json();}).then(function(a){var skip=" + json.dumps(_skip) + ";a=(a||[]).filter(function(x){return skip.indexOf(String(x.id))<0;});var v=a[0];if(!v||String(v.id)===s.dataset.vid)return;"
          "s.dataset.vid=v.id;s.querySelector('iframe').src='https://player.vimeo.com/video/'+v.id+'?dnt=1&title=0&byline=0&portrait=0';s.querySelector('h3').textContent=v.title||'';s.querySelector('.vid-desc').textContent=(v.description||'').split('\\n')[0].slice(0,220);}).catch(function(){});})();</script>")
    return (f'<section id="latest-video" class="vid-latest" data-vid="{v["id"]}"><div class="wrap"><div class="section-head reveal"><span class="eyebrow">Latest from Serene</span><h2>Our newest video</h2></div>'
            + _vimeo_iframe(v["id"], _h.escape(v["title"])) +
            f'<div class="vid-meta reveal"><h3>{_h.escape(v["title"])}</h3><p class="vid-desc">{_h.escape(v["desc"])}</p>'
            f'<p><a class="btn btn-outline" href="https://vimeo.com/user{VIMEO_USER}" target="_blank" rel="noopener">More videos on Vimeo</a></p></div>'
            f'<style>{VIDEO_CSS}</style>{js}</div></section>\n')

# ------------------------------------------------------------------ NAV / FOOTER
SERVICE_MENU = [
    ("Injectables", [("/botox-treatment-benefits/", "Botox & Wrinkle Relaxers"), ("/filler-injection-treatments-at-serene-med-spa/", "Dermal Fillers"), ("/lip-filler/", "Lip Filler"),
                     ("/cheek-filler/", "Cheek Filler"), ("/jawline-filler/", "Jawline Filler"), ("/under-eye-filler/", "Under-Eye Filler"),
                     ("/kybella/", "Kybella"), ("/sculptra/", "Sculptra"), ("/pdo-thread-lift-face-neck/", "PDO Thread Lift")]),
    ("Skin & Laser", [("/barboursville/ultherapy/", "Ultherapy"), ("/morpheus8-rf-microneedling-treatment-at-serene-med-spas/", "Morpheus8"), ("/hydrafacial/", "HydraFacial"),
                      ("/microneedling-with-prp/", "Microneedling & PRP"), ("/chemical-peel-treatments-serene-med-spa/", "Chemical Peels"), ("/laser-facial/", "Laser Facial"),
                      ("/laser-hair-removal/", "Laser Hair Removal"), ("/laser-tattoo-removal/", "Tattoo Removal"), ("/expert-spider-vein-treatment/", "Spider Veins")]),
    ("Body & Wellness", [("/inmode-evolvex-body-contouring/", "Body Contouring (EvolveX)"), ("/telehealth/", "Weight Management"), ("/biote-hormone-therapy/", "Hormone Therapy"), ("/perimenopause/", "Perimenopause Care"), ("/menopause-mood-sleep-brain-fog/", "Mood, Sleep & Brain Fog"), ("/menopause-weight-gain-heart-health/", "Weight & Heart Health"), ("/womens-health/", "Women's Health Library"),
                         ("/the-serene-hydration-bar/", "IV Therapy"), ("/natural-prp-hair-restoration/", "Hair Restoration"), ("/empowerrf-intimate-wellness-treatment/", "Women's Wellness"),
                         ("/alma-duo/", "Sexual Wellness"), ("/comfort-options/", "Comfort Options")]),
    ("By Concern", [("/service/#injectables", "Wrinkles & fine lines"), ("/service/#injectables", "Volume loss & contour"), ("/service/#skin", "Acne & scarring"),
                    ("/service/#skin", "Pigmentation & sun damage"), ("/service/#body", "Stubborn fat & body"), ("/service/#hair", "Thinning hair"),
                    ("/recommendation-webapp/", "Not sure? Try the Treatment Finder"), ("/service/", "View all treatments")]),
]
PATIENT_MENU = [("/specials/", "Monthly Specials"), ("/membership/", "Membership"), ("/refer-a-friend/", "Refer a Friend"), ("/financing/", "Financing"), ("/comfort-options/", "Comfort Options"), ("/telehealth/", "Telehealth"),
                ("/post-care-instructions/", "Post-Care Instructions"), ("/recommendation-webapp/", "Treatment Finder"), ("/reviews/", "Patient Reviews"), ("/blogs/", "Journal")]
ABOUT_MENU = [("/our-story/", "Our Story"), ("/our-providers/", "Our Providers"), ("/about-us/", "About Serene"), ("/reviews/", "Reviews"), ("/contact-us/", "Contact")]
LOCATIONS = [("hudson", HUDSON), ("barboursville", BARB)]
# main-site article slug -> office-site page slug (same slug on hudson & barboursville). Used for the 'local pricing' sidebar card
# and by the header location chooser, which rewrites nav/footer/card links to /<office>/<slug>/ once an office is chosen.
LOCAL_MAP = {"inbody-body-scan": "inbody-body-scan","5-benefits-of-dysport-treatment": "botox","alma-duo": "alma-duo","alma-duo-treatment-sexual-wellness": "mens-sexual-wellness","alma-ted": "alma-ted","alma-ted-hair-restoration": "alma-ted","baby-botox-treatment": "botox","best-laser-for-tattoo-removal-guide": "laser-tattoo-removal","biote-hormone-therapy": "hormone-optimization","botox": "botox","botox-for-frown-lines": "botox","botox-for-frown-lines-guide": "botox","botox-for-frown-lines-risks-and-benefits": "botox","botox-for-shoulder-slimming": "botox","botox-side-effects-guide": "botox","botox-treatment-benefits": "botox","calf-slimming-botox-treatment-serene-med-spas": "botox","cheek-filler": "cheek-filler","cheek-filler-treatment": "cheek-filler","chemical-peel-treatments-serene-med-spa": "chemical-peels","cortisone-injection-treatment-serene-med-spas": "kenalog","dermaplaning-facial-treatment-serene-med-spas": "medical-facials","diolazexl-laser-hair-removal-at-serene-med-spa": "laser-hair-removal","empowerrf-intimate-wellness-treatment": "empowerrf","expert-spider-vein-treatment": "spider-veins","ez-gel-prf-treatment-natural-skin-rejuvenation": "microneedling","filler-dissolver-hylenex-treatment": "fillers","filler-injection-treatments-at-serene-med-spa": "fillers","hand-filler-injections-benefits": "fillers","how-much-botox-cost": "botox","how-much-does-botox-cost": "botox","hydrafacial": "hydrafacial","hydrafacial-treatment-benefits": "hydrafacial","inmode-evolvex-body-contouring": "evolve-x","inmode-forma-skin-tightening-benefits": "forma","iv-vitamin-therapy-benefits": "iv-therapy","jawline-filler": "jawline-filler","jawline-filler-treatment-at-serene-med-spa": "jawline-filler","juvederm-treatment-for-youthful-skin": "fillers","juvederm-ultra-plus-serene-med-spa": "fillers","juvederm-ultra-xc-filler-treatment": "fillers","juvederm-volbella-xc-treatment-lip-filler": "lip-filler","juvederm-vollure-xc-treatment-wrinkle-reduction": "fillers","juvederm-voluma-xc-midface-volume-treatment": "cheek-filler","kybella": "kybella","kybella-treatment-for-double-chin": "kybella","labial-puff-treatment-intimate-rejuvenation": "womens-sexual-wellness","laser-facial": "laser-facial","laser-facial-treatment-at-serene-med-spa": "laser-facial","laser-hair-removal": "laser-hair-removal","laser-hair-removal-at-serene-med-spa": "laser-hair-removal","laser-nail-fungus": "laser-nail-fungus","laser-nail-fungus-treatment-serene-med-spa": "laser-nail-fungus","laser-tattoo-removal": "laser-tattoo-removal","laser-tattoo-removal-process": "laser-tattoo-removal","laser-vein-removal-treatment-serene-med-spas": "spider-veins","lip-filler": "lip-filler","lip-filler-injection": "lip-filler","medical-weight-loss-benefits-serene-med-spas": "medical-weight-loss","microneedling": "microneedling","microneedling-treatment-serene-med-spa": "microneedling","microneedling-with-prp": "microneedling","morpheus8": "morpheus8","morpheus8-hyperhidrosis-treatment": "morpheus8","morpheus8-rf-microneedling-treatment-at-serene-med-spas": "morpheus8","nad-injection": "iv-therapy","natural-prp-hair-restoration": "prp-hair-restoration","neurotoxin-injection-treatments-for-wrinkles": "botox","opus-plasma": "opus-plasma","opus-plasma-skin-resurfacing": "opus-plasma","prp-intimate-wellness-treatments": "mens-sexual-wellness","prp-mens-wellness-benefits": "mens-sexual-wellness","pdo-thread-lift-face-neck": "thread-lift","peptide-therapy-benefits-skin-hair-wellness": "longevity","perfect-derma-peel-treatment": "chemical-peels","prp-womens-wellness-injection": "womens-sexual-wellness","radiesse-filler-treatment-long-lasting-results": "fillers","restylane-contour-cheek-filler-treatment": "cheek-filler","restylane-defyne-treatment-serene-med-spa": "fillers","restylane-eyelight-under-eye-filler-treatment": "under-eye-filler","restylane-kysse-lip-filler-treatment": "lip-filler","restylane-l-18-month-results": "fillers","restylane-lyft-filler-treatment": "fillers","restylane-refyne-filler-treatment": "fillers","sciton-bbl-photofacial": "photofacial","sciton-moxi-laser-revitalization": "laser-skin","sculptra": "sculptra","sculptra-body-contouring-non-surgical-butt-lift": "sculptra-bbl","sculptra-treatment-guide": "sculptra","semaglutide-weight-loss-program": "medical-weight-loss","skinvive": "skinvive","skinvive-hyaluronic-skin-treatment": "skinvive","sknlab": "sknlab","sknlab-skin-rejuvenation-treatment": "sknlab","sweat-reduction-treatment": "botox","teeth-grinding-bruxism-treatment": "botox","the-serene-hydration-bar": "iv-therapy","tirzepatide-weight-loss-treatment": "medical-weight-loss","top-facial-treatments-for-glowing-skin": "medical-facials","under-eye-filler": "under-eye-filler","under-eye-filler-treatment": "under-eye-filler","under-eye-prp": "under-eye-prp","under-eye-prp-treatment": "under-eye-prp","uneven-skin-tone-treatments-serene-med-spa": "hyperpigmentation","vein-removal-treatment-options": "spider-veins","vi-peel-near-me-benefits-cost": "chemical-peels","weight-loss": "weight-loss","weight-loss-injections-guide": "medical-weight-loss","what-are-dermal-fillers": "fillers","what-is-botox-guide": "botox","what-is-botox-treatment": "botox","xeomin-treatments": "botox"}
LOCAL_MISSING = {"hudson": ["sknlab"], "barboursville": []}
# main-site articles about devices only one office has (Sep 26, 2026): guides.json marks them "only" so the other office's
# "From our treatment guides" block (v2_merge.inject_guides) skips them. MOXI + BBL HEROic are Barboursville-only.
GUIDES_ONLY = {"sciton-moxi-laser-revitalization": "barboursville", "sciton-bbl-photofacial": "barboursville"}

def _drop(items):
    return '<div class="drop">' + "".join(f'<a href="{h}">{t}</a>' for h, t in items) + '</div>'
def _mega():
    cols = []
    for cat, items in SERVICE_MENU:
        links = "".join(f'<a href="{h}" class="view-all">{t}</a>' if (t.startswith("View all") or t.startswith("Not sure")) else f'<a href="{h}">{t}</a>' for h, t in items)
        cols.append(f'<div><h5>{cat}</h5>{links}</div>')
    return '<div class="drop mega">' + "".join(cols) + '</div>'
def _locpick():
    opts = "".join(f'<button type="button" data-set-loc="{k}"><strong>{L["name"]}</strong><small>{L["addr1"]} &middot; {L["phone"]}</small></button>' for k, L in LOCATIONS)
    return ('<div class="locpick" id="locpick"><button type="button" aria-haspopup="true" onclick="this.parentNode.classList.toggle(\'open\')">&#9906; <span data-loc-name>Choose location</span><i class="car"></i></button>'
            '<div class="drop"><b>Your Serene</b>' + opts + '<button type="button" data-set-loc="telehealth"><strong>Telehealth</strong><small>Video visits &middot; OH, WV, KY &amp; FL</small></button></div></div>')

import datetime as _dt
_SEPT_PROMO = '<div class="promo">&#10022; <a href="/specials/">September specials</a> are here &mdash; buy 2, get 1 free on V-Tone, Forma V, Morpheus V &amp; Evolve X<span class="promo-more"> &middot; New patients: <a href="/#offer">20% off your first visit</a></span></div>'
_B = "https://serenemedspas.com"
_NP = '<span class="promo-more"> &middot; New patients: <a href="/#offer">20% off your first visit</a></span>'
# October variants (Robin OK'd Sep 26): one per location, chosen in the browser by page path + date,
# so the banner flips at midnight Oct 1 without a rebuild. Links are absolute because the office sites share this shell.
_OCT_BV = ('<div class="promo" data-promo="oct-bv" style="display:none">&#10022; <a href="' + _B + '/barboursville/sciton-moxi/">Fall Laser Season in Barboursville</a>: '
           'BBL + MOXI same visit $750 (reg. $900) &middot; BBL HEROic buy 3, get 1 free &middot; laser hair removal buy 5, get 2 free'
           '<span class="promo-more"> &middot; Through Oct 31; can&rsquo;t be combined with another discount</span></div>')
_OCT_HUD = ('<div class="promo" data-promo="oct-hud" style="display:none">&#10022; <a href="' + _B + '/hudson/ultherapy/#studio3">October special</a>: '
            '20% off Ultherapy for the first 20 clients &mdash; as seen on WSAZ Studio 3<span class="promo-more"> &middot; Through Oct 31</span></div>')
_OCT_MAIN = ('<div class="promo" data-promo="oct-main" style="display:none">&#10022; October: <a href="' + _B + '/hudson/ultherapy/#studio3">20% off Ultherapy</a> (first 20 clients) '
             '&middot; <a href="' + _B + '/barboursville/sciton-moxi/">Fall Laser Season in Barboursville</a>: BBL + MOXI $750'
             '<span class="promo-more"> &middot; Through Oct 31</span></div>')
# November-December variants (Robin OK'd Oct 4): holiday gift card bonus Nov 1 - Dec 24, doubled Black Friday weekend Nov 27-30.
_NOV_TXT = ('&#10022; November: <a href="' + _B + '/hudson/halo/">Sciton Halo, BBL &amp; MOXI now in Hudson</a> &middot; <a href="' + _B + '/specials/">20% off Ultherapy</a> at both offices'
            '<span class="promo-more"> &middot; <a href="' + _B + '/specials/#holiday">Holiday gift card bonus</a>: $225 card for $200, $575 for $500</span>')
_BF_TXT = ('&#10022; <a href="' + _B + '/specials/#black-friday">Black Friday weekend</a>: $250 gift card for $200 &middot; $650 for $500, plus prepaid Botox &amp; filler savings'
           '<span class="promo-more"> &middot; Through Nov 30</span>')
_DEC_TXT = ('&#10022; <a href="' + _B + '/specials/#holiday">Holiday gift card bonus</a>: $225 card for $200 &middot; $575 card for $500'
            '<span class="promo-more"> &middot; Through Dec 24 &middot; plus 15% off HydraFacial &amp; VI Peel through Dec 19</span>')
_NOV_JS = ('<div class="promo" data-promo="nov-js" style="display:none">' + _NOV_TXT + '</div>'
           '<div class="promo" data-promo="bf-js" style="display:none">' + _BF_TXT + '</div>'
           '<div class="promo" data-promo="dec-js" style="display:none">' + _DEC_TXT + '</div>'
           '<div class="promo" data-promo="gen-js" style="display:none">&#10022; <a href="' + _B + '/specials/">This month&rsquo;s specials</a>' + _NP + '</div>')
_PROMO_JS = ('<script>(function(){try{var d=new Date();if(d<new Date(2026,9,1))return;'
             'var p=location.pathname,k=d>=new Date(2026,11,25)?"gen-js":d>=new Date(2026,11,1)?"dec-js":d>=new Date(2026,10,27)?"bf-js":d>=new Date(2026,10,1)?"nov-js":'
             '(p.indexOf("/barboursville")==0?"oct-bv":(p.indexOf("/hudson")==0?"oct-hud":"oct-main"));'
             'var s=document.querySelector(\'.promo[data-promo="sep"]\'),n=document.querySelector(\'.promo[data-promo="\'+k+\'"]\');'
             'if(s&&n){s.style.display="none";n.style.display="";}}catch(e){}})();</script>')
_SEPT_PROMO = _SEPT_PROMO.replace('<div class="promo">', '<div class="promo" data-promo="sep">', 1)
_today = _dt.date.today()
# Base bar (visible without JS) follows the build date; the script swaps in the right variant by the visitor's date.
_BASE = (_SEPT_PROMO if _today < _dt.date(2026, 10, 1) else
         _OCT_MAIN.replace('data-promo="oct-main" style="display:none"', 'data-promo="sep"', 1) if _today <= _dt.date(2026, 10, 31) else
         '<div class="promo" data-promo="sep">' + (_NOV_TXT if _today < _dt.date(2026, 11, 27) else _BF_TXT if _today <= _dt.date(2026, 11, 30) else _DEC_TXT if _today <= _dt.date(2026, 12, 24) else '&#10022; <a href="' + _B + '/specials/">This month&rsquo;s specials</a>' + _NP) + '</div>')
PROMO = _BASE + _OCT_BV + _OCT_HUD + _OCT_MAIN + _NOV_JS + _PROMO_JS
# Black Friday gift card bar (Robin asked Nov 20, 2026): its own red bar with flashing lights above everything, on every page
# (main site + both office sites via the shared NAV). Before Nov 27 it announces the deal; Nov 27-30 it links straight to the
# online gift card store; from Dec 1 the script hides it (and builds after Nov 30 leave it out). Inline CSS so the office sites get it too.
_BF_GC_URL = "https://clients.mangomint.com/gift-cards/585660"
_BF_BULBS = "".join('<i></i>' for _ in range(48))
_BFBAR = ('<style>'
  '.bfbar{position:relative;background:linear-gradient(180deg,#c8102e,#9b0c22);color:#fff;text-align:center;padding:20px 16px 14px;overflow:hidden;font-family:inherit}'
  '.bfbar .bf-lights{position:absolute;top:0;left:0;right:0;height:12px;display:flex;justify-content:space-between;padding:0 6px;pointer-events:none}'
  '.bfbar .bf-lights:before{content:"";position:absolute;left:0;right:0;top:3px;height:2px;background:#3b0a10}'
  '.bfbar .bf-lights i{position:relative;top:4px;width:9px;height:12px;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;background:#ffd23f;box-shadow:0 0 10px 3px rgba(255,210,63,.85);animation:bfblink 1s steps(1,end) infinite}'
  '.bfbar .bf-lights i:nth-child(3n+2){background:#fff;box-shadow:0 0 10px 3px rgba(255,255,255,.9);animation-delay:.33s}'
  '.bfbar .bf-lights i:nth-child(3n){background:#ff3b3b;box-shadow:0 0 10px 3px rgba(255,59,59,.95);animation-delay:.66s}'
  '@keyframes bfblink{0%{opacity:1}50%{opacity:.15;box-shadow:none}}'
  '.bfbar .bf-in{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px 22px;max-width:1100px;margin:0 auto}'
  '.bfbar .bf-tag{font-weight:900;font-size:1.25rem;letter-spacing:.12em;text-transform:uppercase;color:#fff;text-shadow:0 0 12px rgba(255,210,63,.7)}'
  '.bfbar .bf-deal{font-weight:800;font-size:1.15rem;color:#fff}.bfbar .bf-deal b{color:#ffd23f;font-weight:900}'
  '.bfbar .bf-when{font-weight:700;font-size:1rem;color:#fff;opacity:.95}'
  '.bfbar .bf-btn{display:inline-block;background:#ffd23f;color:#5a0612;font-weight:900;font-size:1rem;padding:10px 20px;border-radius:999px;text-decoration:none;box-shadow:0 0 0 3px rgba(255,255,255,.35);animation:bfpulse 1.4s ease-in-out infinite}'
  '.bfbar .bf-btn:hover{background:#fff;color:#9b0c22}'
  '@keyframes bfpulse{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}'
  '@media (max-width:640px){.bfbar{padding:18px 12px 12px}.bfbar .bf-tag{font-size:1.05rem}.bfbar .bf-deal{font-size:1rem}.bfbar .bf-lights i:nth-child(n+25){display:none}}'
  '@media (prefers-reduced-motion:reduce){.bfbar .bf-lights i,.bfbar .bf-btn{animation:none}}'
  '</style>'
  '<div class="bfbar" id="bfbar" role="region" aria-label="Black Friday gift card special"><div class="bf-lights" aria-hidden="true">' + _BF_BULBS + '</div>'
  '<div class="bf-in"><span class="bf-tag">&#127873; Black Friday Gift Cards</span>'
  '<span class="bf-deal">Pay $200, get <b>$250</b> &middot; Pay $500, get <b>$650</b></span>'
  '<span class="bf-when" data-bf-when>Fri Nov 27 &ndash; Mon Nov 30 only &middot; Hudson &amp; Barboursville &middot; never expire</span>'
  '<a class="bf-btn" data-bf-btn href="' + _B + '/specials/#black-friday">See the deal</a></div></div>'
  '<script>(function(){try{var d=new Date(),b=document.getElementById("bfbar");if(!b)return;'
  'if(d>=new Date(2026,11,1)){b.style.display="none";return;}'
  'if(d>=new Date(2026,10,27)){var w=b.querySelector("[data-bf-when]"),a=b.querySelector("[data-bf-btn]");'
  'if(w)w.innerHTML="On now &middot; ends Monday, Nov 30 &middot; Hudson &amp; Barboursville &middot; never expire";'
  'if(a){a.href="' + _BF_GC_URL + '";a.target="_blank";a.rel="noopener";a.textContent="Buy gift cards now";}}}catch(e){}})();</script>')
if _today <= _dt.date(2026, 11, 30):
    PROMO = _BFBAR + PROMO
NAV = PROMO + f'''<header>
  <div class="wrap nav">
    <a class="logo" href="/"><img src="{LOGO}" alt="Serene Med Spa" width="220" height="123"></a>
    <ul id="menu">
      <li class="has-mega"><a href="/service/">Treatments<i class="car"></i></a>{_mega()}</li>
      <li><a href="/locations/">Locations<i class="car"></i></a>{_drop([(HUDSON["site"], "Serene Hudson, OH — office, pricing & booking"), (BARB["site"], "Serene Barboursville, WV — office, pricing & booking"), ("/telehealth/", "Serene Telehealth — OH, WV, KY & FL"), ("/locations/", "Compare locations, hours & directions")])}</li>
      <li><a href="/specials/">Specials</a></li>
      <li><a href="/membership/">Membership</a></li>
      <li><a href="/specials/">For Patients<i class="car"></i></a>{_drop(PATIENT_MENU)}</li>
      <li><a href="/about-us/">About<i class="car"></i></a>{_drop(ABOUT_MENU)}</li>
    </ul>
    <div class="nav-right">
      {_locpick()}
      <a class="btn" href="/#book" data-loc-book>Book Now</a>
      <button class="menu-toggle" aria-label="Menu" aria-controls="menu" onclick="document.getElementById('menu').classList.toggle('open')">&#9776;</button>
    </div>
  </div>
  <div class="cred-bar"><div class="wrap"><a class="cred-link" href="https://badges.abim.org/5fd362be-e972-4798-ad03-bc41774dc4c6" target="_blank" rel="noopener" title="Verify Dr. Arora&rsquo;s ABIM board certification"><img src="/img/badges/abim-board-certified.png" alt="American Board of Internal Medicine — Board Certified" width="26" height="26"><span><b>Robin Arora, MD</b> &middot; <span class="cred-long">Board Certified, American Board of Internal Medicine</span><span class="cred-short">ABIM Board Certified</span></span><span class="cred-verify">Verify</span></a></div></div>
</header>'''

FOOT_TREATMENTS = [("/botox-treatment-benefits/", "Botox & Dysport"), ("/filler-injection-treatments-at-serene-med-spa/", "Dermal Fillers"), ("/morpheus8-rf-microneedling-treatment-at-serene-med-spas/", "Morpheus8"),
                   ("/hydrafacial-treatment-benefits/", "HydraFacial"), ("/laser-hair-removal-at-serene-med-spa/", "Laser Hair Removal"), ("/telehealth/", "Weight Management"), ("/biote-hormone-therapy/", "Hormone Therapy"), ("/service/", "View all treatments")]

FOOTER = f'''<footer>
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-brand">
        <img src="{LOGO}" alt="Serene Med Spa" width="220" height="123">
        <div><p>Physician-led medical aesthetics &amp; wellness in Hudson, Ohio and Barboursville, West Virginia &mdash; and by telehealth across Ohio, West Virginia, Kentucky and Florida. Natural results, personalized plans, care you can trust.</p>
        <p style="font-size:.82rem;color:rgba(255,255,255,.6);margin:0">Medical Director: Robin Arora, MD &middot; Board Certified, American Board of Internal Medicine &middot; <a href="mailto:info@serenemedspas.com">info@serenemedspas.com</a></p></div>
      </div>
      <div><h4>Treatments</h4><ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in FOOT_TREATMENTS)}</ul></div>
      <div><h4>Patients</h4><ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in PATIENT_MENU)}</ul></div>
      <div><h4>About</h4><ul>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in ABOUT_MENU)}<li><a href="https://www.instagram.com/serene.wellness.wv" target="_blank" rel="noopener">Instagram</a></li></ul></div>
      <div><h4>Visit us</h4>
        <ul><li><strong style="color:#fff">Hudson, OH</strong><br>{HUDSON["addr1"]}<br>{HUDSON["addr2"]}<br><a data-txt href="sms:{HUDSON["sms"]}">Text {HUDSON["text"]}</a> &middot; <a href="tel:{HUDSON["tel"]}">Call {HUDSON["phone"]}</a> &middot; <a href="{HUDSON["book"]}" target="_blank" rel="noopener">Book</a></li>
        <li style="margin-top:14px"><strong style="color:#fff">Barboursville, WV</strong><br>{BARB["addr1"]}<br>{BARB["addr2"]}<br><a data-txt href="sms:{BARB["sms"]}">Text {BARB["text"]}</a> &middot; <a href="tel:{BARB["tel"]}">Call {BARB["phone"]}</a> &middot; <a href="{BARB["book"]}" target="_blank" rel="noopener">Book</a></li>
        <li style="margin-top:14px"><strong style="color:#fff">Telehealth</strong> &middot; OH, WV, KY, FL<br><a href="tel:{TELE["tel"]}">{TELE["phone"]}</a> &middot; <a href="{TELE["spruce"]}" target="_blank" rel="noopener">Message securely</a></li></ul>
      </div>
      <div><h4>20% off your first visit</h4>
        <p style="font-size:.9rem">New patients get 20% off their first visit &mdash; any product or service. Request a free consultation and our team will reach out within one business day.</p>
        <div class="newsletter"><a class="btn" href="/#consult">Claim your 20% off</a></div>
        <p style="font-size:.72rem;color:rgba(255,255,255,.5);margin:0">Can&rsquo;t be combined with another discount. <a href="/llc-privacy-policy/">Privacy</a>.</p>
      </div>
    </div>
    <div class="foot-bottom">
      <div>&copy; 2026 Serene Medical Spa LLC. All rights reserved.</div>
      <div><a href="/privacy-practices/">Privacy Practices</a><a href="/llc-privacy-policy/">Privacy Policy</a><a href="/terms-of-service/">Terms of Service</a><a href="/terms-of-use/">Terms of Use</a><a href="/discrimination/">Nondiscrimination</a><a href="/return-policy/">Returns</a></div>
    </div>
  </div>
</footer>
<div class="mbar"><a class="mbar-call" href="/contact-us/" data-loc-sms data-txt>&#9993;&nbsp; Text</a><a class="mbar-call" href="/contact-us/" data-loc-tel>&#9742;&nbsp; Call</a><a class="mbar-book" href="/#book" data-loc-book>Book Now</a></div>'''

LOCAL_JS = json.dumps({"map": LOCAL_MAP, "missing": LOCAL_MISSING}, separators=(",", ":"))
LOC_JS = json.dumps({
    "hudson": {"name": "Hudson, OH", "book": HUDSON["book"], "tel": HUDSON["tel"], "sms": HUDSON["sms"], "site": HUDSON["site"], "shop": "/hudson/shop/"},
    "barboursville": {"name": "Barboursville, WV", "book": BARB["book"], "tel": BARB["tel"], "sms": BARB["sms"], "site": BARB["site"], "shop": "/barboursville/shop/"},
    "telehealth": {"name": "Telehealth", "book": TELE["spruce"], "tel": TELE["tel"], "sms": TELE["tel"], "site": "/telehealth/", "shop": ""}})

SCRIPTS = f'''<script>
(function(){{var LOC={LOC_JS},LOCAL={LOCAL_JS};
function localize(k){{var on=(k==='hudson'||k==='barboursville');document.querySelectorAll('header a[href^="/"],footer a[href^="/"],.side a[href^="/"],.post-card a[href^="/"],.arch[href^="/"]').forEach(function(a){{var orig=a.getAttribute('data-orig')||a.getAttribute('href');var om=orig.match(/^\/(hudson|barboursville)\/(.+)$/);if(om){{a.setAttribute('data-orig',orig);a.setAttribute('href',on?'/'+k+'/'+om[2]:orig);return;}}var slug=orig.replace(/^\/+|\/+$/g,'');var t=LOCAL.map[slug];if(!t)return;a.setAttribute('data-orig',orig);if(on&&LOCAL.missing[k].indexOf(t)<0){{a.setAttribute('href','/'+k+'/'+t+'/');}}else{{a.setAttribute('href',orig);}}}});}}
function get(){{try{{return localStorage.getItem('serene_loc')||'';}}catch(e){{return '';}}}}
function apply(k){{var L=LOC[k];
document.querySelectorAll('[data-loc-name]').forEach(function(el){{el.textContent=L?L.name:'Choose location';}});
document.querySelectorAll('[data-loc-book]').forEach(function(a){{if(L){{a.href=L.book;a.target='_blank';a.rel='noopener';}}else{{a.href='/#book';a.removeAttribute('target');}}}});
document.querySelectorAll('[data-loc-sms]').forEach(function(a){{a.href=L?'sms:'+L.sms:'/contact-us/';}});document.querySelectorAll('[data-loc-tel]').forEach(function(a){{a.href=L?'tel:'+L.tel:'/contact-us/';}});
document.querySelectorAll('[data-set-loc]').forEach(function(b){{b.classList.toggle('on',b.getAttribute('data-set-loc')===k);}});
document.querySelectorAll('[data-loc-only]').forEach(function(el){{el.classList.toggle('hidden',!!L&&el.getAttribute('data-loc-only')!==k);}});document.querySelectorAll('[data-loc-any]').forEach(function(el){{el.classList.toggle('hidden',!L);}});document.querySelectorAll('[data-loc-none]').forEach(function(el){{el.classList.toggle('hidden',!!L);}});document.querySelectorAll('[data-loc-site]').forEach(function(a){{a.href=L?L.site:'/locations/';}});document.querySelectorAll('[data-loc-shop]').forEach(function(a){{if(L&&L.shop){{a.href=L.shop;a.removeAttribute('data-pick');}}else{{a.href='#';a.setAttribute('data-pick','1');}}}});localize(k);}}
document.addEventListener('click',function(e){{var a=e.target.closest('[data-pick]');if(a){{e.preventDefault();var p=document.getElementById('locpick');if(p){{p.classList.add('open');p.scrollIntoView({{behavior:'smooth',block:'center'}});}}}}}});
document.querySelectorAll('[data-set-loc]').forEach(function(b){{b.addEventListener('click',function(){{var k=b.getAttribute('data-set-loc');try{{localStorage.setItem('serene_loc',k);}}catch(e){{}}apply(k);var p=document.getElementById('locpick');if(p)p.classList.remove('open');try{{document.dispatchEvent(new Event('serene:loc'));}}catch(e){{}}go(k);}});}});
function go(k){{var path=location.pathname,dest='';if(k==='telehealth'){{if(path.indexOf('/telehealth')!==0)dest='/telehealth/';}}else if(k==='hudson'||k==='barboursville'){{var m=path.match(/^\/(hudson|barboursville)(\/.*)?$/);if(m){{if(m[1]===k)return;var cand='/'+k+(m[2]||'/');fetch(cand,{{method:'HEAD'}}).then(function(r){{location.href=r.ok?cand:'/'+k+'/';}}).catch(function(){{location.href='/'+k+'/';}});return;}}var slug=path.replace(/^\/+|\/+$/g,'');if(slug===''||slug==='locations'||slug==='contact-us'){{dest='/'+k+'/';}}else{{var t=LOCAL.map[slug];if(t&&LOCAL.missing[k].indexOf(t)<0)dest='/'+k+'/'+t+'/';}}}}if(dest&&dest!==path)location.href=dest;}}
document.addEventListener('click',function(e){{var p=document.getElementById('locpick');if(p&&!p.contains(e.target))p.classList.remove('open');}});
(function(){{var pm=location.pathname.match(/^\/(hudson|barboursville)(\/|$)/);if(pm){{try{{localStorage.setItem('serene_loc',pm[1]);}}catch(e){{}}}}}})();
apply(get());
}})();
</script>
<script>
(function(){{var io=new IntersectionObserver(function(e){{e.forEach(function(x){{if(x.isIntersecting){{x.target.classList.add('in');io.unobserve(x.target);}}}});}},{{threshold:.1}});
document.querySelectorAll('.reveal').forEach(function(el){{io.observe(el);}});
document.querySelectorAll('.nav ul li').forEach(function(li){{var a=li.querySelector(':scope>a'),d=li.querySelector(':scope>.drop');if(!d)return;a.addEventListener('click',function(e){{if(window.innerWidth<=1040){{e.preventDefault();li.classList.toggle('open');}}}});}});
var f=document.getElementById('zf-consult');if(f){{var err=document.getElementById('zf-err'),btn=f.querySelector('.zf-btn');
f.addEventListener('submit',function(e){{e.preventDefault();err.textContent='';var bad=[].slice.call(f.querySelectorAll('[required]')).filter(function(i){{return !i.value.trim();}});var em=document.getElementById('zf-em');
if(bad.length){{bad[0].focus();err.textContent='Please fill in the required fields.';return;}}
if(!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]{{2,}}$/.test(em.value.trim())){{em.focus();err.textContent='Please enter a valid email address.';return;}}
btn.disabled=true;btn.textContent='Sending…';
fetch(f.action,{{method:'POST',body:new URLSearchParams(new FormData(f)),mode:'no-cors',credentials:'omit'}}).then(function(){{f.hidden=true;var d=document.getElementById('zf-done');d.hidden=false;d.scrollIntoView({{behavior:'smooth',block:'center'}});try{{if(window.gtag){{gtag('event','generate_lead',{{event_category:'form',event_label:'consult'}});}}}}catch(x){{}}}}).catch(function(){{f.submit();}});}});}}
}})();
</script>
<!-- Google Ads tag -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GTAG}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GTAG}');if(!window.__sereneGA4){{window.__sereneGA4=1;gtag('config','G-BE2Z65PN2X');}}
document.addEventListener('click',function(e){{var a=e.target.closest('a[href*="booking.mangomint.com"]');if(a){{try{{gtag('event','conversion',{{'send_to':'{GTAG}/lQdCCL31zvUcEPiLl_gC'}});}}catch(x){{}}}}}},true);</script>
<!-- Meta Pixel -->
<script>!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','{META_PIXEL}');fbq('track','PageView');</script>
<noscript><img height="1" width="1" alt="" style="display:none" src="https://www.facebook.com/tr?id={META_PIXEL}&ev=PageView&noscript=1"></noscript>'''

ORG_LD = json.dumps({
    "@context": "https://schema.org", "@type": "MedicalBusiness", "@id": SITE_URL + "/#organization", "name": "Serene Med Spa", "url": SITE_URL, "logo": SITE_URL + LOGO,
    "image": SITE_URL + "/wp-content/uploads/2024/07/2148574924.jpg", "telephone": "+1-330-460-5915", "email": "info@serenemedspas.com",
    "founder": {"@type": "Person", "name": "Robin Arora, MD"},
    "sameAs": SEO.SAME_AS, "award": ["Allergan Partner Privileges Platinum Partner 2026", "Galderma ASPIRE President 2026", "InMode Morpheus8 Verified Provider", "Merz Aesthetics ELITE+ Provider", "Ultherapy PRIME Provider", "Biote Certified Provider"], "priceRange": "$$", "medicalSpecialty": ["Dermatology", "PlasticSurgery", "Endocrinology"],
    "department": [
        {"@type": "MedicalBusiness", "@id": SITE_URL + "/hudson/#business", "sameAs": SEO.SAME_AS_HUDSON, "hasMap": HUDSON["map"], "name": "Serene Med Spa — Hudson, OH", "url": (SITE_URL + HUDSON["site"]) if HUDSON["site"].startswith("/") else HUDSON["site"], "telephone": "+1-330-460-5915",
         "address": {"@type": "PostalAddress", "streetAddress": "50 W Streetsboro St, Suite 2", "addressLocality": "Hudson", "addressRegion": "OH", "postalCode": "44236", "addressCountry": "US"}},
        {"@type": "MedicalBusiness", "@id": SITE_URL + "/barboursville/#business", "sameAs": SEO.SAME_AS_BARB, "hasMap": BARB["map"], "name": "Serene Med Spa — Barboursville, WV", "url": (SITE_URL + BARB["site"]) if BARB["site"].startswith("/") else BARB["site"], "telephone": "+1-304-520-0461",
         "address": {"@type": "PostalAddress", "streetAddress": "1 Chateau Grove Ln", "addressLocality": "Barboursville", "addressRegion": "WV", "postalCode": "25504", "addressCountry": "US"}},
    ]}, ensure_ascii=False)

def esc(s): return html.escape(s or "", quote=True)

# Health-condition pages carry no ad/analytics trackers (Meta Pixel, Google tag) - Robin, Oct 10 2026.
NO_TRACK_PATHS = {"/perimenopause/", "/perimenopause-check/", "/unusual-perimenopause-symptoms/", "/womens-health/",
    "/menopause-mood-sleep-brain-fog/", "/menopause-weight-gain-heart-health/", "/perimenopause-or-thyroid/",
    "/hormone-testing-menopause/", "/menopause-appetite-food-noise/", "/strength-training-women-over-40/",
    "/brain-health-after-40/", "/genetic-testing-women/", "/endometriosis-symptoms/", "/fertility-after-35/",
    "/beyond-hormone-therapy-midlife/", "/everyday-chemicals-menopause-bone-health/", "/gut-health-midlife/",
    "/breast-health-perimenopause/", "/sexual-health-menopause/", "/perimenopause-what-i-tell-women/",
    "/weight-loss/brand-name-medications/"}  # keep in sync with womens_health_pages*.py

def strip_trackers(html):
    html = re.sub(r'<!-- Meta Pixel -->.*?</noscript>', '', html, flags=re.S)
    return re.sub(r'<!-- Google Ads tag -->\s*<script async src="https://www\.googletagmanager\.com/gtag/js[^"]*"></script>\s*<script>.*?</script>', '', html, flags=re.S)

def shell(path, title, description, body, og_image=None, noindex=False, extra_head="", ld=None, body_class=""):
    """Wrap page body in the site shell. path like '/telehealth/'."""
    canonical = SITE_URL + path
    og = SITE_URL + (og_image if og_image and og_image.startswith("/") else (og_image or "/wp-content/uploads/2024/07/2148574924.jpg"))
    robots = '<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    meta = SEO.PAGE_META.get(path, {})
    title = meta.get("title", title); description = meta.get("description", description)
    blocks = ([ORG_LD] if path == "/" else []) + ([ld] if ld else [])
    if not noindex:
        existing = "".join(blocks)
        blocks += [json.dumps(b, ensure_ascii=False) for b in SEO.default_ld(path, title, description, existing) + meta.get("ld", [])]
    ldjson = "".join(f'<script type="application/ld+json">{block}</script>\n' for block in blocks)
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{robots}
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Serene Med Spa">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}"><meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{og}">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&family=Noto+Serif+Display:wght@400;500&family=Oooh+Baby&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/main.css?v=%%CSSV%%">
{ldjson}{extra_head}
</head>
<body class="{body_class}">
{NAV}
<main>
{body}
</main>
{FOOTER}
{SCRIPTS}
</body>
</html>'''
    return strip_trackers(out) if (path in NO_TRACK_PATHS or path.startswith("/guides/")) else out

# ------------------------------------------------------------------ reusable blocks
def consult_form(source="serenemedspas.com"):
    return f'''<section class="tint-sand" id="consult">
  <div class="wrap band">
    <div>
      <span class="eyebrow">Get in touch</span>
      <h2>Request a complimentary consultation</h2>
      <p class="lede">In person at either location, or by video. Tell us what you&rsquo;re interested in and our team will reach out within one business day.</p>
      <p class="zf-fine">Please don&rsquo;t include private medical details in this form &mdash; we&rsquo;ll gather anything clinical securely at your visit.</p>
    </div>
    <div>
    <form class="zf" id="zf-consult" action="https://crm.zoho.com/crm/WebToLeadForm" method="POST" accept-charset="UTF-8" novalidate>
      <input type="hidden" name="xnQsjsdp" value="e5385e377b2acd984e8f99f482fa523aca74fd504e9c95efc8f36b5a40b54096">
      <input type="hidden" name="xmIwtLD" value="9f219afdcf0277dcbbad173fdabd75a85b737bcdda8af4aa1007d742d3cd723b2400a4d60636f5a7bcfe7cb9f07f7852">
      <input type="hidden" name="actionType" value="TGVhZHM=">
      <input type="hidden" name="returnURL" value="https://serenemedspas.com/thank-you/">
      <input type="hidden" name="zc_gad" id="zc_gad" value="">
      <input type="hidden" name="Lead Status" value="Not Contacted">
      <input type="hidden" name="LEADCF1" id="zf-src" value="Website form: {source}">
      <input type="text" name="aG9uZXlwb3Q" value="" tabindex="-1" autocomplete="off" class="zf-hp" aria-hidden="true">
      <div class="zf-grid">
        <div class="zf-field"><label for="zf-fn">First name</label><input type="text" id="zf-fn" name="First Name" maxlength="40" autocomplete="given-name"></div>
        <div class="zf-field"><label for="zf-ln">Last name <span>*</span></label><input type="text" id="zf-ln" name="Last Name" maxlength="80" required autocomplete="family-name"></div>
        <div class="zf-field"><label for="zf-em">Email <span>*</span></label><input type="email" id="zf-em" name="Email" maxlength="100" required autocomplete="email" inputmode="email"></div>
        <div class="zf-field"><label for="zf-ph">Phone <span>*</span></label><input type="tel" id="zf-ph" name="Phone" maxlength="30" required autocomplete="tel" inputmode="tel"></div>
        <div class="zf-field zf-full"><label for="zf-loc">Preferred location</label><select id="zf-loc" name="LEADCF3"><option value="">Choose a location</option><option value="Hudson, OH">Hudson, OH</option><option value="Barboursville, WV">Barboursville, WV</option><option value="Telehealth">Telehealth (video visit)</option></select></div>
        <div class="zf-field zf-full"><label for="zf-msg">What are you interested in?</label><textarea id="zf-msg" name="Description" rows="4" placeholder="e.g. wrinkle relaxers, a weight-management consult, Morpheus8 &hellip;"></textarea></div><p class="zf-field zf-full zf-privacy" style="margin:-4px 0 0;font-size:13px;line-height:1.45;color:#6b5a68">Please don&rsquo;t include medical details here. For health questions or medical information, use our <a href="https://form.jotform.com/262783362495064" target="_blank" rel="noopener">secure form</a>.</p>
      </div>
      <div class="zf-actions"><button type="submit" class="btn zf-btn">Request Consultation</button><span class="zf-err" id="zf-err" role="alert"></span></div>
      <p class="zf-fine">By submitting, you agree to be contacted by Serene Med Spa about your request. We never sell your information.</p>
    </form>
    <div class="zf-done" id="zf-done" hidden><h3>Thank you &mdash; we got your request.</h3><p>A member of our team will reach out within one business day. Prefer not to wait? Text <a data-txt href="sms:{HUDSON["sms"]}">{HUDSON["text"]}</a> (Hudson) or <a data-txt href="sms:{BARB["sms"]}">{BARB["text"]}</a> (Barboursville), or call <a href="tel:{HUDSON["tel"]}">{HUDSON["phone"]}</a> (Hudson) or <a href="tel:{BARB["tel"]}">{BARB["phone"]}</a> (Barboursville).</p></div>
    </div>
  </div>
</section>'''

def book_band():
    return f'''<section id="book">
  <div class="wrap">
    <div class="section-head center"><span class="eyebrow">Book online</span><h2>Choose your location</h2><p class="lede" style="margin:0 auto">Same-week appointments at both offices. Video visits for weight management and hormone care through Serene Telehealth.</p></div>
    <div class="grid g3">
      <div class="card"><span class="state" style="font-size:.74rem;letter-spacing:.2em;text-transform:uppercase;color:var(--teal-500);font-weight:600">Ohio</span><h3>Hudson</h3><p>{HUDSON["addr1"]}<br>{HUDSON["addr2"]}<br><a data-txt href="sms:{HUDSON["sms"]}">Text {HUDSON["text"]}</a><br><a href="tel:{HUDSON["tel"]}">Call {HUDSON["phone"]}</a></p><div class="actions"><a class="btn btn-sm" href="{HUDSON["book"]}" target="_blank" rel="noopener">Book Hudson</a><a class="btn btn-sm btn-outline" href="{HUDSON["site"]}">Pricing &amp; menu</a></div></div>
      <div class="card"><span class="state" style="font-size:.74rem;letter-spacing:.2em;text-transform:uppercase;color:var(--teal-500);font-weight:600">West Virginia</span><h3>Barboursville</h3><p>{BARB["addr1"]}<br>{BARB["addr2"]}<br><a data-txt href="sms:{BARB["sms"]}">Text {BARB["text"]}</a><br><a href="tel:{BARB["tel"]}">Call {BARB["phone"]}</a></p><div class="actions"><a class="btn btn-sm" href="{BARB["book"]}" target="_blank" rel="noopener">Book Barboursville</a><a class="btn btn-sm btn-outline" href="{BARB["site"]}">Pricing &amp; menu</a></div></div>
      <div class="card"><span class="state" style="font-size:.74rem;letter-spacing:.2em;text-transform:uppercase;color:var(--teal-500);font-weight:600">OH &middot; WV &middot; KY &middot; FL</span><h3>Telehealth</h3><p>Weight management, hormone therapy &amp; wellness by secure video with Dr. Robin Arora.<br><a href="tel:{TELE["tel"]}">{TELE["phone"]}</a></p><div class="actions"><a class="btn btn-sm" href="{TELE["spruce"]}" target="_blank" rel="noopener">Start a visit</a><a class="btn btn-sm btn-outline" href="/telehealth/">Learn more</a></div></div>
    </div>
  </div>
</section>'''

def page_hero(title, lede="", crumbs=None, eyebrow=""):
    c = ""
    if crumbs:
        c = '<div class="crumbs">' + " &rsaquo; ".join(f'<a href="{h}">{t}</a>' if h else t for h, t in crumbs) + '</div>'
    return f'''<section class="page-hero"><div class="wrap">{c}{f'<span class="eyebrow">{eyebrow}</span>' if eyebrow else ''}<h1>{title}</h1>{f'<p class="lede">{lede}</p>' if lede else ''}</div></section>'''


def local_specials_section(office=None):
    """Office specials right under the featured video, same data on serenemedspas.com/, /hudson/ and /barboursville/
    (local_specials.py is the single source of truth)."""
    import local_specials as _LS
    return _LS.section(office, {"hudson": HUDSON["book"], "barboursville": BARB["book"]})


def inject_local_specials(html, office):
    import local_specials as _LS
    return _LS.inject_after_video(html, office, {"hudson": HUDSON["book"], "barboursville": BARB["book"]})


def inject_deal_strip(html, office, rel=None):
    """Today's Deal of the Day bar under the header of office treatment/pricing pages (local_specials.py). rel = page path
    relative to the office site root; pages like the home page, ad landing pages and aftercare are skipped."""
    import local_specials as _LS
    if rel is not None and not _LS.strip_wanted(rel):
        return html
    return _LS.inject_deal_strip(html, office)
