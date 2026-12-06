#!/usr/bin/env python3
"""Validate data/links.json. Standard library only.

Usage:  python tests/validate_config.py [path/to/links.json]
Exit code 0 = valid (warnings allowed), 1 = errors found.
Messages are German first because board members read them in GitHub Actions.
"""
import json
import os
import re
import sys
from datetime import date, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = os.path.join(ROOT, "data", "links.json")
SPRITE = os.path.join(ROOT, "assets", "icons", "sprite.svg")
LANGS = ("de", "bg")
URL_RE = re.compile(r"^(https://[^\s]+|mailto:[^\s@]+@[^\s@]+|tel:\+?[0-9 ()-]+)$", re.I)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:\d{2})?)?$")
LINK_KEYS = {"id", "title", "description", "meta", "url", "urls", "category", "icon", "image",
             "order", "active", "featured", "publishFrom", "expiresAt", "note"}


def icon_ids():
    with open(SPRITE, encoding="utf-8") as f:
        return set(re.findall(r'<symbol id="([^"]+)"', f.read()))


def parse_date(value):
    if not isinstance(value, str) or not DATE_RE.match(value):
        return None
    try:
        if len(value) == 10:
            return date.fromisoformat(value)
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def validate(cfg, base_dir=ROOT):
    errors, warnings = [], []
    icons = icon_ids()

    def err(where, msg):
        errors.append(f"{where}: {msg}")

    def warn(where, msg):
        warnings.append(f"{where}: {msg}")

    def check_i18n(where, obj, field, required=True):
        if obj is None:
            if required:
                err(where, f"'{field}' fehlt / missing")
            return
        if not isinstance(obj, dict):
            err(where, f"'{field}' muss ein Objekt {{\"de\": …, \"bg\": …}} sein")
            return
        for lang in LANGS:
            v = obj.get(lang)
            if not isinstance(v, str) or not v.strip():
                (err if required and lang == "de" else warn)(where, f"'{field}.{lang}' fehlt oder ist leer")

    def check_url(where, url, field="url"):
        if not isinstance(url, str) or not URL_RE.match(url.strip()):
            err(where, f"'{field}' ist keine erlaubte Adresse (nur https://, mailto:, tel:): {url!r}")

    if not isinstance(cfg, dict):
        return ["Wurzel muss ein JSON-Objekt sein"], warnings

    site = cfg.get("site")
    if not isinstance(site, dict):
        err("site", "fehlt")
    else:
        check_i18n("site", site.get("name"), "name")
        check_i18n("site", site.get("intro"), "intro")
        legal = site.get("legal") or {}
        for key in ("imprint", "privacy"):
            item = legal.get(key)
            if not isinstance(item, dict):
                err("site.legal", f"'{key}' fehlt (Impressum/Datenschutz sind Pflicht)")
            else:
                for lang in LANGS:
                    check_url(f"site.legal.{key}", item.get(lang), lang)
        logo = site.get("logo")
        if logo and not os.path.isfile(os.path.join(base_dir, logo)):
            err("site.logo", f"Datei nicht gefunden: {logo}")
        for i, s in enumerate(site.get("social") or []):
            where = f"site.social[{i}]"
            if not isinstance(s, dict):
                err(where, "muss ein Objekt sein")
                continue
            check_url(where, s.get("url"))
            if s.get("icon", s.get("id")) not in icons:
                err(where, f"unbekanntes Icon '{s.get('icon')}'")

    cats = cfg.get("categories")
    cat_ids = set()
    if not isinstance(cats, list) or not cats:
        err("categories", "muss eine nicht-leere Liste sein")
    else:
        for i, c in enumerate(cats):
            where = f"categories[{i}]"
            cid = c.get("id") if isinstance(c, dict) else None
            if not isinstance(cid, str) or not cid:
                err(where, "'id' fehlt")
                continue
            if cid in cat_ids:
                err(where, f"doppelte Kategorie-id '{cid}'")
            cat_ids.add(cid)
            check_i18n(f"categories[{cid}]", c.get("title"), "title")

    links = cfg.get("links")
    if not isinstance(links, list):
        err("links", "muss eine Liste sein")
        links = []
    ids = set()
    for i, link in enumerate(links):
        if not isinstance(link, dict):
            err(f"links[{i}]", "muss ein Objekt sein")
            continue
        lid = link.get("id")
        where = f"links[{i}] ({lid})"
        if not isinstance(lid, str) or not re.match(r"^[a-z0-9][a-z0-9-]*$", lid or ""):
            err(where, "'id' muss klein geschrieben sein, nur a-z, 0-9 und '-'")
        elif lid in ids:
            err(where, f"doppelte id '{lid}'")
        ids.add(lid)
        unknown = set(link) - LINK_KEYS
        if unknown:
            warn(where, f"unbekannte Felder werden ignoriert: {', '.join(sorted(unknown))} (Tippfehler?)")
        check_i18n(where, link.get("title"), "title")
        check_i18n(where, link.get("description"), "description", required=False)
        if "meta" in link:
            check_i18n(where, link.get("meta"), "meta", required=False)
        check_url(where, link.get("url"))
        urls = link.get("urls")
        if urls is not None:
            if not isinstance(urls, dict):
                err(where, "'urls' muss ein Objekt {\"de\": …, \"bg\": …} sein")
            else:
                for lang, u in urls.items():
                    if lang not in LANGS:
                        err(where, f"'urls.{lang}': nur 'de' und 'bg' erlaubt")
                    check_url(where, u, f"urls.{lang}")
        if link.get("category") not in cat_ids:
            err(where, f"unbekannte Kategorie '{link.get('category')}' (erlaubt: {', '.join(sorted(cat_ids))})")
        if link.get("icon") not in icons:
            err(where, f"unbekanntes Icon '{link.get('icon')}' (erlaubt: {', '.join(sorted(icons))})")
        if not isinstance(link.get("order"), int) or isinstance(link.get("order"), bool):
            err(where, "'order' muss eine ganze Zahl sein")
        for flag in ("active", "featured"):
            if flag in link and not isinstance(link[flag], bool):
                err(where, f"'{flag}' muss true oder false sein (ohne Anführungszeichen)")
        image = link.get("image")
        if image:
            if re.match(r"^[a-z]+:", image, re.I) or ".." in image or image.startswith("/"):
                err(where, "'image' muss ein relativer Pfad wie assets/images/bild.webp sein")
            elif not os.path.isfile(os.path.join(base_dir, image)):
                err(where, f"Bild nicht gefunden: {image}")
        start = end = None
        for key in ("publishFrom", "expiresAt"):
            if key in link:
                d = parse_date(link[key])
                if d is None:
                    err(where, f"'{key}' muss ein Datum wie 2027-03-31 sein, ist {link[key]!r}")
                elif key == "publishFrom":
                    start = d
                else:
                    end = d
        if start and end and type(start) is type(end) and end <= start:
            err(where, "'expiresAt' liegt vor 'publishFrom'")
        if end is not None and link.get("active", True):
            today = date.today()
            end_day = end if isinstance(end, date) and not isinstance(end, datetime) else end.date()
            if end_day <= today:
                warn(where, f"abgelaufen seit {end_day.isoformat()} – wird nicht mehr angezeigt (kann gelöscht werden)")

    featured = [l for l in links if isinstance(l, dict) and l.get("featured") and l.get("active", True)]
    if len(featured) > 2:
        warn("links", f"{len(featured)} hervorgehobene Links – empfohlen sind höchstens 2")
    return errors, warnings


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    path = argv[1] if len(argv) > 1 else DEFAULT
    try:
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    except json.JSONDecodeError as e:
        print(f"FEHLER: {path} ist kein gültiges JSON – Zeile {e.lineno}, Spalte {e.colno}: {e.msg}")
        print("Tipp: Oft fehlt ein Komma oder es steht ein Komma zu viel vor } oder ].")
        return 1
    except OSError as e:
        print(f"FEHLER: {path} kann nicht gelesen werden: {e}")
        return 1
    errors, warnings = validate(cfg)
    for w in warnings:
        print(f"Hinweis: {w}")
    for e in errors:
        print(f"FEHLER:  {e}")
    n = len(cfg.get("links", []))
    if errors:
        print(f"\n{len(errors)} Fehler in {path}. Bitte korrigieren.")
        return 1
    print(f"OK: {path} ist gültig ({n} Links, {len(warnings)} Hinweise).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
