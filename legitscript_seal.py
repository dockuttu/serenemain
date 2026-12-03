# -*- coding: utf-8 -*-
"""legitscript_seal.py - add the official LegitScript certification seal to every page footer.

    python3 legitscript_seal.py bundle/site

Serene Med Spa (serenemedspas.com) was approved by LegitScript on Dec 3 2026. LegitScript emailed the
seal code to robinaroramd@serenemedspas.com; it is used here exactly as given: their hosted image
(static.legitscript.com, not copied or resized, as LegitScript asks) linked to the public verification
page for serenemedspas.com. Runs after hipaa_badge.py and sits just below that badge.
The same file is copied into serenehudson and serenebarboursville. Idempotent.
"""
import os
import sys

SITE = sys.argv[1] if len(sys.argv) > 1 else "bundle/site"
MARKER = 'id="legitscript-seal"'

SEAL = ('<a href="https://www.legitscript.com/websites/?checker_keywords=serenemedspas.com" target="_blank" '
        'rel="noopener" title="Verify LegitScript Approval for www.serenemedspas.com" '
        'style="flex:0 0 auto;line-height:0">'
        '<img src="https://static.legitscript.com/seals/49350623.png" '
        'alt="Verify Approval for www.serenemedspas.com" width="73" height="79" loading="lazy" style="display:block;width:73px;height:79px;filter:none !important;opacity:1 !important" /></a>')

BLOCK = (
    '<div %s style="max-width:1100px;margin:14px auto 0;padding:0 20px;display:flex;'
    'gap:14px;align-items:center;color:inherit">%s'
    '<p style="margin:0;font-size:15px;font-weight:600;line-height:1.45;color:inherit">'
    '<strong>LegitScript Certified</strong> &middot; Serene Med Spa is reviewed and approved by LegitScript, '
    'the independent standard for safe, legitimate healthcare providers online &middot; '
    '<a href="https://www.legitscript.com/websites/?checker_keywords=serenemedspas.com" target="_blank" '
    'rel="noopener" style="color:inherit;text-decoration:underline">Verify our certification</a></p></div>'
) % (MARKER, SEAL)


def inject(doc):
    if MARKER in doc:
        return doc, False
    i = doc.rfind("</footer>")
    if i == -1:
        return doc, False
    return doc[:i] + BLOCK + doc[i:], True


def main():
    if not os.path.isdir(SITE):
        print("legitscript_seal: no such directory:", SITE)
        return
    done = skipped = 0
    for root, _, files in os.walk(SITE):
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(root, f)
            try:
                doc = open(p, encoding="utf-8").read()
            except Exception:
                continue
            new, changed = inject(doc)
            if changed:
                open(p, "w", encoding="utf-8").write(new)
                done += 1
            else:
                skipped += 1
    print("legitscript_seal: added to %d pages (%d skipped: already there or no footer)" % (done, skipped))


if __name__ == "__main__":
    main()
