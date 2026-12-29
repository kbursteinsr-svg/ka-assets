"""The Q Salon for Men: booking, stylist and salon page blocks (booking back on, Kris Dec 1/Dec 10 2026).

Facts (keep in sync with Squire / GBP / memory):
- Booking: Squire only, https://getsqr.co/susy-r-6 ("Book your cut" is the ask).
- Stylist: Susy, master stylist, the only chair. Photo: assets/salon/susy-shampoo-bowl* (real photo, Kris-approved
  main image; always shown bright and warm). The old AI portrait susy.jpg is NOT her and must never be used.
- Hours: Mon-Fri 8:30 AM - 2:30 PM, by appointment. Phone (941) 340-2389 (Monica answers, takes a callback request).
- Downtown Sarasota. Street address is deliberately NOT published on the site (hidden on Google/Facebook too).
- No prices here: Squire shows current prices when booking.
"""
from html import escape as _e

BOOK_URL = "https://getsqr.co/susy-r-6"
PHONE = "(941) 340-2389"
TEL = "+19413402389"
HOURS = "Monday to Friday, 8:30 AM to 2:30 PM, by appointment"
SALON_PATH = "mens-haircut-sarasota.html"
IMG = "salon/susy-shampoo-bowl"
ALT = "Susy, master stylist at The Q Salon for Men, shampooing a client at the black wash bowl in downtown Sarasota"
AREAS = ["Sarasota", "Downtown Sarasota", "Lido Key", "Siesta Key", "Longboat Key", "Lakewood Ranch"]
SERVICES = [
    ("Classic haircut", "45 minutes. A tailored cut with neck cleanup, shampoo, conditioning, scalp massage and styling."),
    ("Executive haircut", "60 minutes. A cut with a hot towel, beard and brow cleanup, shampoo, scalp massage and blow-dry."),
    ("Skin fade", "Clean, tight fades and tapers, blended by hand and lined up sharp."),
    ("Gray blending", "Natural Look Color softens gray so it looks like your own hair, not dyed."),
    ("Gentleman's facial", "Deep cleansing, exfoliation, facial massage and a cooling mask."),
    ("Kids' cuts", "Under 12. Book them back to back with your own cut."),
]

def book_btn(label="Book your cut", cls="btn btn-brass", where="body"):
    return (f'<a class="{cls}" href="{BOOK_URL}" target="_blank" rel="noopener" data-book="{where}">'
            f'{label} <span class="arr" aria-hidden="true">→</span></a>')

def photo(cls="salon-ph", lazy=True, sizes="(max-width:860px) 92vw, 520px"):
    load = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    return (f'<picture class="{cls}"><source type="image/webp" srcset="/assets/{IMG}-640.webp 640w, /assets/{IMG}.webp 1000w" sizes="{sizes}">'
            f'<img src="/assets/{IMG}.jpg" srcset="/assets/{IMG}-640.jpg 640w, /assets/{IMG}.jpg 1000w" sizes="{sizes}" '
            f'alt="{_e(ALT)}" width="1000" height="1162" {load}></picture>')

def stylist_band(h_tag="h2", eyebrow="The Q Salon for Men · Downtown Sarasota", lazy=True):
    """Main 'meet the stylist' block: real photo + copy + booking. Used on home, about and the salon page."""
    return f"""<section class="sec on-dark salon-band" id="salon"><div class="wrap salon-grid">
<figure class="salon-fig">{photo(lazy=lazy)}<figcaption>Susy at the wash bowl. Every cut ends here.</figcaption></figure>
<div class="salon-copy"><p class="eyebrow">{eyebrow}</p>
<{h_tag}>One chair. One stylist. <em>Your cut, done right.</em></{h_tag}>
<p class="lede">The Q Salon for Men is a private, one-chair men's salon in downtown Sarasota. Every appointment is with Susy, our master stylist, from the consultation to the shampoo at the bowl to the final line-up.</p>
<ul class="salon-facts">
<li><b>Stylist</b><span>Susy, master stylist. 10+ years cutting men's hair.</span></li>
<li><b>Hours</b><span>{HOURS}.</span></li>
<li><b>Services</b><span>Haircuts, skin fades, gray blending, facials and kids' cuts.</span></li>
</ul>
<div class="acts">{book_btn(where="stylist")}<a class="btn btn-line" href="tel:{TEL}" data-call="stylist">Call {PHONE}</a></div>
<p class="salon-note">Booking opens Squire, where you pick your service and time and see current prices.</p>
</div></div></section>"""

def book_strip(where="article"):
    """Compact booking strip for articles and journal pages."""
    return f"""<aside class="book-strip" aria-label="Book a haircut"><div class="wrap book-in">
<picture class="bs-ph"><source type="image/webp" srcset="/assets/salon/susy-face.webp"><img src="/assets/salon/susy-face.jpg" alt="Susy, master stylist at The Q Salon for Men" width="96" height="96" loading="lazy" decoding="async"></picture>
<div><p class="eyebrow">In Sarasota?</p><p class="bs-h">Skip the guesswork. Let Susy cut it.</p>
<p class="bs-p">The Q Salon for Men, downtown Sarasota. Mon to Fri, 8:30 to 2:30, by appointment.</p></div>
<div class="bs-acts">{book_btn(where=where)}<a class="link" href="{SALON_PATH}">About the salon</a></div>
</div></aside>"""

def salon_page_body(esc, arr):
    svc = "".join(
        f'<li><b><a class="link" href="gray-blending-sarasota.html">{_e(n)}</a></b><span>{_e(d)}</span></li>'
        if n == "Gray blending" else f'<li><b>{_e(n)}</b><span>{_e(d)}</span></li>'
        for n, d in SERVICES)
    areas = ", ".join(AREAS[:-1]) + " and " + AREAS[-1]
    return f"""<section class="page-hero"><div class="wrap"><p class="eyebrow">The Q Salon for Men · Sarasota, FL</p>
<h1>Men's haircuts in Sarasota, by appointment.</h1>
<p class="lede">A private, one-chair men's hair salon in downtown Sarasota. Haircuts, skin fades, gray blending, facials and kids' cuts, all by master stylist Susy.</p>
<div class="acts">{book_btn(where="salon-hero")}<a class="btn btn-line" href="tel:{TEL}" data-call="salon-hero">Call {PHONE}</a></div></div></section>
{stylist_band(eyebrow="Meet your stylist")}
<section class="sec" id="services"><div class="wrap split"><div><p class="eyebrow">Services</p><h2>What we do.</h2>
<p class="muted" style="margin-top:12px"><a class="link" data-service href="/book-sarasota">Compare appointments with Susy</a> before choosing a time on Squire.</p>
<div class="acts">{book_btn(cls="btn", where="services")}</div></div>
<div class="prose"><ul class="salon-facts svc">{svc}</ul></div></div></section>
<section class="sec stone"><div class="wrap split"><div><p class="eyebrow">Good to know</p><h2>Before you book.</h2></div>
<div class="prose">
<p><strong>Hours.</strong> {HOURS}. Closed Saturday and Sunday.</p>
<p><strong>Where.</strong> Downtown Sarasota. Your booking confirmation has the full address and parking details.</p>
<p><strong>Who we see.</strong> Men from {areas}, and kids under 12.</p>
<p><strong>Questions.</strong> Call or text {PHONE}. If Susy is with a client, leave your name and number and the salon will call you back.</p>
<p><strong>Not sure what to ask for?</strong> Read <a class="link" href="what-haircut-should-i-get.html">what haircut should I get</a> or <a class="link" href="haircuts-for-receding-hairline.html">haircuts for a receding hairline</a> first.</p>
</div></div></section>
<section class="sec"><div class="wrap cta-in"><div><p class="eyebrow">Book your cut</p><h2>Pick a time that works.</h2>
<p class="muted" style="margin-top:12px">Choose your service and time on Squire. It takes about a minute.</p></div>
{book_btn(cls="btn", where="salon-foot")}</div></section>"""

SALON_FAQ = [
    ("Where is The Q Salon for Men?", "In downtown Sarasota, Florida. The full address and parking details come with your booking confirmation."),
    ("What are the hours?", "Monday to Friday, 8:30 AM to 2:30 PM, by appointment only. The salon is closed on weekends."),
    ("How do I book a haircut?", "Book online through Squire at getsqr.co/susy-r-6, where you choose your service and time and see current prices. You can also call or text (941) 340-2389."),
    ("Do you cut kids' hair?", "Yes. Kids' cuts are for children under 12, and you can book them back to back with your own appointment."),
]

def salon_schema(site, org_id):
    return {"@context": "https://schema.org", "@type": "HairSalon", "@id": site + "/#salon",
            "name": "The Q Salon for Men", "url": site + "/mens-haircut-sarasota",
            "image": site + f"/assets/{IMG}.jpg", "telephone": "+1-941-340-2389", "priceRange": "$$",
            "address": {"@type": "PostalAddress", "addressLocality": "Sarasota", "addressRegion": "FL", "addressCountry": "US"},
            "areaServed": [{"@type": "City", "name": a} for a in AREAS if a != "Downtown Sarasota"],
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "08:30", "closes": "14:30"}],
            "employee": {"@type": "Person", "name": "Susy", "jobTitle": "Master stylist"},
            "potentialAction": {"@type": "ReserveAction", "target": BOOK_URL, "name": "Book your cut"},
            "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}} for n, _ in SERVICES],
            "sameAs": ["https://maps.google.com/maps?cid=5285718134082124023", "https://getsquire.com/booking/book/the-q-salon-for-men-sarasota"],
            "parentOrganization": {"@id": org_id}}

CSS = r"""
.btn-sm-b{padding:10px 18px;font-size:.86rem}
.top .book-top{margin-left:8px}@media(max-width:900px){.top .book-top{display:none}}
.mnav .m-book{display:flex;justify-content:center;margin:18px 0 4px}
.salon-band{overflow:hidden}
.salon-grid{display:grid;grid-template-columns:minmax(0,.95fr) minmax(0,1.1fr);gap:56px;align-items:center}
@media(max-width:860px){.salon-grid{grid-template-columns:1fr;gap:28px}}
.salon-fig{margin:0;position:relative}
.salon-fig picture{display:block;border:1px solid var(--brass);padding:10px;border-radius:6px}
.salon-fig img{display:block;width:100%;height:auto;border-radius:3px}
.salon-fig figcaption{margin-top:12px;font:500 .7rem/1.4 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--brass-l)}
.salon-copy h2,.salon-copy h1{color:#fff}.salon-copy h2 em,.salon-copy h1 em{color:var(--brass-l);font-style:normal}
.salon-copy .lede{margin-top:18px;color:#e9e3d8}
.salon-facts,.prose .salon-facts{list-style:none;padding:0;margin:26px 0 0;display:grid;gap:0}.prose .salon-facts{margin-top:0}
.salon-facts li{display:grid;grid-template-columns:110px 1fr;gap:16px;padding:14px 0;border-top:1px solid var(--line-d)}
.salon-facts li:last-child{border-bottom:1px solid var(--line-d)}
.salon-facts b{font:500 .72rem/1.6 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--brass-l)}
.salon-facts span{color:#e9e3d8}
.salon-facts.svc li{border-color:var(--line)}.salon-facts.svc b{color:var(--brass)}.salon-facts.svc span{color:var(--muted)}
@media(max-width:520px){.salon-facts li{grid-template-columns:1fr;gap:4px}}
.salon-note{margin-top:14px;font-size:.85rem;color:var(--muted-d)}
.book-strip{background:var(--stone-2);border-block:1px solid var(--line)}
.book-in{display:grid;grid-template-columns:96px 1fr auto;gap:22px;align-items:center;padding-block:26px}
.bs-ph img{display:block;width:96px;height:96px;object-fit:cover;border-radius:50%;border:2px solid var(--brass)}
.bs-h{font:400 1.35rem/1.2 var(--display);color:var(--navy);margin-top:4px}.bs-p{color:var(--muted);font-size:.92rem;margin-top:4px}
.bs-acts{display:flex;flex-direction:column;align-items:flex-start;gap:10px}
@media(max-width:760px){.book-in{grid-template-columns:72px 1fr}.bs-ph img{width:72px;height:72px}.bs-acts{grid-column:1/-1}}
.book-bar{display:none}
@media(max-width:900px){.book-bar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:40;align-items:center;justify-content:space-between;gap:12px;padding:10px 16px calc(10px + env(safe-area-inset-bottom,0px));background:rgba(20,32,46,.96);backdrop-filter:blur(8px);border-top:1px solid var(--brass)}
.book-bar span{color:#fff;font:400 1rem/1.2 var(--display)}.book-bar small{display:block;font:500 .62rem/1.4 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--brass-l)}
body{padding-bottom:72px}body.menu-open .book-bar{display:none}}
.foot-salon{padding-block:26px;border-bottom:1px solid var(--line-d);display:flex;flex-wrap:wrap;gap:14px 28px;align-items:center;justify-content:space-between}
.foot-salon p{color:#e9e3d8}.foot-salon b{color:#fff;font:400 1.15rem var(--display)}
"""

def mobile_bar():
    return (f'<div class="book-bar" role="region" aria-label="Book a haircut"><span>The Q Salon for Men<small>Mon to Fri · Sarasota</small></span>'
            f'{book_btn("Book your cut", "btn btn-brass btn-sm-b", "sticky-bar")}</div>')

# ---------- Gray blending service page ----------
GRAY_PATH = "gray-blending-sarasota.html"

def gray_page_body(esc, arr):
    areas = ", ".join(AREAS[:-1]) + " and " + AREAS[-1]
    return f"""<section class="page-hero"><div class="wrap"><p class="eyebrow">The Q Salon for Men · Sarasota, FL</p>
<h1>Gray blending for men in Sarasota.</h1>
<p class="lede">Gray blending softens gray instead of covering it all, so your hair still looks like your own hair. Susy does it one client at a time in a private, one-chair salon in downtown Sarasota, by appointment.</p>
<div class="acts">{book_btn(where="gray-hero")}<a class="btn btn-line" href="tel:{TEL}" data-call="gray-hero">Call {PHONE}</a></div>
<p class="muted" style="margin-top:12px"><a class="link" data-service href="/book-sarasota">Compare appointments with Susy</a> before choosing a time on Squire.</p></div></section>
{stylist_band(eyebrow="Meet your stylist")}
<section class="sec" id="what-it-is"><div class="wrap split"><div><p class="eyebrow">Gray blending</p><h2>Less gray. Still you.</h2></div>
<div class="prose">
<p><strong>What it is.</strong> Gray blending (Natural Look Color) takes the edge off gray hair rather than painting over every strand. Some gray stays, which is the point: the result reads as your natural color on a good day, not as dyed hair.</p>
<p><strong>Why not box dye?</strong> Box dye covers everything in one flat shade and grows out with a hard line at the roots. Blending keeps some gray in the mix, so regrowth is soft and there is no obvious line to chase. Our <a class="link" href="grooming-guide.html">grooming guide</a> covers the same ground, plus protecting color from the Florida sun.</p>
<p><strong>Who it suits.</strong> Men who are graying at the temples or through the top and want to look a few years fresher without anyone asking what they did. If you are also working around a <a class="link" href="haircuts-for-receding-hairline.html">receding hairline</a>, say so when you book and Susy will shape the cut to match.</p>
</div></div></section>
<section class="sec stone" id="appointment"><div class="wrap split"><div><p class="eyebrow">The appointment</p><h2>How it works.</h2>
<div class="acts">{book_btn(cls="btn", where="gray-how")}</div></div>
<div class="prose">
<p><strong>Book the service.</strong> Choose gray blending on Squire, where you pick your time and see the current price. Pair it with a <a class="link" href="{SALON_PATH}">men's haircut in Sarasota</a> so the cut and the color grow out together.</p>
<p><strong>One chair, one stylist.</strong> Every appointment is private and with Susy, from the consultation to the shampoo at the bowl to the final line-up. Tell her about any color you have used before, and about any scalp sensitivity, so she can plan around it.</p>
<p><strong>Keeping it up.</strong> Because some gray stays, blending grows out gradually instead of leaving a root line. Most men refresh it alongside a regular cut; how often depends on how fast your hair grows and how much gray you want to keep. Color-safe shampoo and a hat in strong sun help it stay natural in Florida weather.</p>
</div></div></section>
<section class="sec" id="good-to-know"><div class="wrap split"><div><p class="eyebrow">Good to know</p><h2>Before you book.</h2></div>
<div class="prose">
<p><strong>Hours.</strong> {HOURS}. Closed Saturday and Sunday.</p>
<p><strong>Where.</strong> Downtown Sarasota. Your booking confirmation has the full address and parking details.</p>
<p><strong>Who we see.</strong> Men from {areas}.</p>
<p><strong>Questions.</strong> Call or text {PHONE}. If Susy is with a client, leave your name and number and the salon will call you back.</p>
<p><strong>Not sure blending is right for you?</strong> Read <a class="link" href="what-haircut-should-i-get.html">what haircut should I get</a> first, or book a cut and ask Susy in the chair.</p>
</div></div></section>
{book_strip("gray-blending")}"""

GRAY_FAQ = [
    ("What is gray blending for men?", "Gray blending softens gray hair instead of covering it completely. Some gray stays, so the result looks like your own natural color rather than dyed hair, and it grows out without a hard root line."),
    ("How is gray blending different from box dye?", "Box dye covers everything in one flat shade and grows out with an obvious line. Blending keeps some gray in the mix, so regrowth is soft and the change is gradual."),
    ("Will gray blending look dyed?", "It is designed not to. The goal is less gray, not no gray, so the finish still looks like your hair. Tell Susy how much gray you want to keep and she will work to that."),
    ("How often do I need gray blending refreshed?", "Because it grows out gradually, most men refresh it alongside a regular haircut. How often depends on how fast your hair grows and how much gray you want to keep."),
    ("How do I book gray blending in Sarasota?", "Book online through Squire at getsqr.co/susy-r-6, where you choose your service and time and see current prices. The Q Salon for Men is a private one-chair salon in downtown Sarasota, open Monday to Friday, 8:30 AM to 2:30 PM, by appointment. You can also call or text (941) 340-2389."),
]

def gray_schema(site, org_id):
    """HairSalon node (same @id as the salon page) plus the gray blending Service it offers. No price: Squire shows current prices."""
    salon = salon_schema(site, org_id)
    salon.pop("@context", None)
    return {"@context": "https://schema.org", "@graph": [salon,
            {"@type": "Service", "@id": site + "/gray-blending-sarasota#service",
             "name": "Gray blending for men", "serviceType": "Gray blending (Natural Look Color)",
             "description": "Gray blending for men in downtown Sarasota: Natural Look Color softens gray so it looks like your own hair, not dyed. Private one-chair salon, by appointment with master stylist Susy.",
             "url": site + "/gray-blending-sarasota",
             "provider": {"@id": site + "/#salon"},
             "areaServed": [{"@type": "City", "name": a} for a in AREAS if a != "Downtown Sarasota"],
             "potentialAction": {"@type": "ReserveAction", "target": BOOK_URL, "name": "Book your cut"}}]}
