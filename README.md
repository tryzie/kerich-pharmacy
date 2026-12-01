# Kerich Pharmaceuticals: fast rebuild demo

A static, performance-first rebuild of [kerichpharmacy.co.ke](https://kerichpharmacy.co.ke), made to show
how much faster the shop can be. It is hosted on GitHub Pages from the repository root (Settings → Pages → `main`, `/ (root)`).

The demo is marked `noindex` and `robots.txt` blocks crawlers, so it never competes with the live site in Google.

## Before vs after (homepage)

| | Live site (WordPress + WooCommerce + Elementor + Slider Revolution) | This demo |
|---|---|---|
| Server response time (TTFB) | 4–9 s, with 508 "Resource Limit" errors under light load | ~50 ms (static files on GitHub's CDN) |
| Redirects before the page loads | 1 (307 to `?v=a2e1f137298d` on every URL) | 0 |
| HTML size | 356 KB | ~26 KB |
| CSS / JS files | 64 stylesheets, 68 scripts (jQuery, Slider Revolution, Elementor…) | CSS inlined, 1 script (~8 KB) |
| Web fonts | Roboto + Roboto Slab (18 weights each), Lato, Poppins | None: system fonts |
| Banner images | 8 JPEGs, ~6 MB | 6 WebP files, 260 KB total, lazy-loaded |
| Product images | JPEG/PNG up to 290 KB, 6 of 65 lazy-loaded | WebP 300/600 px (~10–20 KB), all lazy-loaded below the fold |
| First load on a phone | several MB | ~45 KB, 19 requests |
| H1 on homepage | none | yes |
| Meta description / Open Graph | missing | every page |
| Structured data | none on homepage | `Pharmacy` (address, phone, 24/7 hours, site search), `Product` + `Offer`, `BreadcrumbList` |
| Image alt text | 56 of 65 images missing | every image |
| Pinch-to-zoom on phones | disabled (`user-scalable=no`) | allowed |

## What's included

- Homepage with real text in the hero, so Google can read it (the live banners have their text baked into images).
- Every product gets its own pre-rendered page with Product structured data, a WhatsApp order button, and related products.
- Category pages.
- A shop with instant search, category filter, sort and an on-offer filter. The catalog loads only on that page.
- A cart stored in the browser, with checkout through WhatsApp: name, phone, location and payment method are sent
  to the pharmacy's WhatsApp number.
- A prescription page that opens WhatsApp so the customer can attach a photo.
- About page, 404 page and a floating WhatsApp button.

## Rebuilding

Requirements: Python 3.12+ and ImageMagick.

```bash
python3 tools/fetch_catalog.py raw/     # raw/ holds pN.json pages from /wp-json/wc/store/v1/products
python3 tools/fetch_images.py 1         # download + convert product images (1 worker: be gentle with the host)
python3 tools/build.py                  # writes the site into the repo root
```

Set `BASE=/` when serving from a domain root instead of `/kerich-pharmacy`.

## Notes found during the audit (fix on the live site too)

- Two different phone numbers are published: 0726 283 505 (header, WhatsApp) and 0726 282 505 (one footer column).
- Two different addresses are published: "Woodlands Mall, Kilimani" and "Wood Avenue, Kilimani".
- The hosting plan hits its CPU limit (HTTP 508) after a handful of uncached requests. Page caching plus Cloudflare
  HTML caching, or a bigger plan, is needed before any marketing push.
