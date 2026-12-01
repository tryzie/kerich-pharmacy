#!/usr/bin/env python3
"""Normalise the raw WooCommerce Store API pages into data/products.json.

Raw pages are fetched beforehand (gently - the live host has tight CPU limits), e.g.:
  curl -L "https://kerichpharmacy.co.ke/wp-json/wc/store/v1/products?per_page=50&page=N&orderby=popularity"

Usage: python3 tools/fetch_catalog.py <dir-with-pN.json>
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def clean_text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def main(raw_dir):
    raw = Path(raw_dir)
    files = sorted(raw.glob("p*.json"), key=lambda p: int(re.sub(r"\D", "", p.stem)))
    seen, out, rank = set(), [], 0
    for f in files:
        try:
            items = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print("skip (not json):", f)
            continue
        if not isinstance(items, list):
            continue
        for p in items:
            if p["id"] in seen:
                continue
            seen.add(p["id"])
            rank += 1
            pr = p["prices"]
            div = 10 ** pr.get("currency_minor_unit", 2)
            slug = p["permalink"].rstrip("/").rsplit("/", 1)[-1]
            img = p["images"][0] if p["images"] else None
            out.append({
                "id": p["id"],
                "rank": rank,
                "name": clean_text(p["name"]),
                "slug": slug,
                "price": int(pr["price"]) / div,
                "regular": int(pr["regular_price"] or pr["price"]) / div,
                "onSale": bool(p.get("on_sale")),
                "inStock": bool(p.get("is_in_stock")),
                "cats": [{"slug": c["slug"], "name": clean_text(c["name"])} for c in p.get("categories", [])],
                "imgSrc": (img.get("thumbnail") or img.get("src")) if img else None,
                "desc": clean_text(p.get("short_description")) or clean_text(p.get("description")),
            })
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data/products.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{len(out)} products written to data/products.json")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "raw")
