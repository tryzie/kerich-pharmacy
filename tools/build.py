#!/usr/bin/env python3
"""Static site generator for the Kerich Pharmaceuticals performance demo.

Reads data/products.json and src/ (CSS + JS) and writes a complete static site to the repository root
(served by GitHub Pages). No dependencies beyond the Python 3 standard library.

    python3 tools/build.py            # BASE defaults to /kerich-pharmacy
    BASE=/ python3 tools/build.py     # when served from a domain root
"""
import html
import json
import os
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT  # the site is served from the repository root
BASE = os.environ.get("BASE", "/kerich-pharmacy").rstrip("/")
SITE_URL = os.environ.get("SITE_URL", "https://tryzie.github.io") + BASE

BIZ = {
    "name": "Kerich Pharmaceuticals Ltd",
    "short": "Kerich Pharmacy",
    "phone": "+254726283505",
    "phone_display": "0726 283 505",
    "whatsapp": "254726283505",
    "email": "info@kerichpharmacy.co.ke",
    "street": "Woodlands Mall, Kilimani",
    "city": "Nairobi",
    "country": "KE",
    "live": "https://kerichpharmacy.co.ke",
}
ABOUT = ("We are dedicated to enhancing community wellness through reliable access to genuine "
         "pharmaceuticals and expert care. We actively support safe medication use, focusing on personal "
         "therapy guidance, preventing adverse drug reactions, improving treatment compliance, and "
         "facilitating responsible disposal of unused or expired medicines.")

e = html.escape


def u(path=""):
    """Site-relative URL honouring BASE."""
    return f"{BASE}/{path.lstrip('/')}" if path else f"{BASE}/"


def ksh(v):
    return f"KSh {v:,.0f}" if float(v).is_integer() else f"KSh {v:,.2f}"


def wa_link(text):
    from urllib.parse import quote
    return f"https://wa.me/{BIZ['whatsapp']}?text={quote(text)}"


# ---------------------------------------------------------------- data
PRODUCTS = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
for p in PRODUCTS:
    p["hasImg"] = (DOCS / f"img/p/{p['id']}-300.webp").exists()
BY_CAT = {}
CAT_NAMES = {}
for p in PRODUCTS:
    for c in p["cats"]:
        BY_CAT.setdefault(c["slug"], []).append(p)
        CAT_NAMES[c["slug"]] = c["name"]
CATS = sorted(BY_CAT, key=lambda s: -len(BY_CAT[s]))
NAV_CATS = [s for s in ["pain-and-fever", "cough-and-sore-throat", "digestive-health", "eye-care",
                        "body-care", "cold-flu", "dietary-supplements", "maternity", "skin-health",
                        "medical-equipment", "first-aid-equipment", "condoms"] if s in BY_CAT]
if len(NAV_CATS) < 8:
    NAV_CATS = CATS[:12]

CSS = (ROOT / "src/site.css").read_text(encoding="utf-8")
CSS = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)
CSS = re.sub(r"\s+", " ", CSS)
CSS = re.sub(r"\s*([{};:,>])\s*", r"\1", CSS).replace(";}", "}")
JS_NAME = "app.js"

ICONS = {
    "search": '<path d="M10.5 3a7.5 7.5 0 0 1 5.9 12.1l4.2 4.2-1.4 1.4-4.2-4.2A7.5 7.5 0 1 1 10.5 3Zm0 2a5.5 5.5 0 1 0 0 11 5.5 5.5 0 0 0 0-11Z"/>',
    "cart": '<path d="M3 4h2.2l2.1 10.2A2 2 0 0 0 9.3 16H18v-2H9.3l-.3-1.5h9.4l2-7.5H6.6L6.1 2.8A1 1 0 0 0 5.2 2H3v2Zm6 14a2 2 0 1 0 0 4 2 2 0 0 0 0-4Zm8 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z"/>',
    "phone": '<path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1l-2.2 2.2Z"/>',
    "wa": '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/>',
    "truck": '<path d="M3 5h11v3h3.5L21 12v5h-2a2.5 2.5 0 0 1-5 0H9a2.5 2.5 0 0 1-5 0H3V5Zm11 5v2h5l-1.5-2H14ZM6.5 16a1 1 0 1 0 0 2 1 1 0 0 0 0-2Zm10 0a1 1 0 1 0 0 2 1 1 0 0 0 0-2Z"/>',
    "clock": '<path d="M12 2a10 10 0 1 1 0 20 10 10 0 0 1 0-20Zm0 2a8 8 0 1 0 0 16 8 8 0 0 0 0-16Zm1 3v4.6l3.2 3.2-1.4 1.4L11 12.4V7h2Z"/>',
    "shield": '<path d="M12 2 4 5v6c0 5 3.4 9.6 8 11 4.6-1.4 8-6 8-11V5l-8-3Zm-1.2 13.6L7.2 12l1.4-1.4 2.2 2.2 4.6-4.6 1.4 1.4-6 6Z"/>',
    "tag": '<path d="M3 3h8l10 10-8 8L3 11V3Zm4 2.5a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3Z"/>',
    "rx": '<path d="M6 3h6a4 4 0 0 1 1.3 7.8l2.7 3.4 2.3-2.9 1.6 1.2-2.6 3.3 2.7 3.4-1.6 1.2-2.4-3-2.4 3-1.6-1.2 2.7-3.4L11 11H8v6H6V3Zm2 2v4h4a2 2 0 1 0 0-4H8Z"/>',
    "pin": '<path d="M12 2a7 7 0 0 1 7 7c0 5-7 13-7 13S5 14 5 9a7 7 0 0 1 7-7Zm0 4.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5Z"/>',
    "mail": '<path d="M3 5h18v14H3V5Zm2 2v.5l7 4.4 7-4.4V7H5Zm14 2.8-7 4.4-7-4.4V17h14V9.8Z"/>',
}


def icon(name, cls="i"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


# ---------------------------------------------------------------- fragments
def img_tag(p, size=300, eager=False, cls="pimg"):
    alt = e(p["name"])
    if not p["hasImg"]:
        return f'<div class="{cls} noimg" role="img" aria-label="{alt}">{icon("rx")}</div>'
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img class="{cls}" src="{u(f"img/p/{p["id"]}-{size}.webp")}" width="{size}" height="{size}" '
            f'alt="{alt}" {load}>')


def price_html(p):
    if p["onSale"] and p["regular"] > p["price"]:
        return (f'<span class="now">{ksh(p["price"])}</span> '
                f'<s class="was"><span class="sr">Was </span>{ksh(p["regular"])}</s>')
    return f'<span class="now">{ksh(p["price"])}</span>'


def card(p, eager=False):
    url = u(f"product/{p['slug']}/")
    badge = ""
    if p["onSale"] and p["regular"] > p["price"]:
        badge = f'<span class="badge">-{round(100 - p["price"] / p["regular"] * 100)}%</span>'
    cat = p["cats"][0]["name"] if p["cats"] else ""
    data = e(json.dumps({"id": p["id"], "n": p["name"], "p": p["price"], "s": p["slug"],
                         "i": p["hasImg"]}, ensure_ascii=False))
    btn = (f'<button class="btn add" data-p="{data}">Add to cart</button>' if p["inStock"]
           else '<span class="oos">Out of stock</span>')
    return (f'<article class="card">{badge}<a href="{url}" class="cimg">{img_tag(p, eager=eager)}</a>'
            f'<div class="cbody"><span class="ccat">{e(cat)}</span>'
            f'<h3 class="cname"><a href="{url}">{e(p["name"])}</a></h3>'
            f'<p class="price">{price_html(p)}</p>{btn}</div></article>')


def grid(products, eager_first=0):
    return '<div class="grid">' + "".join(card(p, i < eager_first) for i, p in enumerate(products)) + "</div>"


def layout(title, desc, body, path="", jsonld=None, og_img=None, preload=""):
    canonical = SITE_URL + "/" + path
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>'
                 for j in (jsonld or []))
    cats_nav = "".join(f'<a href="{u(f"category/{s}/")}">{e(CAT_NAMES[s])}</a>' for s in NAV_CATS)
    year = date.today().year
    return f"""<!doctype html>
<html lang="en-KE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BIZ['name']}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(og_img or SITE_URL + '/img/og.jpg')}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1d6b4f">
<link rel="icon" href="{u('favicon.png')}" type="image/png">
<link rel="apple-touch-icon" href="{u('img/apple-touch-icon.png')}">
{preload}<style>{CSS}</style>
{ld}
</head>
<body data-base="{BASE}" data-wa="{BIZ['whatsapp']}">
<div class="demo">Demo preview: a faster rebuild of <a href="{BIZ['live']}">kerichpharmacy.co.ke</a>. Orders are sent via WhatsApp.</div>
<header class="hdr">
 <div class="wrap hrow">
  <a class="logo" href="{u()}"><img src="{u('img/logo-96.webp')}" width="40" height="40" alt=""><span><b>Kerich</b> Pharmaceuticals</span></a>
  <form class="search" action="{u('shop/')}" role="search"><label class="sr" for="q">Search products</label><input id="q" name="q" type="search" placeholder="Search 1,500+ medicines &amp; products" autocomplete="off"><button aria-label="Search">{icon('search')}</button></form>
  <a class="hcall" href="tel:{BIZ['phone']}">{icon('phone')}<span>{BIZ['phone_display']}</span></a>
  <a class="hcart" href="{u('cart/')}" aria-label="Cart">{icon('cart')}<span class="cc" data-count>0</span></a>
 </div>
 <nav class="cats wrap" aria-label="Categories"><a href="{u('shop/')}"><b>All products</b></a>{cats_nav}<a href="{u('prescription/')}">Submit a prescription</a></nav>
</header>
<main id="main">
{body}
</main>
<footer class="ftr">
 <div class="wrap fcols">
  <div><p class="flogo"><b>Kerich</b> Pharmaceuticals</p><p>{ABOUT}</p></div>
  <div><h2>Shop</h2><ul>{''.join(f'<li><a href="{u(f"category/{s}/")}">{e(CAT_NAMES[s])}</a></li>' for s in NAV_CATS[:7])}</ul></div>
  <div><h2>Help</h2><ul><li><a href="{u('about/')}">About us</a></li><li><a href="{u('prescription/')}">Submit a prescription</a></li><li><a href="{BIZ['live']}/returns-policy/">Returns policy</a></li><li><a href="{u('cart/')}">Your cart</a></li></ul></div>
  <div><h2>Contact us</h2><address><p>{icon('pin')}{BIZ['street']}, {BIZ['city']}, Kenya</p><p>{icon('phone')}<a href="tel:{BIZ['phone']}">{BIZ['phone_display']}</a></p><p>{icon('wa')}<a href="https://wa.me/{BIZ['whatsapp']}">WhatsApp us</a></p><p>{icon('mail')}<a href="mailto:{BIZ['email']}">{BIZ['email']}</a></p></address></div>
 </div>
 <p class="wrap copy">&copy; {year} {BIZ['name']}. Prices in Kenyan shillings.</p>
</footer>
<a class="wafab" href="https://wa.me/{BIZ['whatsapp']}" aria-label="Chat on WhatsApp">{icon('wa')}</a>
<div class="toast" role="status" aria-live="polite"></div>
<script src="{u(JS_NAME)}" defer></script>
</body>
</html>"""


def write(path, content):
    f = DOCS / path / "index.html" if not path.endswith(".html") else DOCS / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------- JSON-LD
def ld_pharmacy():
    return {
        "@context": "https://schema.org", "@type": "Pharmacy", "name": BIZ["name"],
        "url": BIZ["live"], "telephone": BIZ["phone"], "email": BIZ["email"],
        "image": SITE_URL + "/img/og.jpg", "priceRange": "KSh",
        "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"],
                    "addressLocality": BIZ["city"], "addressCountry": BIZ["country"]},
        "openingHoursSpecification": {"@type": "OpeningHoursSpecification",
                                      "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                                                    "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"},
        "potentialAction": {"@type": "SearchAction",
                            "target": SITE_URL + "/shop/?q={search_term_string}",
                            "query-input": "required name=search_term_string"},
    }


def ld_breadcrumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE_URL + "/" + p}
                                for i, (n, p) in enumerate(items)]}


def crumbs(items):
    parts = [f'<a href="{u(p)}">{e(n)}</a>' for n, p in items[:-1]] + [f'<span aria-current="page">{e(items[-1][0])}</span>']
    return '<nav class="crumbs wrap" aria-label="Breadcrumb">' + " / ".join(parts) + "</nav>"


# ---------------------------------------------------------------- pages
def page_home():
    offers = [p for p in PRODUCTS if p["onSale"] and p["inStock"] and p["hasImg"]][:8]
    if len(offers) < 8:
        offers += [p for p in PRODUCTS if p["inStock"] and p["hasImg"] and p not in offers][:8 - len(offers)]
    popular = [p for p in PRODUCTS if p["inStock"] and p["hasImg"] and p not in offers][:8]
    tiles = ""
    for s in CATS[:12]:
        lead = next((p for p in BY_CAT[s] if p["hasImg"]), None)
        pic = (f'<img src="{u(f"img/p/{lead["id"]}-300.webp")}" width="300" height="300" alt="" loading="lazy" decoding="async">'
               if lead else icon("rx"))
        tiles += (f'<a class="tile" href="{u(f"category/{s}/")}">{pic}<span><b>{e(CAT_NAMES[s])}</b>'
                  f'<small>{len(BY_CAT[s])} products</small></span></a>')
    rx = wa_link("Hello Kerich Pharmacy, I would like to send a prescription. (Attach a photo of it here.)")
    body = f"""
<section class="hero">
 <div class="wrap herow">
  <div>
   <p class="eyebrow">Licensed pharmacy · Kilimani, Nairobi</p>
   <h1>Genuine medicines at the best prices, delivered in under 1 hour</h1>
   <p class="lead">Order from 1,500+ medicines, supplements and personal-care products. Pay on delivery or by M-Pesa, or chat with our pharmacist on WhatsApp.</p>
   <div class="ctas"><a class="btn big" href="{u('shop/')}">Shop all products</a><a class="btn big ghost" href="{rx}">{icon('wa')}Send a prescription</a></div>
  </div>
  <ul class="trust">
   <li>{icon('truck')}<b>Under 1-hour delivery</b><span>Straight to your door in Nairobi</span></li>
   <li>{icon('clock')}<b>Open 24/7</b><span>Always operational, always ready</span></li>
   <li>{icon('tag')}<b>Best market prices</b><span>Up to 20% off this week</span></li>
   <li>{icon('shield')}<b>Genuine products</b><span>Sourced from licensed suppliers</span></li>
  </ul>
 </div>
</section>
<section class="wrap sec"><div class="sh"><h2>New offers</h2><a href="{u('shop/?sale=1')}">See all offers</a></div>{grid(offers, eager_first=2)}</section>
<section class="wrap sec"><div class="sh"><h2>Shop by category</h2><a href="{u('shop/')}">All categories</a></div><div class="tiles">{tiles}</div></section>
<section class="wrap banners">
 <a href="{u('category/body-care/')}"><picture><source media="(max-width:640px)" srcset="{u('img/banners/face-body-care-m800.webp')}"><img src="{u('img/banners/face-body-care-800.webp')}" srcset="{u('img/banners/face-body-care-800.webp')} 800w, {u('img/banners/face-body-care-1600.webp')} 1600w" sizes="(max-width:900px) 100vw, 50vw" width="1600" height="656" alt="Face and body care: cleansers, moisturisers, serums and body lotions for all skin types" loading="lazy" decoding="async"></picture></a>
 <a href="{u('shop/')}"><picture><source media="(max-width:640px)" srcset="{u('img/banners/wide-variety-m800.webp')}"><img src="{u('img/banners/wide-variety-800.webp')}" srcset="{u('img/banners/wide-variety-800.webp')} 800w, {u('img/banners/wide-variety-1600.webp')} 1600w" sizes="(max-width:900px) 100vw, 50vw" width="1600" height="656" alt="Wide variety of products: daily vitamins to essential medications, all in stock" loading="lazy" decoding="async"></picture></a>
</section>
<section class="wrap sec"><div class="sh"><h2>Popular right now</h2><a href="{u('shop/')}">Browse the shop</a></div>{grid(popular)}</section>
<section class="wrap rxband">
 <div><h2>Have a prescription?</h2><p>Send a photo on WhatsApp. Our pharmacist checks it, confirms the price and availability, and we deliver within the hour.</p></div>
 <a class="btn big" href="{rx}">{icon('wa')}Send prescription on WhatsApp</a>
</section>"""
    write("", layout(f"{BIZ['name']}: Online Pharmacy in Nairobi with 1-Hour Delivery",
                     "Order genuine medicines, supplements and personal-care products at the best prices in Kenya. "
                     "Delivery in under 1 hour from Kilimani, Nairobi. Send prescriptions on WhatsApp.",
                     body, "", [ld_pharmacy()]))


def page_category(slug):
    items = BY_CAT[slug]
    name = CAT_NAMES[slug]
    path = f"category/{slug}/"
    body = (crumbs([("Home", ""), ("Shop", "shop/"), (name, path)]) +
            f'<section class="wrap sec"><div class="sh"><h1>{e(name)}</h1><span class="muted">{len(items)} products</span></div>'
            f'{grid(items, eager_first=4)}</section>')
    write(path, layout(f"{name}: Buy Online in Kenya | {BIZ['short']}",
                       f"Shop {len(items)} {name.lower()} products online at {BIZ['short']}, Nairobi. "
                       f"Genuine brands, best prices, delivery in under 1 hour.",
                       body, path, [ld_breadcrumbs([("Home", ""), ("Shop", "shop/"), (name, path)])]))


def page_product(p):
    path = f"product/{p['slug']}/"
    cat = p["cats"][0] if p["cats"] else None
    trail = [("Home", ""), ("Shop", "shop/")] + ([(cat["name"], f"category/{cat['slug']}/")] if cat else []) + [(p["name"], path)]
    related = [q for q in (BY_CAT.get(cat["slug"], []) if cat else []) if q is not p and q["inStock"]][:4]
    data = e(json.dumps({"id": p["id"], "n": p["name"], "p": p["price"], "s": p["slug"], "i": p["hasImg"]}, ensure_ascii=False))
    stock = '<p class="stock in">In stock, ready for delivery</p>' if p["inStock"] else '<p class="stock out">Out of stock</p>'
    buy = (f'<div class="buy"><label class="sr" for="qty">Quantity</label><input id="qty" type="number" min="1" value="1" inputmode="numeric">'
           f'<button class="btn big add" data-p="{data}" data-qty="#qty">Add to cart</button></div>') if p["inStock"] else ""
    wa = wa_link(f"Hello Kerich Pharmacy, I would like to order: {p['name']} ({ksh(p['price'])}).")
    desc = (f"<p>{e(p['desc'])}</p>" if p["desc"] else
            f"<p>{e(p['name'])} is available at {BIZ['short']} in Kilimani, Nairobi. Ask our pharmacist on WhatsApp "
            f"for dosage advice and to confirm it is right for you.</p>")
    body = f"""{crumbs(trail)}
<section class="wrap pdp">
 <div class="pdpimg">{img_tag(p, 600, eager=True, cls="pimg big")}</div>
 <div class="pdpinfo">
  {f'<a class="ccat" href="{u(f"category/{cat['slug']}/")}">{e(cat["name"])}</a>' if cat else ''}
  <h1>{e(p['name'])}</h1>
  <p class="price big">{price_html(p)}</p>
  {stock}{buy}
  <a class="btn big ghost" href="{wa}">{icon('wa')}Order on WhatsApp</a>
  <ul class="perks"><li>{icon('truck')}Delivery in under 1 hour in Nairobi</li><li>{icon('shield')}Genuine product from licensed suppliers</li><li>{icon('phone')}Questions? Call <a href="tel:{BIZ['phone']}">{BIZ['phone_display']}</a></li></ul>
  <div class="desc"><h2>Product details</h2>{desc}</div>
 </div>
</section>
{f'<section class="wrap sec"><div class="sh"><h2>Related products</h2></div>{grid(related)}</section>' if related else ''}"""
    offer = {"@type": "Offer", "price": f"{p['price']:.2f}", "priceCurrency": "KES",
             "availability": "https://schema.org/" + ("InStock" if p["inStock"] else "OutOfStock"),
             "url": SITE_URL + "/" + path, "seller": {"@type": "Organization", "name": BIZ["name"]}}
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "sku": str(p["id"]),
          "offers": offer, "category": cat["name"] if cat else None,
          "description": p["desc"] or p["name"]}
    og = None
    if p["hasImg"]:
        ld["image"] = SITE_URL + f"/img/p/{p['id']}-600.webp"
        og = ld["image"]
    preload = (f'<link rel="preload" as="image" href="{u(f"img/p/{p["id"]}-600.webp")}" fetchpriority="high">\n'
               if p["hasImg"] else "")
    title = f"{p['name']}: {ksh(p['price'])} | {BIZ['short']}"
    description = (f"Buy {p['name']} online for {ksh(p['price'])} at {BIZ['short']}, Nairobi. "
                   f"{'In stock. ' if p['inStock'] else ''}Genuine product, delivery in under 1 hour.")
    write(path, layout(title, description, body, path, [ld, ld_breadcrumbs(trail)], og, preload))


def page_shop():
    opts = "".join(f'<option value="{s}">{e(CAT_NAMES[s])} ({len(BY_CAT[s])})</option>' for s in sorted(CATS, key=lambda s: CAT_NAMES[s]))
    body = f"""{crumbs([("Home", ""), ("Shop", "shop/")])}
<section class="wrap sec">
 <div class="sh"><h1>Shop all products</h1><span class="muted" data-results></span></div>
 <form class="filters" data-filters>
  <label><span class="sr">Search</span><input type="search" name="q" placeholder="Search by name, e.g. Panadol"></label>
  <label><span class="sr">Category</span><select name="c"><option value="">All categories</option>{opts}</select></label>
  <label><span class="sr">Sort</span><select name="sort"><option value="pop">Most popular</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option><option value="az">Name: A to Z</option></select></label>
  <label class="chk"><input type="checkbox" name="sale" value="1"> On offer</label>
 </form>
 <div class="grid" data-grid aria-live="polite"><p class="muted">Loading products…</p></div>
 <p class="more"><button class="btn ghost" data-more hidden>Show more products</button></p>
 <noscript><p>Browse by category: {' · '.join(f'<a href="{u(f"category/{s}/")}">{e(CAT_NAMES[s])}</a>' for s in CATS)}</p></noscript>
</section>"""
    write("shop/", layout(f"Shop Medicines & Health Products Online | {BIZ['short']}",
                          f"Search and order {len(PRODUCTS):,} medicines, supplements, baby and personal-care products online. "
                          "Best prices in Kenya with delivery in under 1 hour.", body, "shop/"))
    compact = [{"id": p["id"], "n": p["name"], "s": p["slug"], "p": p["price"], "r": p["regular"],
                "o": int(p["onSale"]), "k": int(p["inStock"]), "i": int(p["hasImg"]),
                "c": [c["slug"] for c in p["cats"]], "cn": p["cats"][0]["name"] if p["cats"] else ""}
               for p in PRODUCTS]
    (DOCS / "products.json").write_text(json.dumps(compact, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def page_cart():
    body = f"""{crumbs([("Home", ""), ("Cart", "cart/")])}
<section class="wrap sec cartpage">
 <h1>Your cart</h1>
 <div data-cart><p class="muted">Your cart is empty. <a href="{u('shop/')}">Start shopping</a>.</p></div>
 <form class="checkout" data-checkout hidden>
  <h2>Delivery details</h2>
  <label>Full name<input name="name" required autocomplete="name"></label>
  <label>Phone number<input name="phone" type="tel" required autocomplete="tel" inputmode="tel" placeholder="07XX XXX XXX"></label>
  <label>Delivery location<input name="loc" required autocomplete="street-address" placeholder="Estate, building, landmark"></label>
  <label>Payment<select name="pay"><option>M-Pesa on delivery</option><option>Cash on delivery</option><option>Card on delivery</option></select></label>
  <label>Notes (optional)<textarea name="notes" rows="2"></textarea></label>
  <button class="btn big">{icon('wa')}Send order on WhatsApp</button>
  <p class="muted small">Your order opens in WhatsApp so our pharmacist can confirm stock, delivery fee and time.</p>
 </form>
</section>"""
    write("cart/", layout(f"Cart | {BIZ['short']}", "Review your order and send it to Kerich Pharmacy.", body, "cart/"))


def page_prescription():
    body = f"""{crumbs([("Home", ""), ("Submit a prescription", "prescription/")])}
<section class="wrap sec narrow">
 <h1>Submit a prescription</h1>
 <p>Fill in your details and we will open WhatsApp with your request ready to send. Attach a clear photo of the prescription in the chat. A pharmacist will confirm availability and price, usually within minutes.</p>
 <form class="checkout" data-rx>
  <label>Full name<input name="name" required autocomplete="name"></label>
  <label>Phone number<input name="phone" type="tel" required autocomplete="tel" inputmode="tel"></label>
  <label>Delivery location<input name="loc" autocomplete="street-address"></label>
  <label>Medicines or notes<textarea name="notes" rows="3" placeholder="e.g. Refill of my monthly blood pressure medication"></textarea></label>
  <button class="btn big">{icon('wa')}Continue on WhatsApp</button>
 </form>
 <p class="muted small">Prefer to call? <a href="tel:{BIZ['phone']}">{BIZ['phone_display']}</a>, open 24/7.</p>
</section>"""
    write("prescription/", layout(f"Submit a Prescription | {BIZ['short']}",
                                  "Send your prescription to Kerich Pharmacy on WhatsApp. A pharmacist confirms price and availability and we deliver in under 1 hour.",
                                  body, "prescription/"))


def page_about():
    body = f"""{crumbs([("Home", ""), ("About us", "about/")])}
<section class="wrap sec narrow">
 <h1>About Kerich Pharmaceuticals</h1>
 <p class="lead">{ABOUT}</p>
 <ul class="trust plain">
  <li>{icon('truck')}<b>Under 1-hour delivery</b><span>Across Nairobi, straight to your door</span></li>
  <li>{icon('clock')}<b>Open 24/7</b><span>Customer support ready to assist any time</span></li>
  <li>{icon('shield')}<b>Genuine pharmaceuticals</b><span>Expert care and safe medication use</span></li>
 </ul>
 <h2>Visit or contact us</h2>
 <p>{BIZ['street']}, {BIZ['city']}<br>Phone: <a href="tel:{BIZ['phone']}">{BIZ['phone_display']}</a><br>Email: <a href="mailto:{BIZ['email']}">{BIZ['email']}</a></p>
 <p><a class="btn" href="https://www.google.com/maps/search/?api=1&query={BIZ['name'].replace(' ', '+')}+Woodlands+Mall+Kilimani">Open in Google Maps</a></p>
</section>"""
    write("about/", layout(f"About Us | {BIZ['name']}", ABOUT[:155], body, "about/", [ld_pharmacy()]))


def page_404():
    body = f'<section class="wrap sec narrow"><h1>Page not found</h1><p>That page has moved or does not exist. <a href="{u("shop/")}">Search the shop</a> or go to the <a href="{u()}">home page</a>.</p></section>'
    write("404.html", layout(f"Page not found | {BIZ['short']}", "Page not found.", body, "404.html"))


def main():
    for d in ("product", "category", "shop", "cart", "prescription", "about"):
        shutil.rmtree(DOCS / d, ignore_errors=True)
    js = (ROOT / "src/app.js").read_text(encoding="utf-8")
    (DOCS / JS_NAME).write_text(js, encoding="utf-8")
    (DOCS / "robots.txt").write_text("# Demo copy: keep it out of search results so it never competes with the live site\nUser-agent: *\nDisallow: /\n")
    (DOCS / ".nojekyll").write_text("")
    page_home()
    page_shop()
    page_cart()
    page_prescription()
    page_about()
    page_404()
    for s in CATS:
        page_category(s)
    for p in PRODUCTS:
        page_product(p)
    print(f"Built {len(PRODUCTS)} products, {len(CATS)} categories into {DOCS} (BASE={BASE or '/'})")


if __name__ == "__main__":
    main()
