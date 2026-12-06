#!/usr/bin/env python3
"""Check every URL in data/links.json (active and inactive) and print a Markdown table.

Usage: python tests/check_links.py [--json]
Social networks often block automated requests (HTTP 403/429/999 or a login wall);
those are reported as "manuell prüfen", not as broken.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (compatible; DonauLinksChecker/1.0; link audit)"
BOT_WALLS = ("facebook.com", "instagram.com", "linkedin.com")


def collect(cfg):
    rows = []
    for l in cfg["links"]:
        urls = {"*": l.get("url")}
        urls.update({k: v for k, v in (l.get("urls") or {}).items()})
        seen = set()
        for lang, u in urls.items():
            if u and u not in seen:
                seen.add(u)
                rows.append((l["id"], lang, u, l.get("active", True)))
    for s in cfg["site"].get("social", []):
        rows.append(("social:" + s["id"], "*", s["url"], s.get("active", True)))
    for key, v in cfg["site"]["legal"].items():
        for lang, u in v.items():
            rows.append(("legal:" + key, lang, u, True))
    # de-duplicate identical URLs, keep first owner
    out, seen = [], set()
    for r in rows:
        if r[2] not in seen:
            seen.add(r[2])
            out.append(r)
    return out


def check(url):
    if not url.startswith("https://"):
        return ("n/a", "nicht prüfbar (mailto/tel)")
    req = urllib.request.Request(url.split("#")[0], headers={"User-Agent": UA, "Accept-Language": "de,bg;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            final = r.geturl()
            note = "OK"
            if any(h in url for h in BOT_WALLS) and ("login" in final or "checkpoint" in final):
                note = "Login-Wand – manuell prüfen"
            elif final.rstrip("/") != url.split("#")[0].rstrip("/"):
                note = "OK (Weiterleitung → " + final + ")"
            return (str(r.status), note)
    except urllib.error.HTTPError as e:
        if e.code in (403, 429, 999) and any(h in url for h in BOT_WALLS):
            return (str(e.code), "Bot-Sperre – manuell prüfen")
        return (str(e.code), "FEHLER")
    except Exception as e:  # network, TLS, timeout
        return ("–", "FEHLER: " + type(e).__name__)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    with open(os.path.join(ROOT, "data", "links.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    rows = collect(cfg)
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda r: check(r[2]), rows))
    if "--json" in sys.argv:
        print(json.dumps([dict(id=r[0], lang=r[1], url=r[2], active=r[3], status=s, note=n)
                          for r, (s, n) in zip(rows, results)], ensure_ascii=False, indent=1))
    else:
        print("| ID | Sprache | Aktiv | HTTP | Ergebnis | URL |")
        print("|---|---|---|---|---|---|")
        for (lid, lang, url, active), (status, note) in zip(rows, results):
            print(f"| {lid} | {lang} | {'ja' if active else 'nein'} | {status} | {note} | {url} |")
    broken = [r for r, (s, n) in zip(rows, results) if n.startswith("FEHLER") and r[3]]
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
