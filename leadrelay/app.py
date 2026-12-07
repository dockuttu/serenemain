#!/usr/bin/env python3
"""Lead relay for serenemedspas.com (stdlib only) — Nov 9 2026.

Why: bots were posting straight to Zoho's public WebToLeadForm using the form codes they scraped from our
HTML (~60 junk "Email signup" leads a day). Now every website lead form (consult form, New Client Special
popup, Obagi pickup cart) posts to /api/lead on our own domain. This service screens the submission and
only then forwards it to Zoho, adding the Zoho form codes itself (config.json, never sent to browsers).
Once Zoho's old public form is retired, posting to Zoho directly no longer works for bots.

POST /api/lead   (application/x-www-form-urlencoded, same field names Zoho expects)
  -> real lead:  forwarded to Zoho; 303 to the form's returnURL (or 200 JSON for background fetches)
  -> bot/junk:   NOT forwarded; same response, so bots learn nothing
GET  /api/lead/health -> {"ok": true, "forwarded": n, "blocked": n}

Never logs names, emails, phones or messages — only counts and the reason a submission was blocked.
Dec 3 2026: blocked submissions are also kept (newest 500) in /data/blocked.jsonl on the server, so a real lead
that was wrongly blocked can still be found. That file is on our own VPS only; nothing is printed to the logs.
"""
import json, os, re, time, threading, urllib.parse, urllib.request, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json")))
ZOHO_URL = CFG.get("zoho_url", "https://crm.zoho.com/crm/WebToLeadForm")
XNQ, XMI = CFG["xnQsjsdp"], CFG["xmIwtLD"]
HOSTS = set(CFG.get("allowed_hosts", ["serenemedspas.com", "www.serenemedspas.com"]))
DEFAULT_RETURN = CFG.get("default_return", "https://serenemedspas.com/thank-you/")
HONEYPOT = "aG9uZXlwb3Q"
RATE_MAX, RATE_WINDOW = int(CFG.get("rate_max", 4)), int(CFG.get("rate_window_sec", 600))
MAX_BODY = 32 * 1024
STATS = {"forwarded": 0, "blocked": 0, "zoho_errors": 0}
REASONS = {}   # reason -> count since start (no personal data)
STARTED = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
LOCK = threading.Lock()
HITS = {}   # ip -> [timestamps]


def log(msg):
    print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ ") + msg, flush=True)


def host_of(url):
    try:
        return (urllib.parse.urlsplit(url).hostname or "").lower()
    except Exception:
        return ""


def rate_limited(ip):
    now = time.time()
    with LOCK:
        lst = [t for t in HITS.get(ip, []) if now - t < RATE_WINDOW]
        lst.append(now)
        HITS[ip] = lst
        if len(HITS) > 5000:                      # keep memory bounded
            for k in list(HITS)[:2500]:
                HITS.pop(k, None)
        return len(lst) > RATE_MAX


# Vendor/spam pitches that keep arriving through the contact form (Nov 29 2026: Robin asked to block them so they
# never reach Zoho or his inbox). Matched against the message + name fields, server-side, so bots that skip the
# site's JavaScript are caught too. Real client questions don't use this language.
PITCH = re.compile(
    r"(de-?identified|licens\w*[^.]{0,60}\bdata\b|\bdata\b[^.]{0,40}licens|ai research teams?|data partners|"
    r"seo\b|search (engine|results)|search rankings?|ranking issues|rank(ing)? (higher|on google)|backlink|guest post|"
    r"website (audit|design|redesign)|built a (new )?website for your|web ?developer|digital marketing agency|"
    r"lead generation|steady pipeline of|med spa partner|inquiries per month|ai receptionist|answering service|"
    r"catalogue of travel|merchant (services|cash)|business (loan|funding)|crypto|casino|free spins|"
    r"virtual assistant|bookkeeping services|used (aesthetic |medical )?equipment|serious buyer|"
    r"reply (with )?\"?(yes|demo|stop)\"?|"
    # Dec 3 2026 additions (funding/partnership pitches and "your site isn't ranking" pitches)
    r"synergy|private group|backing of businesses|business (backing|financing offer)|investors? (group|network)|"
    r"(appearing|show(ing)? up|rank\w*) (as )?(high|higher|well)? ?(on|in) google|\baudit\b|google (maps|business profile) (ranking|optimization)|"
    # Dec 4 2026: peptide wholesaler and "I reviewed your website" pitches
    r"wholesale|compounding facility|more traffic|generate (more )?(traffic|leads|conversions)|"
    r"reviewed your (web)?site|share my findings|present your brand)", re.I)
CYRILLIC = re.compile(r"[Ѐ-ӿ]")
LINK = re.compile(r"https?://|www\.|\.(online|ru|xyz|top)\b", re.I)


# Dec 3 2026: comment-spam bots paste random sentences into the contact form ("one of my hobbies is cooking.
# and when i'm cooking this works great."). A real message to a med spa almost always mentions a treatment,
# a visit, a price or a way to reach them, or asks a question. A message of 6+ words with NONE of that is blocked.
# Short messages (under 6 words) and anything with a question mark are left alone.
SPA_WORDS = re.compile(
    r"\b(botox|dysport|xeomin|daxxify|wrinkle|relaxer|neurotox|filler|lip|juvederm|radiesse|sculptra|kybella|thread|pdo|"
    r"laser|bbl|moxi|halo|ipl|photofacial|morpheus|microneedl|\brf\b|tighten|skin|face|facial|acne|scar|pigment|spots?\b|"
    r"vein|hair|tattoo|peel|hydrafacial|derma|prp|prf|ez ?gel|exosome|plasma|under ?eye|eye|wrinkle|line|aging|"
    r"weight|semaglutide|tirzepatide|glp|ozempic|wegovy|mounjaro|zepbound|lose|pounds|lbs|diet|inbody|"
    r"hormone|testosterone|estrogen|pellet|biote|menopause|libido|\bed\b|vaginal|empower|\biv\b|drip|nad|b12|vitamin|"
    r"ultherapy|coolsculpt|emsculpt|evolve|body|fat\b|cellulite|contour|sculpt|"
    r"appoint|book|schedul|consult|visit|come in|available|availab|open|hours|weekend|saturday|sunday|today|tomorrow|"
    r"price|pricing|cost|how much|\$|special|discount|offer|deal|promo|package|membership|gift card|financ|"
    r"call|text|email|phone|contact|reach|question|interested|\binfo\b|information|help|need|want|looking|"
    r"treat|procedure|service|doctor|dr\.?|nurse|provider|injector|med ?spa|spa|clinic|office|location|"
    r"came|come in|been (there|in|to)|loved|recommend|refer|friend|sister|mom\b|mother|daughter|husband|wife|results|before and after|"
    r"hudson|barboursville|huntington|ohio|west virginia|\bwv\b|\boh\b)", re.I)


# Dec 4 2026: a form-spam bot (fake names like "Kuphal", "Predovic", real people's emails) posts the same
# filler sentences over and over: "talk about surprise!!", "this product is flirty.", "The box this comes in is
# 3 yard by 6 light-year and weights 11 megaton!!", "My co-worker Fate has one of these...", "heard about this on
# X radio...". Some slipped past the check above because a word happened to contain a spa word ("Fate" -> fat,
# "spotless" -> spot, "weights" -> weight). These exact sentence shapes are blocked outright.
BOT_FILLER = re.compile(
    r"(^\s*talk about [a-z'-]+\W*$|^\s*this product is [a-z' -]{1,25}\W*$|the box this comes in is|"
    r"\bhas one of these\b|heard about this on .{1,40}\bradio\b|it only works when i'?m\b|improves my [a-z]+ by a lot|"
    r"i saw one of these in|loves to play with it|one of my hobbies is|this works (great|well)\b|"
    r"\bworks (quite|extremely|outstandingly|very|really|super) well\b|talk about [a-z'-]+!{2,})", re.I)


def message_only(desc):
    msg = re.sub(r"\[Auto-flagged:[^\]]*\]", " ", desc or "")
    return msg.split(" | Came from:")[0].strip()


def bot_filler(desc):
    return bool(BOT_FILLER.search(message_only(desc)))


def unrelated_message(desc):
    msg = re.sub(r"\[Auto-flagged:[^\]]*\]", " ", desc or "")
    msg = msg.split(" | Came from:")[0]
    words = re.findall(r"[A-Za-z']+", msg)
    if len(words) < 6 or "?" in msg:
        return False
    return not SPA_WORDS.search(msg)


def phone_reason(phone):
    d = re.sub(r"\D", "", phone or "")
    if len(d) == 10 or (len(d) == 11 and d[0] == "1"):
        return ""
    if len(d) < 10:
        return "no valid phone"
    return "non-US phone number"


def content_reason(fields):
    text = " ".join(fields.get(k, "") for k in ("First Name", "Last Name", "Description", "Company"))
    desc = fields.get("Description", "")
    if CYRILLIC.search(text):
        return "non-English script"
    if LINK.search(desc):
        return "link in message"
    if PITCH.search(text):
        return "sales/vendor pitch"
    # The website's own spam check (form-guard.js) tags suspicious content/field shapes. Until Dec 3 those still
    # went to Zoho marked Junk; now they stop here. "Submitted too fast" alone is still let through, because
    # phone autofill on the popup can be that quick for a real person.
    m = re.search(r"\[Auto-flagged: ([^\]]+)\]", desc)
    if m and "too fast" not in m.group(1):
        return "flagged by website check: " + m.group(1)
    if bot_filler(desc):
        return "bot filler text"
    if unrelated_message(desc):
        return "message unrelated to our services"
    return ""


def screen(fields, origin, referer, ip):
    """Return '' to forward, or the reason to block."""
    if fields.get(HONEYPOT, "").strip():
        return "honeypot filled"
    why = content_reason(fields)
    if why:
        return why
    src_host = host_of(origin) or host_of(referer)
    if src_host not in HOSTS:
        return "not sent from our website"
    last = fields.get("Last Name", "").strip()
    if not last:
        return "no last name"
    if last.lower() == "email signup":
        return "email-signup bot pattern"
    email = fields.get("Email", "").strip()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$", email):
        return "no valid email"
    why = phone_reason(fields.get("Phone", ""))
    if why:
        return why
    if rate_limited(ip):
        return "too many submissions from one address"
    return ""


QUAR = os.environ.get("QUARANTINE", "/data/blocked.jsonl")



def recent_blocked(n=15):
    """Times and reasons of the newest quarantined submissions, for the health check. No names, emails,
    phones or messages — only whether those fields were filled in, so we can tell a real person from a bot."""
    out = []
    try:
        with LOCK:
            lines = open(QUAR, encoding="utf-8").read().splitlines()[-n:] if os.path.exists(QUAR) else []
        for ln in reversed(lines):
            try:
                d = json.loads(ln)
            except Exception:
                continue
            out.append({"at": d.get("at", ""), "reason": d.get("reason", ""),
                        "has": "".join(c for c, k in (("F", "First Name"), ("L", "Last Name"), ("E", "Email"),
                                                      ("P", "Phone"), ("M", "Description")) if d.get(k))})
    except Exception:
        pass
    return out

def quarantine(fields, reason):
    """Keep the newest 500 blocked submissions on the server (never in the logs) so a wrongly blocked real lead
    can be recovered. Honeypot/bot-pattern hits are not kept — they are pure noise."""
    try:
        keep = {k: fields.get(k, "") for k in ("First Name", "Last Name", "Email", "Phone", "Description", "City", "returnURL")}
        line = json.dumps({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                           "reason": reason, **keep})
        with LOCK:
            old = []
            if os.path.exists(QUAR):
                old = open(QUAR, encoding="utf-8").read().splitlines()[-499:]
            with open(QUAR, "w", encoding="utf-8") as f:
                f.write("\n".join(old + [line]) + "\n")
    except Exception as e:
        log("quarantine write failed: " + type(e).__name__)


def forward(fields):
    data = {k: v for k, v in fields.items() if k not in (HONEYPOT, "xnQsjsdp", "xmIwtLD", "g-recaptcha-response")}
    data["xnQsjsdp"], data["xmIwtLD"] = XNQ, XMI
    data.setdefault("actionType", "TGVhZHM=")
    # The new Zoho form (Nov 10 2026) names the city field "Address - City"; the site still sends "City".
    if data.get("City") and not data.get("Address - City"):
        data["Address - City"] = data["City"]
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(ZOHO_URL, data=body, method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded",
                                          "User-Agent": "SereneLeadRelay/1.0"})

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(req, timeout=15) as r:
            return r.status
    except urllib.error.HTTPError as e:          # a 3xx lands here because redirects are not followed
        return e.code
    except Exception as e:
        log("zoho forward failed: " + type(e).__name__)
        return 0


class H(BaseHTTPRequestHandler):
    server_version = "SereneLeadRelay"

    def log_message(self, *a):
        pass

    def _ip(self):
        xff = self.headers.get("X-Forwarded-For", "")
        return (xff.split(",")[0].strip() if xff else self.client_address[0])

    def _send(self, code, body=b"", ctype="application/json", location=None):
        self.send_response(code)
        if location:
            self.send_header("Location", location)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        if self.path.rstrip("/") == "/api/lead/health":
            return self._send(200, json.dumps({"ok": True, **STATS, "since": STARTED, "block_reasons": REASONS,
                                               "recent_quarantined": recent_blocked()}).encode())
        return self._send(404, b'{"error":"not found"}')

    def do_POST(self):
        if self.path.split("?")[0].rstrip("/") != "/api/lead":
            return self._send(404, b'{"error":"not found"}')
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_BODY:
            return self._send(400, b'{"error":"bad request"}')
        raw = self.rfile.read(n).decode("utf-8", "replace")
        ctype = (self.headers.get("Content-Type") or "").lower()
        if "application/x-www-form-urlencoded" not in ctype and "text/plain" not in ctype:
            return self._send(415, b'{"error":"unsupported"}')
        fields = {k: v for k, v in urllib.parse.parse_qsl(raw, keep_blank_values=True)}

        ret = fields.get("returnURL", "")
        if host_of(ret) not in HOSTS:
            ret = DEFAULT_RETURN
        reason = screen(fields, self.headers.get("Origin", ""), self.headers.get("Referer", ""), self._ip())
        if reason:
            with LOCK:
                STATS["blocked"] += 1
                REASONS[reason] = REASONS.get(reason, 0) + 1
            log("blocked: " + reason)
            if reason not in ("honeypot filled", "email-signup bot pattern", "not sent from our website"):
                quarantine(fields, reason)
        else:
            status = forward(fields)
            ok = 200 <= status < 400
            with LOCK:
                STATS["forwarded" if ok else "zoho_errors"] += 1
            log(("forwarded to Zoho (%s)" if ok else "ZOHO ERROR %s - lead may be lost") % status)

        # Browsers doing a normal form post get sent to the thank-you page; background fetches get JSON.
        if "text/html" in (self.headers.get("Accept") or ""):
            return self._send(303, location=ret)
        return self._send(200, b'{"ok":true}')


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    log("lead relay listening on :%d" % port)
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
