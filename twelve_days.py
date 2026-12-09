"""twelve_days.py: Serene's 12 Days of Christmas, Dec 13-24, 2026 (Robin approved Dec 5, 2026).

One deal a day at both offices, open to everyone (not limited to one buyer). Buy it on its day; book the treatment any
time through March 31, 2027. While it runs, the Deal of the Day is paused (deals_data/deals_dec2026.json "paused").

Used by: local_specials.py (home-page card, Dec 6-24) and pages_custom.specials() (/specials/#twelve-days).
Staff copy: serenestaff docs/01 Pricing/12 Days of Christmas 2026 (staff sheet).
"""
GIFT = "https://clients.mangomint.com/gift-cards/serenemedspa"
SHOW_FROM, START, END = "2026-12-06", "2026-12-13", "2026-12-24"
USE_BY = "March 31, 2027"

# (date, short day label, deal, regular/detail line, link)
DAYS = [
    ("2026-12-13", "Sun Dec 13", "$250 gift card for $200", "Double the holiday bonus, one day only", GIFT),
    ("2026-12-14", "Mon Dec 14", "Wrinkle relaxer $9 a unit", "Any wrinkle relaxer we carry, one day only", "/specials/#twelve-days"),
    ("2026-12-15", "Tue Dec 15", "Lip filler, full syringe $425", "Regularly $500", GIFT),
    ("2026-12-16", "Wed Dec 16", "HydraFacial $119", "Regularly $149", GIFT),
    ("2026-12-17", "Thu Dec 17", "20% off all Obagi skincare", "In-office purchases", "/specials/#twelve-days"),
    ("2026-12-18", "Fri Dec 18", "30% off laser hair removal packages", "Any area, any package", "/specials/#twelve-days"),
    ("2026-12-19", "Sat Dec 19", "Microneedling with PRP $249", "Regularly $299", GIFT),
    ("2026-12-20", "Sun Dec 20", "Tattoo removal: 6 sessions for the price of 4", "Same tattoo, any size", "/specials/#twelve-days"),
    ("2026-12-21", "Mon Dec 21", "2 vials of Sculptra $1,250", "Regularly $1,400", GIFT),
    ("2026-12-22", "Tue Dec 22", "EvolveX series of 6 $599", "Regularly $799", GIFT),
    ("2026-12-23", "Wed Dec 23", "IV vitamin drip $79", "Regularly $99", GIFT),
    ("2026-12-24", "Thu Dec 24", "Free lip flip with any wrinkle relaxer treatment", "A $80 value", "/specials/#twelve-days"),
]

FINE = (f"Each deal is good only on its day, at both our Hudson, OH and Barboursville, WV offices. Lock it in on that day by "
        f"booking, calling, texting or prepaying, then have your treatment any time through {USE_BY}. Treatment is provided only "
        "if it&rsquo;s right for you after your consultation with our provider. Can&rsquo;t be combined with another discount. "
        "Gift cards never expire.")


def card_items():
    """Home-page card lines; local_specials JS marks today (ls-today) and past days (ls-past) by data-d."""
    return [f'<span data-d="{d}"><strong>{lbl}:</strong> {deal}</span>' for d, lbl, deal, _sub, _href in DAYS]


def offer():
    return {"id": "twelve-days", "offices": ["hudson", "barboursville"], "from": SHOW_FROM, "until": END,
            "eyebrow": "December 13&ndash;24 &middot; a new deal every day", "title": "12 Days of Christmas",
            "items": card_items(),
            "note": f"Buy on the day, use by {USE_BY} &middot; both offices",
            "buttons": [("See all 12 deals", "/specials/#twelve-days"), ("Book Now", "BOOK")]}


def block(book_hudson, book_barb):
    rows = "".join(
        f'<li data-d="{d}"><span class="td-day">{lbl}</span><strong>{deal}</strong><span class="td-sub">{sub}</span>' +
        (f'<a class="td-buy" href="{h}" target="_blank" rel="noopener">Prepay online</a>' if h == GIFT else '') +
        f'<span class="td-flag">Today</span></li>' for d, lbl, deal, sub, h in DAYS)
    return f'''
<section class="tint-sand" id="twelve-days" data-from="{SHOW_FROM}" data-until="{END}" style="display:none"><div class="wrap">
  <style>
  #twelve-days .section-head p{{font-size:1.15rem;font-weight:500;color:#1d2b2f}}
  #twelve-days ol{{list-style:none;margin:0 auto;padding:0;max-width:860px;display:grid;gap:12px}}
  #twelve-days li{{display:grid;grid-template-columns:130px 1fr;gap:2px 18px;align-items:baseline;background:#fff;border-radius:14px;padding:16px 20px;border-left:6px solid var(--sage);position:relative}}
  #twelve-days .td-day{{grid-row:span 2;font-family:Poppins,sans-serif;font-weight:700;font-size:1.05rem;color:var(--teal-900)}}
  #twelve-days li strong{{font-size:1.2rem;font-weight:700;color:#10262b}}
  #twelve-days .td-sub{{font-size:1rem;font-weight:500;color:#2f3d41}}
  #twelve-days .td-flag{{display:none;position:absolute;right:14px;top:14px;background:#c0392b;color:#fff;font-size:.72rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;border-radius:30px;padding:4px 10px}}
  #twelve-days li.td-today{{border-left-color:#c0392b;box-shadow:0 6px 22px rgba(0,0,0,.08)}}
  #twelve-days li.td-today .td-flag{{display:block}}
  #twelve-days li.td-past{{opacity:.45}}
  #twelve-days .td-buy{{grid-column:2;justify-self:start;margin-top:6px;font-weight:700;color:var(--teal-700);text-decoration:underline}}
  #twelve-days .fine{{max-width:860px;margin:22px auto 0;font-size:1rem;font-weight:500;color:#2f3d41}}
  #twelve-days .actions{{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:22px}}
  @media (max-width:560px){{#twelve-days li{{grid-template-columns:1fr}}#twelve-days .td-day{{grid-row:auto}}#twelve-days .td-flag{{position:static;display:none;justify-self:start;margin-top:6px}}#twelve-days li.td-today .td-flag{{display:inline-block}}}}
  </style>
  <div class="section-head reveal"><span class="eyebrow">Hudson &amp; Barboursville &middot; December 13&ndash;24</span><h2>12 Days of Christmas</h2>
    <p style="max-width:720px;margin:10px auto 0">A new deal every day for twelve days, at both offices. Grab it on its day, then come in any time through {USE_BY}.</p></div>
  <ol>{rows}</ol>
  <p class="fine">{FINE}</p>
  <div class="actions"><a class="btn" href="{book_hudson}" target="_blank" rel="noopener">Book Hudson</a><a class="btn" href="{book_barb}" target="_blank" rel="noopener">Book Barboursville</a><a class="btn btn-outline" href="{GIFT}" target="_blank" rel="noopener">Buy a gift card</a></div>
  <script>(function(){{try{{var s=document.getElementById("twelve-days");var t=new Intl.DateTimeFormat("en-CA",{{timeZone:"America/New_York"}}).format(new Date());
    if(t<s.dataset.from||t>s.dataset.until)return;s.style.display="";
    s.querySelectorAll("li[data-d]").forEach(function(li){{var d=li.getAttribute("data-d");if(d===t)li.classList.add("td-today");else if(d<t)li.classList.add("td-past");}});}}catch(e){{}}}})();</script>
</div></section>'''


def paused_dotd_note():
    """Shown on /deal-of-the-day/ while the Deal of the Day is paused."""
    return ('<div class="card dotd" style="grid-column:1/-1;text-align:center"><span class="eyebrow">December 13&ndash;24</span>'
            '<h3>Deal of the Day is taking a break for our 12 Days of Christmas</h3>'
            '<p class="covers">A new deal every day at both offices, and anyone can get it. '
            '<a href="/specials/#twelve-days">See today&rsquo;s deal</a>.</p></div>')
