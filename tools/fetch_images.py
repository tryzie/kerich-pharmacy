#!/usr/bin/env python3
"""Download each product image once and convert it to small WebP files.

Writes docs/img/p/<id>-300.webp (grids) and docs/img/p/<id>-600.webp (product page).
Skips images already converted, so it is safe to re-run. Needs ImageMagick (`convert`).
Runs with low concurrency on purpose: the live host hits its resource limit easily.
"""
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/img/p"
WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 3


def work(p):
    src = p.get("imgSrc")
    if not src:
        return "noimg"
    small, big = OUT / f"{p['id']}-300.webp", OUT / f"{p['id']}-600.webp"
    if small.exists() and big.exists():
        return "cached"
    for attempt in range(4):
        try:
            req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0 (demo image optimiser)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with tempfile.NamedTemporaryFile(suffix=Path(src).suffix) as tmp:
                tmp.write(data)
                tmp.flush()
                for size, dest, q in ((300, small, 68), (600, big, 72)):
                    subprocess.run(["convert", tmp.name + "[0]", "-background", "white", "-alpha", "remove",
                                    "-resize", f"{size}x{size}", "-gravity", "center", "-extent", f"{size}x{size}",
                                    "-strip", "-quality", str(q), str(dest)], check=True)
            time.sleep(0.3)
            return "ok"
        except Exception as e:  # noqa: BLE001 - retry any network/convert failure
            err = e
            time.sleep(5 * (attempt + 1))
    return f"fail {p['id']}: {err}"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    products = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
    stats = {}
    with ThreadPoolExecutor(WORKERS) as ex:
        for i, res in enumerate(ex.map(work, products), 1):
            key = res.split(" ")[0]
            stats[key] = stats.get(key, 0) + 1
            if key == "fail":
                print(res)
            if i % 100 == 0:
                print(i, stats, flush=True)
    print("done", stats)


if __name__ == "__main__":
    main()
