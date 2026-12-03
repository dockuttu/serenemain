#!/usr/bin/env bash
# build.sh — turn the WordPress snapshot in mirror/ into the static site in bundle/site/ (stdlib Python; idempotent)
set -euo pipefail
cd "$(dirname "$0")"
echo "==> Generate site from snapshot + templates"
python3 gen_site.py mirror bundle/site
echo "==> Images: WebP variants (generated where Pillow exists; otherwise the committed assets/webp/ set is used)"
python3 optimize_images.py bundle/site || echo "!!! optimize_images failed (continuing with committed variants)" >&2
python3 imgopt.py bundle/site
echo "==> Overlays (telehealth disclosures, 404, sitemap, robots)"
python3 overlays.py bundle/site
echo "==> Form spam guard (Zoho consult + newsletter forms)"
python3 form_guard_inject.py bundle/site || echo "!!! form_guard_inject failed (continuing)" >&2
echo "==> Text option before every Call option (Mangomint texting numbers)"
python3 add_text_links.py bundle/site || echo "!!! add_text_links failed (continuing)" >&2
echo "==> SEO polish (short titles, lazy images, right-sized logo)"
python3 seo_polish.py bundle/site || echo "!!! seo_polish failed (continuing)" >&2
echo "==> HIPAA-compliant patient forms badge in every footer"
python3 hipaa_badge.py bundle/site /privacy-practices/ || echo "!!! hipaa_badge failed (continuing)" >&2
echo "==> LegitScript certification seal in every footer (just below the HIPAA badge)"
python3 legitscript_seal.py bundle/site || echo "!!! legitscript_seal failed (continuing)" >&2
echo "==> Lead forms post to our own /api/lead relay, not Zoho directly (bot filter, Nov 9 2026)"
python3 lead_relay_rewrite.py bundle/site
echo "==> Link check"
python3 check_links.py bundle/site | tail -8 || echo "!!! WARNING: some page links are missing (see above)" >&2
if [ ! -s bundle/site/index.html ] || [ "$(wc -c < bundle/site/index.html)" -lt 5000 ]; then
  echo "!!! sanity check FAILED (homepage missing/too small)" >&2; exit 1; fi
echo "==> Paintsville (serenemedspaky.com)"
python3 paintsville/gen_site.py bundle/paintsville/site || echo "!!! paintsville build failed (continuing)" >&2
python3 hipaa_badge.py bundle/paintsville/site /privacy-policy/ || echo "!!! paintsville hipaa_badge failed (continuing)" >&2
echo "==> Build complete: $(find bundle/site -type f | wc -l) files in bundle/site/"
