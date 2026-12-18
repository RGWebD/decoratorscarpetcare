# -*- coding: utf-8 -*-
"""Static site generator for Decorator's Carpet Care, Inc."""
import os, re, json, shutil, html as H
from data import (
    BASE_URL, REPO_SLUG, BIZ, FACILITIES, HERO_PASSES,
    SERVICES, GOOGLE_REVIEWS, CLIENT_TESTIMONIALS, GALLERY
)

ROOT = "/workspace/decoratorscarpetcare"
SITE = os.path.join(ROOT, "site")
SRC = os.path.join(ROOT, "src")
os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)

shutil.copy2(os.path.join(SRC, "styles.css"), os.path.join(SITE, "assets", "styles.css"))
shutil.copy2(os.path.join(SRC, "script.js"), os.path.join(SITE, "assets", "script.js"))

# Distinct home-page service card images so zero photos repeat on index.html
HOME_SVC_IMG = {
    "carpet-cleaning.html": ("assets/img/office-corridor.webp", "Long commercial office corridor carpet freshly cleaned"),
    "upholstery-panels.html": ("assets/img/office-reception.webp", "Commercial office waiting room with clean upholstered seating and carpet"),
    "tile-grout.html": ("assets/img/tile-restored-grout.webp", "Restored ceramic tile floor with bright clean grout lines"),
    "home-care.html": ("assets/img/plush-home-carpet.webp", "Freshly cleaned plush beige residential carpet"),
}

# 4 unique slides for Home Floor-Pass Viewer (zero overlap with HOME_SVC_IMG or Before/After)
# Pass 01 must be carpet to match the "Saving Carpets Since 1981" headline (Reese, Dec 18 2026).
_HOME_ORDER = [
    "assets/img/office-carpet-desk.webp",   # sharpest carpet job (1500x2000 source)
    "assets/img/carpet-wand-lines.webp",
    "assets/img/tile-waterline.webp",
    "assets/img/tile-extractor-pass.webp",
]
_BY_IMG = {p["img"]: p for p in HERO_PASSES}
HOME_PASSES = [_BY_IMG[k] for k in _HOME_ORDER]
for idx, p in enumerate(HOME_PASSES, 1):
    p = dict(p)
    p["code"] = f"PASS 0{idx} / 0{len(HOME_PASSES)}"
    HOME_PASSES[idx - 1] = p

def esc(s): return H.escape(str(s), quote=True)

def odo_html(val, label):
    cols = []
    for ch in str(val):
        if ch.isdigit():
            digits = "".join(f"<span>{d}</span>" for d in range(10))
            cols.append(f'<span class="odo-col" data-d="{ch}" aria-hidden="true"><span class="odo-strip">{digits}</span></span>')
        else:
            cols.append(f'<span aria-hidden="true">{esc(ch)}</span>')
    return f'<div class="odo"><span class="sr">{esc(val)} {esc(label)}</span>{"".join(cols)}</div>'

def local_business_ld():
    return {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "@id": BASE_URL + "#business",
        "name": BIZ["name"],
        "url": BASE_URL,
        "telephone": "+1-904-215-9288",
        "email": BIZ["email"],
        "foundingDate": "1981",
        "image": BASE_URL + "assets/img/og-image.jpg",
        "description": "Commercial and residential carpet cleaning, office seating and fabric panel cleaning, and ceramic tile and grout cleaning in Orange Park and the Jacksonville metro area since 1981.",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "1335 Kingsley Ave #203",
            "addressLocality": "Orange Park",
            "addressRegion": "FL",
            "postalCode": "32073",
            "addressCountry": "US",
        },
        "areaServed": [
            {"@type": "City", "name": "Orange Park"},
            {"@type": "City", "name": "Jacksonville"},
            {"@type": "AdministrativeArea", "name": "Clay County"},
            {"@type": "AdministrativeArea", "name": "Duval County"},
        ],
        "sameAs": [BIZ["maps_url"]],
        "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "5.0",
            "reviewCount": str(BIZ["review_count"]),
        },
        "review": [
            {
                "@type": "Review",
                "author": {"@type": "Person", "name": r["author"]},
                "reviewRating": {"@type": "Rating", "ratingValue": str(r["stars"]), "bestRating": "5"},
                "reviewBody": r["text"],
            }
            for r in GOOGLE_REVIEWS
        ],
    }

def breadcrumb_ld(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": BASE_URL + ("" if slug == "index.html" else slug)}
            for i, (name, slug) in enumerate(items, 1)
        ],
    }

def header_html(cur, prefix=""):
    def nav_a(slug, label):
        aria = ' aria-current="page"' if cur == slug else ''
        return f'<a href="{prefix}{slug}"{aria}>{esc(label)}</a>'
    dd_items = "".join(
        f'<a href="{prefix}{s["slug"]}"><span class="dd-n">{s["num"]}</span>{esc(s["short"])}</a>'
        for s in SERVICES
    )
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="scroll-rail" aria-hidden="true"><div class="scroll-rail-fill"></div></div>
<header class="hdr">
  <div class="wrap hdr-in">
    <a class="brand" href="{prefix}index.html" aria-label="{esc(BIZ['name'])} Home">
      <img src="{prefix}assets/brand/emblem-skyline.svg" alt="" width="44" height="44">
      <span class="brand-tx">
        <span class="brand-name">Decorator's Carpet Care</span>
        <span class="brand-sub">Est. 1981 · Orange Park &amp; Jacksonville</span>
      </span>
    </a>
    <nav class="nav" aria-label="Main navigation">
      {nav_a("index.html", "Home")}
      <div class="has-dd">
        <button class="dd-trig" type="button" aria-expanded="false" aria-controls="svc-dd">
          Services
          <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M5.5 7.5L10 12l4.5-4.5" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg>
        </button>
        <div class="dd-menu" id="svc-dd" hidden>{dd_items}</div>
      </div>
      {nav_a("why-us.html", "Why a Specialist")}
      {nav_a("gallery.html", "Gallery")}
      {nav_a("reviews.html", "Reviews")}
      {nav_a("contact.html", "Contact")}
    </nav>
    <div class="hdr-ctas">
      <a class="btn ghost sm" href="{prefix}contact.html#inspection-tool">Free Inspection</a>
      <a class="btn call sm" href="{BIZ['phone_href']}">Call {BIZ['phone_display']}</a>
      <button class="burger" id="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mnav">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      </button>
    </div>
  </div>
</header>
<nav class="mnav" id="mnav" aria-label="Mobile navigation" hidden>
  <a href="{prefix}index.html">Home</a>
  <a class="sub" href="{prefix}carpet-cleaning.html">01 · Carpet Cleaning &amp; Maintenance</a>
  <a class="sub" href="{prefix}upholstery-panels.html">02 · Office Seating &amp; Fabric Panels</a>
  <a class="sub" href="{prefix}tile-grout.html">03 · Ceramic Tile &amp; Grout</a>
  <a class="sub" href="{prefix}home-care.html">04 · Home Care Services</a>
  <a href="{prefix}why-us.html">Why Choose a Specialist</a>
  <a href="{prefix}gallery.html">Project Floor Log (Gallery)</a>
  <a href="{prefix}reviews.html">Client Reviews</a>
  <a href="{prefix}contact.html">Contact &amp; Free Inspection</a>
  <div class="mnav-ctas">
    <a class="btn pri lg" href="{BIZ['phone_href']}">Call {BIZ['phone_display']}</a>
    <a class="btn ghost lg" href="{prefix}contact.html#inspection-tool">Request Free Inspection</a>
  </div>
</nav>'''

def footer_html(prefix=""):
    svc_links = "".join(f'<li><a href="{prefix}{s["slug"]}">{esc(s["title"])}</a></li>' for s in SERVICES)
    return f'''<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="{prefix}index.html">
          <img src="{prefix}assets/brand/emblem-skyline.svg" alt="" width="44" height="44">
          <span class="brand-tx">
            <span class="brand-name">Decorator's Carpet Care, Inc.</span>
            <span class="brand-sub">Saving Carpets Since 1981</span>
          </span>
        </a>
        <p style="margin:14px 0 0;max-width:36ch;font-size:14.5px;color:rgba(255,255,255,.72)">
          Commercial and residential carpet cleaning, office seating &amp; fabric panels, and ceramic tile &amp; grout restoration serving Orange Park and the Jacksonville metro area.
        </p>
      </div>
      <div>
        <h3>Services</h3>
        <ul>{svc_links}</ul>
      </div>
      <div>
        <h3>Company</h3>
        <ul>
          <li><a href="{prefix}why-us.html">Why Choose a Specialist</a></li>
          <li><a href="{prefix}gallery.html">Project Floor Log</a></li>
          <li><a href="{prefix}reviews.html">5.0 Google Reviews</a></li>
          <li><a href="{prefix}contact.html">Free On-Site Inspection</a></li>
        </ul>
      </div>
      <div>
        <h3>Contact</h3>
        <ul>
          <li><a href="{BIZ['phone_href']}" style="color:#58e3f5;font-weight:700">{BIZ['phone_display']}</a></li>
          <li><a href="mailto:{BIZ['email']}">{BIZ['email']}</a></li>
          <li>{esc(BIZ['owner'])}, Owner</li>
          <li>Mailing: {esc(BIZ['mailing_address'])}</li>
          <li>{esc(BIZ['po_box'])}</li>
        </ul>
      </div>
    </div>
    <div class="foot-bot">
      <span>© 2026 {esc(BIZ['name'])} All rights reserved.</span>
      <span>Serving {esc(BIZ['city_region'])} · By Appointment</span>
    </div>
  </div>
</footer>
<div class="mbar" aria-label="Quick actions">
  <a class="btn pri sm" href="{BIZ['phone_href']}">Call {BIZ['phone_display']}</a>
  <a class="btn ghost sm" href="{prefix}contact.html#inspection-tool">Free Inspection</a>
</div>
<div class="demo-pill" id="demo-pill">
  <span>Design preview by RGWebD</span>
  <button type="button" aria-label="Dismiss preview notice">×</button>
</div>'''

def cta_band(title, sub, ghost_word="SINCE 1981", prefix=""):
    return f'''<section class="cta-band">
  <div class="cta-ghost" aria-hidden="true">{esc(ghost_word)}</div>
  <div class="wrap cta-in">
    <div class="cta-copy" data-r>
      <div class="kicker" style="color:#58e3f5">No Cost · No Obligation</div>
      <h2>{esc(title)}</h2>
      <p>{esc(sub)}</p>
    </div>
    <div class="cta-btns" data-r>
      <a class="btn pri lg" href="{BIZ['phone_href']}">Call {BIZ['phone_display']}</a>
      <a class="btn ghost lg" href="{prefix}contact.html#inspection-tool">Request Free Sample Clean</a>
    </div>
  </div>
</section>'''

def ba_slider_html(title="Pull the Extraction Pass", kicker="Real Tile & Grout Proof"):
    return f'''<section class="sec dk2">
  <div class="wrap ba-grid">
    <div data-r>
      <div class="kicker">{esc(kicker)}</div>
      <h2 class="h2">{esc(title)}</h2>
      <p class="lead">Drag the extraction bar across this real ceramic tile floor to compare years of mop-bucket buildup against our multi-step cleaning and high-pressure extraction rinse.</p>
      <div style="margin-top:24px;display:flex;flex-wrap:wrap;gap:12px">
        <a class="btn pri" href="tile-grout.html">Explore Tile &amp; Grout Care</a>
        <a class="btn ghost" href="{BIZ['phone_href']}">Call {BIZ['phone_display']}</a>
      </div>
    </div>
    <div class="ba-box" data-ba data-r>
      <div class="ba-stage">
        <img src="assets/img/tile-before.webp" alt="Ceramic tile and grout floor before high-pressure extraction cleaning" width="1400" height="520" loading="lazy">
        <div class="ba-after-wrap">
          <img src="assets/img/tile-after.webp" alt="The same ceramic tile and grout floor after Decorator's Carpet Care high-pressure extraction cleaning" width="1400" height="520" loading="lazy">
        </div>
        <div class="ba-handle" aria-hidden="true"><div class="ba-knob">⇄</div></div>
      </div>
      <div class="ba-controls">
        <span class="ba-status">EXTRACTED: 54%</span>
        <label class="sr" for="ba-rng">Compare before and after cleaning</label>
        <input id="ba-rng" class="ba-range" type="range" min="4" max="96" value="54">
        <button class="pv-btn ba-demo" type="button">Run Demo Pass</button>
      </div>
    </div>
  </div>
</section>'''

def inspection_tool_html(bg="sand"):
    props = ["Commercial Office", "Church / Campus", "Medical / Retail", "School / Government", "Residential Home"]
    surfs = [
        "Carpet Cleaning & Maintenance",
        "Office Seating & Fabric Panels",
        "Ceramic Tile & Grout",
        "Grout Sealing",
        "Home Furniture / Area Rugs",
    ]
    prop_btns = "".join(
        f'<button type="button" class="pill{" on" if i==0 else ""}" data-prop="{esc(p)}" aria-pressed="{"true" if i==0 else "false"}">{esc(p)}</button>'
        for i, p in enumerate(props)
    )
    surf_btns = "".join(
        f'<button type="button" class="pill{" on" if i==0 else ""}" data-surf="{esc(s)}" aria-pressed="{"true" if i==0 else "false"}">{esc(s)}</button>'
        for i, s in enumerate(surfs)
    )
    return f'''<section class="sec {bg}" id="inspection-tool">
  <div class="wrap">
    <div data-r>
      <div class="kicker">Free On-Site Inspection &amp; Sample Clean</div>
      <h2 class="h2">Build Your Inspection Ticket</h2>
      <p class="lead">We will come to your business, facility, or home for a detailed inspection—and even clean a small area of special concern at no cost and no obligation so our work speaks for itself.</p>
    </div>
    <div class="tool-grid" data-r>
      <div class="tool-panel">
        <div class="tool-grp">
          <span class="tool-lbl">1 · Select Property Type</span>
          <div class="pill-row">{prop_btns}</div>
        </div>
        <div class="tool-grp">
          <span class="tool-lbl">2 · Select Surfaces Needed</span>
          <div class="pill-row">{surf_btns}</div>
        </div>
        <div class="tool-grp" style="margin-bottom:0">
          <label class="tool-lbl" for="it-notes">3 · Area Size or Concern Spots (Optional)</label>
          <input class="tool-input" id="it-notes" type="text" placeholder="e.g., 2nd floor lobby carpet, coffee spills, or restroom tile & grout">
        </div>
      </div>
      <div class="ticket" aria-live="polite">
        <div class="ticket-h">
          <span class="ticket-id">DCC INSPECTION TICKET</span>
          <span class="ticket-fee">$0 · NO OBLIGATION</span>
        </div>
        <div class="ticket-rows">
          <div class="ticket-row"><span>Property</span><strong id="tk-prop">Commercial Office</strong></div>
          <div class="ticket-row"><span>Services</span><strong id="tk-surf">Carpet Cleaning &amp; Maintenance</strong></div>
          <div class="ticket-row"><span>Includes</span><strong>On-site walkthrough + sample clean</strong></div>
          <div class="ticket-row"><span>Contact</span><strong>Stan Kowalski · {BIZ['phone_display']}</strong></div>
        </div>
        <div class="ticket-ctas">
          <a class="btn pri lg" id="tk-mail" href="mailto:{BIZ['email']}">Email Stan This Ticket</a>
          <a class="btn ghost lg" href="{BIZ['phone_href']}">Or Call {BIZ['phone_display']}</a>
        </div>
      </div>
    </div>
  </div>
</section>'''

def page_shell(slug, title, desc, body, schemas, prefix=""):
    canon = BASE_URL + ("" if slug == "index.html" else slug)
    ld_tags = "".join(
        f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n'
        for s in schemas
    )
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{esc(canon)}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{esc(canon)}">
  <meta property="og:image" content="{BASE_URL}assets/img/og-image.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <meta name="twitter:image" content="{BASE_URL}assets/img/og-image.jpg">
  <link rel="icon" type="image/svg+xml" href="{prefix}assets/brand/favicon.svg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700;800&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{prefix}assets/styles.css">
  {ld_tags}
</head>
<body>
{header_html(slug, prefix=prefix)}
<main id="main">
{body}
</main>
{footer_html(prefix=prefix)}
<script src="{prefix}assets/script.js" defer></script>
</body>
</html>'''

def write_page(slug, html_str):
    with open(os.path.join(SITE, slug), "w", encoding="utf-8") as f:
        f.write(html_str)

# ==================== 1. HOMEPAGE (index.html) ====================
slides_html = "".join(
    f'<img class="pv-slide{" active" if i==0 else ""}" src="{p["img"]}" alt="{esc(p["alt"])}" width="1200" height="900" data-code="{esc(p["code"])}" data-label="{esc(p["label"])}" loading="{"eager" if i==0 else "lazy"}"{" fetchpriority=\"high\"" if i==0 else ""}>'
    for i, p in enumerate(HOME_PASSES)
)
mq_items = "".join(f'<span class="mq-item">{esc(f)}</span>' for f in FACILITIES)
svc_cards = "".join(
    f'''<article class="svc-card" data-r>
      <div class="svc-img"><img src="{HOME_SVC_IMG[s['slug']][0]}" alt="{esc(HOME_SVC_IMG[s['slug']][1])}" width="1200" height="900" loading="lazy"></div>
      <div class="svc-body">
        <span class="svc-num">SERVICE {s['num']}</span>
        <h3>{esc(s['title'])}</h3>
        <p>{esc(s['summary'])}</p>
        <a class="svc-link" href="{s['slug']}">Explore {esc(s['short'])} →</a>
      </div>
    </article>'''
    for s in SERVICES
)
home_revs = "".join(
    f'''<article class="rev-card" data-r>
      <p class="rev-q">“{esc(r['text'])}”</p>
      <div class="rev-meta">
        <div>
          <div class="rev-name">{esc(r['author'])}</div>
          <div class="rev-role">{esc(r['role'])}</div>
        </div>
        <span class="stars" aria-label="5 out of 5 stars">★★★★★</span>
      </div>
    </article>'''
    for r in [GOOGLE_REVIEWS[0], GOOGLE_REVIEWS[1], CLIENT_TESTIMONIALS[0], CLIENT_TESTIMONIALS[1]]
)

home_body = f'''<div class="pass-intro" id="pass-intro" hidden aria-hidden="true">
  <div class="pass-intro-in">
    <img src="assets/brand/seal-1981.svg" alt="" width="84" height="84">
    <span class="pass-intro-kicker">Decorator's Carpet Care, Inc.</span>
    <span class="pass-intro-title">Saving Carpets Since 1981</span>
    <span class="pass-intro-skip">Click or press any key to skip</span>
  </div>
</div>
<div class="pass-intro-wand" id="pass-intro-wand" hidden aria-hidden="true"></div>

<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <div class="kicker">Orange Park &amp; Jacksonville Metro · Est. 1981</div>
      <h1 class="hero-h1">
        <span class="sr">Decorator's Carpet Care, Inc. — Commercial and Residential Carpet, Upholstery, and Ceramic Tile &amp; Grout Cleaning in Orange Park and Jacksonville, FL</span>
        <span aria-hidden="true">Saving Carpets <span class="acc">Since 1981.</span></span>
      </h1>
      <p class="hero-tag">No one cleans commercial carpet better—and we bring that same standard into Jacksonville homes.</p>
      <p class="hero-sub">Specializing in soil-crystallizing carpet care, office seating &amp; fabric cubicle panels, and high-pressure ceramic tile &amp; grout restoration. Call for a free on-site inspection and sample clean.</p>
      <div class="hero-ctas">
        <a class="btn pri lg" href="{BIZ['phone_href']}">Call {BIZ['phone_display']}</a>
        <a class="btn ghost lg" href="#inspection-tool">Free Inspection &amp; Sample Clean</a>
      </div>
      <div class="trust-tag">
        <span class="stars" aria-hidden="true">★★★★★</span>
        <strong>5.0 Rating</strong>
        <span>(37 Google Reviews)</span>
        <span class="trust-sep" aria-hidden="true"></span>
        <span class="trust-mono">Commercial &amp; Home Care</span>
      </div>
    </div>

    <div class="pass-viewer" id="pass-viewer" role="region" aria-roledescription="carousel" aria-label="Recent floor restoration passes">
      <img class="pv-seal" src="assets/brand/seal-1981.svg" alt="Saving Carpets Since 1981" width="82" height="82">
      <div class="pv-bar">
        <span class="pv-live"><span class="pv-dot" aria-hidden="true"></span>LIVE FLOOR PASS LOG</span>
        <span>JACKSONVILLE METRO</span>
      </div>
      <div class="pv-stage">
        {slides_html}
        <div class="pv-wand" aria-hidden="true"></div>
      </div>
      <div class="pv-foot">
        <div class="pv-meta" aria-live="polite">
          <span class="pv-code">{esc(HOME_PASSES[0]['code'])}</span>
          <span class="pv-name">{esc(HOME_PASSES[0]['label'])}</span>
        </div>
        <div class="pv-ctrl">
          <button class="pv-btn" id="pv-prev" type="button" aria-label="Previous pass">◀ PREV</button>
          <button class="pv-btn" id="pv-next" type="button" aria-label="Next pass">NEXT ▶</button>
        </div>
      </div>
    </div>
  </div>
</section>

<div class="mq-wrap" aria-label="Facilities we serve">
  <div class="mq-track">{mq_items}{mq_items}</div>
</div>

<section class="sec dk">
  <div class="wrap">
    <div class="stats-grid">
      <div class="stat-card" data-r>
        {odo_html("1981", "Year founded")}
        <div class="stat-lbl">In Business Since</div>
        <div class="stat-sub">Decades of specialized commercial and residential floor care.</div>
      </div>
      <div class="stat-card" data-r>
        {odo_html("5.0", "Google rating")}
        <div class="stat-lbl">Google Star Rating</div>
        <div class="stat-sub">Every review earned through honest assessments and thorough work.</div>
      </div>
      <div class="stat-card" data-r>
        {odo_html("37", "Google reviews")}
        <div class="stat-lbl">Verified Google Reviews</div>
        <div class="stat-sub">Trusted by office towers, churches, medical offices, and homeowners.</div>
      </div>
      <div class="stat-card" data-r>
        {odo_html("$0", "On-site inspection cost")}
        <div class="stat-lbl">Inspection &amp; Sample Clean</div>
        <div class="stat-sub">No cost and no obligation—we believe our work speaks for itself.</div>
      </div>
    </div>
  </div>
</section>

<section class="sec ivory">
  <div class="wrap">
    <div data-r>
      <div class="kicker">Focused Specialization</div>
      <h2 class="h2">Select Your Surface</h2>
      <p class="lead">Instead of spreading thin across general janitorial chores, Decorator's Carpet Care focuses exclusively on deep floor, upholstery, and grout restoration.</p>
    </div>
    <div class="svc-grid">{svc_cards}</div>
  </div>
</section>

{ba_slider_html()}

<section class="sec sand">
  <div class="wrap">
    <div data-r>
      <div class="kicker">How a Visit Works</div>
      <h2 class="h2">The 4-Pass Inspection Protocol</h2>
      <p class="lead">From your first walkthrough to long-term maintenance, every step is designed to keep your carpets, seating, and tile looking their best.</p>
    </div>
    <div class="steps">
      <article class="step">
        <div class="step-n">PASS 01</div>
        <h3>Detailed On-Site Inspection</h3>
        <p>We walk your business, facility, or home to evaluate traffic lanes, recurring spots, upholstery, and grout conditions.</p>
      </article>
      <article class="step">
        <div class="step-n">PASS 02</div>
        <h3>Free Sample Clean</h3>
        <p>If there is a small area of special concern, we can clean it right then at no cost so you see real results before deciding.</p>
      </article>
      <article class="step">
        <div class="step-n">PASS 03</div>
        <h3>Crystallizing &amp; Extraction</h3>
        <p>We apply our soil-crystallizing spill treatment or high-pressure tile extraction rinse—leaving no sticky residue or mess behind.</p>
      </article>
      <article class="step">
        <div class="step-n">PASS 04</div>
        <h3>Long-Term Maintenance</h3>
        <p>We build a practical care schedule around your staff and calendar so carpets stay clean longer between visits.</p>
      </article>
    </div>
  </div>
</section>

<section class="sec dk">
  <div class="wrap">
    <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:18px;flex-wrap:wrap" data-r>
      <div>
        <div class="kicker">Client Inspection Logs</div>
        <h2 class="h2">What Property Managers &amp; Homeowners Say</h2>
      </div>
      <a class="btn ghost" href="reviews.html">Read All Reviews →</a>
    </div>
    <div class="rev-grid">{home_revs}</div>
  </div>
</section>

{inspection_tool_html("ivory")}

{cta_band("See What One Clean Pass Does on Your Own Floor", "Call Stan Kowalski at (904) 215-9288 for your free, no-obligation inspection and sample clean anywhere in the Jacksonville metro area.")}
'''

write_page(
    "index.html",
    page_shell(
        "index.html",
        "Decorator's Carpet Care, Inc. | Commercial & Home Carpet, Upholstery & Tile Cleaning in Orange Park, FL",
        "Commercial and residential carpet cleaning, office seating & fabric panel cleaning, and ceramic tile & grout restoration in Orange Park & Jacksonville, FL since 1981. Call (904) 215-9288.",
        home_body,
        [local_business_ld()],
    ),
)

# ==================== 2. FOUR SERVICE PAGES ====================
for svc in SERVICES:
    other_svcs = "".join(
        f'''<article class="svc-card" data-r>
          <div class="svc-body">
            <span class="svc-num">SERVICE {o['num']}</span>
            <h3>{esc(o['title'])}</h3>
            <p>{esc(o['summary'])}</p>
            <a class="svc-link" href="{o['slug']}">Explore {esc(o['short'])} →</a>
          </div>
        </article>'''
        for o in SERVICES if o["slug"] != svc["slug"]
    )
    inc_li = "".join(f'<li>{esc(x)}</li>' for x in svc["included"])
    faq_html = "".join(
        f'<details class="faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>'
        for q, a in svc["faqs"]
    )
    extra_ba = ba_slider_html("Compare Before & After Extraction", "High-Pressure Tile & Grout Proof") if svc["slug"] == "tile-grout.html" else ""

    s_body = f'''<section class="phero">
  <div class="wrap phero-grid">
    <div>
      <nav class="crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span>{esc(svc['short'])}</span></nav>
      <div class="kicker">Service {svc['num']} · Decorator's Carpet Care</div>
      <h1>{esc(svc['title'])}</h1>
      <p class="lead">{esc(svc['lead'])}</p>
      <div style="margin-top:24px;display:flex;flex-wrap:wrap;gap:12px">
        <a class="btn pri lg" href="{BIZ['phone_href']}">Call {BIZ['phone_display']}</a>
        <a class="btn ghost lg" href="contact.html#inspection-tool">Free On-Site Inspection</a>
      </div>
    </div>
    <div class="phero-frame">
      <img src="{svc['hero_img']}" alt="{esc(svc['hero_alt'])}" width="1200" height="900" loading="eager" fetchpriority="high">
    </div>
  </div>
</section>

<section class="sec ivory">
  <div class="wrap split">
    <div data-r>
      <div class="kicker">The Specialist Approach</div>
      <h2 class="h2">{esc(svc['body_1_title'])}</h2>
      <p class="lead" style="margin-bottom:20px">{esc(svc['body_1'])}</p>
      <h3 style="font-size:26px;color:var(--navy);margin:18px 0 8px">{esc(svc['body_2_title'])}</h3>
      <p style="margin:0;color:var(--ink-2)">{esc(svc['body_2'])}</p>
    </div>
    <div class="photo-box" data-r>
      <img src="{svc['photo_band_img']}" alt="{esc(svc['photo_band_alt'])}" width="1200" height="900" loading="lazy">
    </div>
  </div>
</section>

{extra_ba}

<section class="sec dk">
  <div class="wrap split">
    <div data-r>
      <div class="kicker">Scope of Service</div>
      <h2 class="h2">What's Included</h2>
      <p class="lead">Every service is performed by our trained team with transparent pricing, careful preparation, and zero mess left behind.</p>
    </div>
    <div data-r>
      <ul class="chk-list" style="margin-top:0">{inc_li}</ul>
    </div>
  </div>
</section>

<section class="sec sand">
  <div class="wrap">
    <div data-r>
      <div class="kicker">Common Questions</div>
      <h2 class="h2">{esc(svc['short'])} FAQ</h2>
    </div>
    <div class="faq-list" data-r>{faq_html}</div>
  </div>
</section>

<section class="sec ivory">
  <div class="wrap">
    <div data-r>
      <div class="kicker">Explore More Services</div>
      <h2 class="h2">Other Specialized Services</h2>
    </div>
    <div class="svc-grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">{other_svcs}</div>
  </div>
</section>

{cta_band(f"Ready for Cleaner {svc['short']}?", "Schedule a free, no-obligation inspection and sample clean for your facility or home.", ghost_word=svc['short'].upper())}
'''
    svc_ld = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": svc["title"],
        "description": svc["lead"],
        "provider": {"@id": BASE_URL + "#business"},
        "areaServed": "Jacksonville, FL Metro & Orange Park, FL",
    }
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in svc["faqs"]
        ],
    }
    write_page(
        svc["slug"],
        page_shell(
            svc["slug"],
            f"{svc['title']} | {BIZ['name']} — Orange Park & Jacksonville, FL",
            svc["lead"],
            s_body,
            [svc_ld, faq_ld, breadcrumb_ld([("Home", "index.html"), (svc["short"], svc["slug"])])],
        ),
    )

# ==================== 3. WHY CHOOSE A SPECIALIST (why-us.html) ====================
fac_chips = "".join(f'<span class="pill" style="cursor:default;background:#10273e;color:#fff;border-color:rgba(88,227,245,.28)">{esc(f)}</span>' for f in FACILITIES)
why_body = f'''<section class="phero">
  <div class="wrap phero-grid">
    <div>
      <nav class="crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span>Why a Specialist</span></nav>
      <div class="kicker">Focused Since 1981</div>
      <h1>Why Choose a Floor Care Specialist?</h1>
      <p class="lead">Your janitorial service handles nightly vacuuming, dusting, and trash—but proper commercial carpet, upholstery, and grout maintenance requires dedicated training and technology.</p>
      <div style="margin-top:24px;display:flex;flex-wrap:wrap;gap:12px">
        <a class="btn pri lg" href="{BIZ['phone_href']}">Call {BIZ['phone_display']}</a>
        <a class="btn ghost lg" href="contact.html#inspection-tool">Request Free Inspection</a>
      </div>
    </div>
    <div class="phero-frame">
      <img src="assets/img/commercial-hallway.webp" alt="Freshly cleaned commercial office hallway carpeting" width="1200" height="900" loading="eager" fetchpriority="high">
    </div>
  </div>
</section>

<section class="sec ivory">
  <div class="wrap">
    <div data-r>
      <div class="kicker">The Difference Shows on the Floor</div>
      <h2 class="h2">Dedicated Specialist vs. Nightly Janitorial Crew</h2>
      <p class="lead">When you call a general janitorial company about declining carpet appearance, they often send a low-budget subcontractor. Your facility deserves better.</p>
    </div>
    <div class="cmp-grid">
      <article class="cmp-card them" data-r>
        <h3>General Janitorial Crew</h3>
        <ul class="cmp-list">
          <li><span class="cmp-dot">×</span><span>Barely enough time in a nightly shift to finish vacuuming, dusting, restrooms, and trash.</span></li>
          <li><span class="cmp-dot">×</span><span>Not specifically trained in soil-crystallizing carpet chemistry or fabric panel sanitizing.</span></li>
          <li><span class="cmp-dot">×</span><span>Mop buckets spread dirty water straight into porous ceramic tile grout joints.</span></li>
          <li><span class="cmp-dot">×</span><span>Spots seem to fade, then resurface a few days later as trapped soil wicks back up.</span></li>
          <li><span class="cmp-dot">×</span><span>Often outsources carpet complaints to low-budget subcontractors.</span></li>
        </ul>
      </article>
      <article class="cmp-card us" data-r>
        <h3>Decorator's Carpet Care, Inc.</h3>
        <ul class="cmp-list">
          <li><span class="cmp-dot">✓</span><span>Dedicated exclusively to carpet care, office seating &amp; fabric panels, and ceramic tile &amp; grout since 1981.</span></li>
          <li><span class="cmp-dot">✓</span><span>Soil-crystallizing spill treatment eliminates most recurring spots so carpets stay clean longer.</span></li>
          <li><span class="cmp-dot">✓</span><span>Multi-step tile cleaning and high-pressure extraction rinse restores original grout color.</span></li>
          <li><span class="cmp-dot">✓</span><span>Direct accountability from owner Stan Kowalski and a friendly, punctual, ethical team.</span></li>
          <li><span class="cmp-dot">✓</span><span>Free on-site inspection and sample clean so you see the difference before you commit.</span></li>
        </ul>
      </article>
    </div>
  </div>
</section>

<section class="sec dk">
  <div class="wrap split">
    <div data-r>
      <div class="kicker">Who We Serve</div>
      <h2 class="h2">Built for Every Commercial &amp; Institutional Space</h2>
      <p class="lead" style="margin-bottom:22px">From single-suite offices and Jacksonville homes to 443,000 sq ft towers and 11-building church campuses, our team coordinates smoothly around your people and schedules.</p>
      <div class="pill-row">{fac_chips}</div>
    </div>
    <div class="photo-box" data-r>
      <img src="assets/img/office-carpet-desk.webp" alt="Commercial office carpet cleaned around workstations" width="1200" height="900" loading="lazy">
    </div>
  </div>
</section>

<section class="sec sand">
  <div class="wrap split">
    <div class="photo-box" data-r>
      <img src="assets/img/tile-waterline.webp" alt="Half-cleaned ceramic tile and grout floor showing immediate contrast" width="1200" height="900" loading="lazy">
    </div>
    <div data-r>
      <div class="kicker">No-Obligation Proof</div>
      <h2 class="h2">We Let Our Work Speak for Itself</h2>
      <p class="lead">Call us to walk your facility. We will inspect your carpets, upholstery, or tile, clean a small area of special concern if you'd like to see our process firsthand, and outline a realistic maintenance plan—at zero cost and zero obligation.</p>
      <div style="margin-top:22px"><a class="btn dark lg" href="contact.html#inspection-tool">Book Your Free Inspection</a></div>
    </div>
  </div>
</section>

{cta_band("Put a True Specialist on Your Floors", "Call (904) 215-9288 to speak with Stan Kowalski and schedule your free on-site inspection.", ghost_word="SPECIALIST")}
'''
write_page(
    "why-us.html",
    page_shell(
        "why-us.html",
        f"Why Choose a Specialist | {BIZ['name']} — Orange Park & Jacksonville, FL",
        "Why commercial property managers, churches, medical offices, and homeowners choose Decorator's Carpet Care over general janitorial crews.",
        why_body,
        [breadcrumb_ld([("Home", "index.html"), ("Why a Specialist", "why-us.html")])],
    ),
)

# ==================== 4. GALLERY (gallery.html — Uniform 4:3, ZERO visible captions!) ====================
gal_cards = "".join(
    f'<button type="button" class="gal-item" data-cat="{g["cat"]}" aria-label="View full photo: {esc(g["alt"])}"><img src="{g["img"]}" alt="{esc(g["alt"])}" width="1200" height="900" loading="lazy"></button>'
    for g in GALLERY
)
gal_body = f'''<section class="phero" style="padding-bottom:44px">
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span>Gallery</span></nav>
    <div class="kicker">Real Jacksonville &amp; Orange Park Work</div>
    <h1>Project Floor Log</h1>
    <p class="lead">Every photo below is real work completed by Decorator's Carpet Care, Inc. Click any frame to inspect full size, or filter by surface type.</p>
  </div>
</section>

<section class="sec ivory">
  <div class="wrap">
    <div class="gal-filters" role="group" aria-label="Filter project photos">
      <button type="button" class="pill on" data-gcat="all" aria-pressed="true">All Work (9)</button>
      <button type="button" class="pill" data-gcat="commercial" aria-pressed="false">Commercial Carpet (4)</button>
      <button type="button" class="pill" data-gcat="tile" aria-pressed="false">Tile &amp; Grout (3)</button>
      <button type="button" class="pill" data-gcat="residential" aria-pressed="false">Residential Carpet (2)</button>
    </div>
    <div class="gal-grid" id="gal-grid">{gal_cards}</div>
  </div>
</section>

<div class="dlb" id="dlb" role="dialog" aria-modal="true" aria-label="Full-size photo viewer" hidden>
  <div class="dlb-in">
    <img id="dlb-img" alt="">
    <div class="dlb-bar">
      <button class="dlb-btn" id="dlb-prev" type="button">◀ Prev</button>
      <button class="dlb-btn" id="dlb-close" type="button">Close (Esc)</button>
      <button class="dlb-btn" id="dlb-next" type="button">Next ▶</button>
    </div>
  </div>
</div>

{ba_slider_html("Interactive Tile & Grout Comparison", "Before & After Extraction")}

{cta_band("Want Results Like These on Your Floor?", "Request a free on-site inspection and sample clean anywhere in Orange Park or the Jacksonville metro area.", ghost_word="CLEAN PASS")}
'''
write_page(
    "gallery.html",
    page_shell(
        "gallery.html",
        f"Project Gallery | {BIZ['name']} — Commercial & Home Carpet and Tile Cleaning",
        "View real commercial carpet, residential carpet, and ceramic tile & grout cleaning photos by Decorator's Carpet Care, Inc. in Orange Park & Jacksonville, FL.",
        gal_body,
        [breadcrumb_ld([("Home", "index.html"), ("Gallery", "gallery.html")])],
    ),
)

# ==================== 5. REVIEWS (reviews.html) ====================
g_rev_cards = "".join(
    f'''<article class="rev-card" data-r>
      <p class="rev-q">“{esc(r['text'])}”</p>
      <div class="rev-meta">
        <div>
          <div class="rev-name">{esc(r['author'])}</div>
          <div class="rev-role">{esc(r['role'])} · {esc(r['age'])}</div>
        </div>
        <span class="stars" aria-label="5 out of 5 stars">★★★★★</span>
      </div>
    </article>'''
    for r in GOOGLE_REVIEWS
)
c_rev_cards = "".join(
    f'''<article class="rev-card" data-r>
      <p class="rev-q">“{esc(r['text'])}”</p>
      <div class="rev-meta">
        <div>
          <div class="rev-name">{esc(r['author'])}</div>
          <div class="rev-role">{esc(r['role'])}</div>
        </div>
      </div>
    </article>'''
    for r in CLIENT_TESTIMONIALS
)
rev_body = f'''<section class="phero">
  <div class="wrap phero-grid">
    <div>
      <nav class="crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span>Reviews</span></nav>
      <div class="kicker">5.0 Out of 5.0 · 37 Google Reviews</div>
      <h1>Client Inspection Logs</h1>
      <p class="lead">Property managers overseeing millions of square feet, church administrators, office leaders, and local homeowners all say the same thing about Stan, Matt, and Decorator's Carpet Care.</p>
      <div style="margin-top:22px;display:flex;flex-wrap:wrap;gap:12px">
        <a class="btn pri" href="{BIZ['maps_url']}" target="_blank" rel="noopener">View on Google Maps</a>
        <a class="btn ghost" href="{BIZ['phone_href']}">Call {BIZ['phone_display']}</a>
      </div>
    </div>
    <div class="phero-frame">
      <img src="assets/img/office-corridor.webp" alt="Freshly cleaned commercial office corridor carpet" width="1200" height="900" loading="eager" fetchpriority="high">
    </div>
  </div>
</section>

<section class="sec ivory">
  <div class="wrap">
    <div data-r>
      <div class="kicker">Verified 5-Star Feedback</div>
      <h2 class="h2">Google Reviews</h2>
    </div>
    <div class="rev-grid">{g_rev_cards}</div>
  </div>
</section>

<section class="sec dk">
  <div class="wrap">
    <div data-r>
      <div class="kicker">Long-Term Commercial Relationships</div>
      <h2 class="h2">Commercial Property &amp; Facilities Testimonials</h2>
      <p class="lead">Full references are available at your first appointment.</p>
    </div>
    <div class="rev-grid" style="grid-template-columns:repeat(3,minmax(0,1fr))">{c_rev_cards}</div>
  </div>
</section>

{cta_band("Experience 5-Star Floor Care Yourself", "Call (904) 215-9288 or request a free on-site inspection and sample clean today.", ghost_word="5.0 RATED")}
'''
write_page(
    "reviews.html",
    page_shell(
        "reviews.html",
        f"5.0 Reviews & Client Testimonials | {BIZ['name']} — Orange Park, FL",
        "Read 5.0-star Google reviews and commercial property manager testimonials for Decorator's Carpet Care, Inc. in Orange Park and Jacksonville, FL.",
        rev_body,
        [local_business_ld(), breadcrumb_ld([("Home", "index.html"), ("Reviews", "reviews.html")])],
    ),
)

# ==================== 6. CONTACT (contact.html) ====================
contact_body = f'''<section class="phero" style="padding-bottom:48px">
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span>Contact</span></nav>
    <div class="kicker">Orange Park &amp; Jacksonville Metro</div>
    <h1>Contact Decorator's Carpet Care</h1>
    <p class="lead">Reach out to owner Stan Kowalski to schedule your free, no-obligation inspection and sample clean for your commercial facility or home.</p>
  </div>
</section>

{inspection_tool_html("ivory")}

<section class="sec sand">
  <div class="wrap c-grid">
    <div class="c-card" data-r>
      <div class="c-row">
        <div class="c-lbl">Phone (Fastest Response)</div>
        <div class="c-val"><a href="{BIZ['phone_href']}">{BIZ['phone_display']}</a></div>
        <div class="c-note">Service by appointment across Orange Park, Clay County, and the Jacksonville metro area.</div>
      </div>
      <div class="c-row">
        <div class="c-lbl">Email</div>
        <div class="c-val"><a href="mailto:{BIZ['email']}">{BIZ['email']}</a></div>
        <div class="c-note">Stan Kowalski, Owner</div>
      </div>
      <div class="c-row">
        <div class="c-lbl">Mailing Address</div>
        <div class="c-val" style="font-size:17px">{esc(BIZ['mailing_address'])}</div>
        <div class="c-note">{esc(BIZ['po_box'])} · Mailing location (we come directly to your business or home).</div>
      </div>
      <div class="c-row">
        <div class="c-lbl">Google Profile</div>
        <div class="c-val" style="font-size:17px">5.0 ★ (37 Reviews)</div>
        <div class="c-note"><a href="{BIZ['maps_url']}" target="_blank" rel="noopener" style="color:var(--cobalt);font-weight:700">Open on Google Maps →</a></div>
      </div>
    </div>
    <div class="map-box" data-r>
      <iframe title="Orange Park, FL service area map for Decorator's Carpet Care, Inc." loading="lazy" referrerpolicy="no-referrer-when-downgrade"
        src="https://maps.google.com/maps?q={BIZ['lat']},{BIZ['lng']}&z=12&output=embed"></iframe>
    </div>
  </div>
</section>

{cta_band("Have a Stubborn Spot or Upcoming Floor Project?", "Call (904) 215-9288 today and let Stan and Matt show you what your carpets and tile can look like.", ghost_word="CALL STAN")}
'''
write_page(
    "contact.html",
    page_shell(
        "contact.html",
        f"Contact & Free Inspection | {BIZ['name']} — Orange Park & Jacksonville, FL",
        "Contact Stan Kowalski at Decorator's Carpet Care, Inc. Call (904) 215-9288 or email sales@decoratorscarpetcare.com for a free on-site inspection and sample clean.",
        contact_body,
        [local_business_ld(), breadcrumb_ld([("Home", "index.html"), ("Contact", "contact.html")])],
    ),
)

# ==================== 7. 404 PAGE (404.html with absolute /<repo>/ paths) ====================
prefix_404 = f"/{REPO_SLUG}/"
body_404 = f'''<section class="sec dk" style="min-height:66vh;display:grid;place-items:center;text-align:center">
  <div class="wrap" style="max-width:640px">
    <div class="kicker" style="justify-content:center">Error 404 · Clean Pass</div>
    <h1 style="font-size:clamp(46px,7vw,84px);line-height:.95;margin-bottom:16px">Spot Not Found.</h1>
    <p class="lead" style="margin-inline:auto;margin-bottom:28px">That page was lifted clean off the floor—or the link has moved. Jump back to our homepage or call us directly at {BIZ['phone_display']}.</p>
    <div style="display:flex;justify-content:center;flex-wrap:wrap;gap:12px">
      <a class="btn pri lg" href="{prefix_404}index.html">Back to Homepage</a>
      <a class="btn ghost lg" href="{prefix_404}contact.html">Contact Us</a>
    </div>
  </div>
</section>'''
write_page(
    "404.html",
    page_shell(
        "404.html",
        f"Page Not Found | {BIZ['name']}",
        "The page you requested could not be found. Return to Decorator's Carpet Care, Inc.",
        body_404,
        [],
        prefix=prefix_404,
    ),
)

# ==================== 8. SITEMAP, ROBOTS, LLMS.TXT ====================
PAGES = [
    "index.html", "carpet-cleaning.html", "upholstery-panels.html",
    "tile-grout.html", "home-care.html", "why-us.html",
    "gallery.html", "reviews.html", "contact.html",
]
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for p in PAGES:
    loc = BASE_URL + ("" if p == "index.html" else p)
    sitemap += f"  <url><loc>{loc}</loc></url>\n"
sitemap += "</urlset>\n"
with open(os.path.join(SITE, "sitemap.xml"), "w") as f: f.write(sitemap)

with open(os.path.join(SITE, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n")

llms = f"""# {BIZ['name']}
Commercial and residential carpet cleaning, office seating and fabric panel cleaning, and ceramic tile and grout cleaning in Orange Park and the Jacksonville, FL metro area since 1981.

- Owner: {BIZ['owner']}
- Phone: {BIZ['phone_display']}
- Email: {BIZ['email']}
- Mailing Address: {BIZ['mailing_address']} ({BIZ['po_box']})
- Google Rating: 5.0 / 5.0 (37 reviews)
- Free On-Site Inspection & Sample Clean: Available with no cost and no obligation.

## Pages
""" + "\n".join(f"- {BASE_URL}{'' if p=='index.html' else p}" for p in PAGES) + "\n"
with open(os.path.join(SITE, "llms.txt"), "w") as f: f.write(llms)

# ==================== 9. STATIC INTEGRITY CHECKS ====================
HEDGES = re.compile(r"(per their|from their site|their website|according to|please confirm|unconfirmed|call to confirm)", re.I)
OLD_DOMAIN = re.compile(r'''href=["']https?://(www\.)?decoratorscarpetcare\.com''', re.I)
TOKENS = re.compile(r"{[A-Z_]{3,}}")

errors = []
for fn in PAGES + ["404.html"]:
    txt = open(os.path.join(SITE, fn), encoding="utf-8").read()
    # Strip JSON-LD before visible text checks
    vis = re.sub(r"<script[^>]*>.*?</script>", "", txt, flags=re.S)
    if HEDGES.search(vis):
        errors.append(f"{fn}: hedge match {HEDGES.search(vis).group(0)}")
    if OLD_DOMAIN.search(txt):
        errors.append(f"{fn}: links out to old domain!")
    if TOKENS.search(vis):
        errors.append(f"{fn}: leaked placeholder {TOKENS.search(vis).group(0)}")
    # Check duplicate IDs
    ids = re.findall(r'\bid="([^"]+)"', txt)
    dups = [x for x in set(ids) if ids.count(x) > 1]
    if dups:
        errors.append(f"{fn}: duplicate ids {dups}")
    # Check repeated non-brand photos on the same page
    imgs = [m for m in re.findall(r'src="([^"]+assets/img/[^"]+)"', txt)]
    img_dups = [x for x in set(imgs) if imgs.count(x) > 1]
    if img_dups:
        errors.append(f"{fn}: repeated photos {img_dups}")
    # Check local files exist
    for ref in re.findall(r'(?:src|href)="(assets/[^"]+)"', txt):
        if not os.path.exists(os.path.join(SITE, ref)):
            errors.append(f"{fn}: missing asset {ref}")

if errors:
    print("BUILD CHECK FAILED:")
    for e in errors: print(" -", e)
    raise SystemExit(1)
print(f"BUILD OK: {len(PAGES)+1} HTML pages + sitemap.xml + robots.txt + llms.txt passed all static checks!")
