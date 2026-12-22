"""Browser tests for the public page (Playwright, Chromium)."""
import copy
import json
import os
from datetime import datetime

import pytest

from conftest import ARTIFACTS, ROOT

with open(os.path.join(ROOT, "data", "links.json"), encoding="utf-8") as f:
    REAL = json.load(f)


def active_ids(cfg, now):
    out = []
    for l in cfg["links"]:
        if l.get("active") is False:
            continue
        if l.get("publishFrom") and datetime.fromisoformat(l["publishFrom"]) > now:
            continue
        if l.get("expiresAt") and datetime.fromisoformat(l["expiresAt"]) <= now:
            continue
        out.append(l["id"])
    return out


def serve_config(page, cfg=None, status=200, body=None):
    def handler(route):
        if body is not None:
            route.fulfill(status=status, body=body, content_type="application/json")
        else:
            route.fulfill(status=status, body=json.dumps(cfg), content_type="application/json")
    page.route("**/data/links.json", handler)


def ready(page):
    # selector wait instead of wait_for_function: the page CSP forbids eval-based polling
    page.wait_for_selector("html.is-ready, html.is-error", state="attached")


# ---------- layout at required viewports ----------

@pytest.mark.parametrize("width,height", [(360, 740), (390, 844), (768, 1024), (1440, 900)])
@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_viewports_render_without_overflow(make_page, base_url, width, height, scheme):
    page = make_page(width, height, scheme)
    page.goto(base_url)
    ready(page)
    assert page.locator(".card").count() >= 10
    assert page.evaluate("document.documentElement.scrollWidth") <= width, "horizontal scrolling"
    # every interactive target at least 44px tall (WCAG 2.5.8 target size, we aim higher than 24px)
    small = page.evaluate("""() => [...document.querySelectorAll('.card, .pill, .icon-btn, .social-list a')]
        .filter(e => e.offsetParent !== null && e.getBoundingClientRect().height < 44).map(e => e.className || e.textContent)""")
    assert small == []
    page.wait_for_timeout(500)
    page.screenshot(path=os.path.join(ARTIFACTS, f"page-{width}-{scheme}.png"), full_page=True)
    assert page.errors == []


# ---------- content ----------

def test_renders_logo_name_social_and_legal(make_page, base_url):
    page = make_page()
    page.goto(base_url)
    ready(page)
    assert page.locator("h1").inner_text().startswith("Deutsch-Bulgarische Gesellschaft")
    assert page.evaluate("document.querySelector('.avatar img').naturalWidth") > 0
    hrefs = page.eval_on_selector_all(".social-list a", "els => els.map(e => e.href)")
    assert any("facebook.com" in h for h in hrefs) and any("instagram.com" in h for h in hrefs)
    assert any(h.startswith("mailto:info@donau-nrw.de") for h in hrefs)
    assert page.locator("#imprint-link").get_attribute("href") == "https://www.donau-nrw.de/de/impressum-de/"
    assert "datenschutz" in page.locator("#privacy-link").get_attribute("href")


def test_rendered_links_match_config(make_page, base_url):
    page = make_page()
    page.goto(base_url)
    ready(page)
    shown = page.eval_on_selector_all("[data-id]", "els => els.map(e => e.dataset.id)")
    assert sorted(shown) == sorted(active_ids(REAL, datetime.now()))


def test_external_links_are_safe(make_page, base_url):
    page = make_page()
    page.goto(base_url)
    ready(page)
    bad = page.evaluate("""() => [...document.querySelectorAll('a[href^="https:"]')]
        .filter(a => a.closest('#main, .social') && !(a.rel || '').includes('noopener'))
        .map(a => a.href)""")
    assert bad == []


def test_featured_card(make_page, base_url):
    page = make_page()
    page.goto(base_url)
    ready(page)
    feature = page.locator(".feature")
    assert feature.count() == 1
    assert "Horoteka" in feature.inner_text()
    assert feature.get_attribute("href").startswith("https://www.donau-nrw.de/de/")


# ---------- language ----------

def test_language_switch_and_persistence(make_page, base_url):
    page = make_page()
    page.goto(base_url)
    ready(page)
    assert page.evaluate("document.documentElement.lang") == "de"
    page.click(".lang-btn[data-lang='bg']")
    assert page.evaluate("document.documentElement.lang") == "bg"
    assert page.locator(".lang-btn[data-lang='bg']").get_attribute("aria-pressed") == "true"
    assert "Дунав" in page.locator("h1").inner_text()
    assert page.locator("#copy-btn").inner_text().strip() == "Копирай връзката"
    # language-specific URL is used
    assert page.locator("[data-id='spenden']").get_attribute("href") == "https://www.donau-nrw.de/dareniya/"
    # fallback to the default URL when no BG URL exists
    assert page.locator("[data-id='anmeldung-sprachschule']").get_attribute("href") == "https://www.donau-nrw.de/wp-content/uploads/2026/12/anmeldeformular_bulgarische_schule_donau_2026.pdf"
    page.reload()
    ready(page)
    assert page.evaluate("document.documentElement.lang") == "bg", "language not remembered"
    assert page.evaluate("localStorage.getItem('donau-lang')") == "bg"
    assert page.evaluate("document.cookie") == ""


def test_language_from_query_and_browser(make_page, base_url):
    page = make_page(locale="bg-BG")
    page.goto(base_url)
    ready(page)
    assert page.evaluate("document.documentElement.lang") == "bg"
    page2 = make_page(locale="de-DE")
    page2.goto(base_url + "?lang=bg")
    ready(page2)
    assert page2.evaluate("document.documentElement.lang") == "bg"


# ---------- theme ----------

def test_theme_toggle_and_persistence(make_page, base_url):
    page = make_page(scheme="light")
    page.goto(base_url)
    ready(page)
    bg_light = page.evaluate("getComputedStyle(document.body).backgroundColor")
    page.click("#theme-toggle")
    assert page.evaluate("document.documentElement.dataset.theme") == "dark"
    bg_dark = page.evaluate("getComputedStyle(document.body).backgroundColor")
    assert bg_light != bg_dark
    assert page.locator("#theme-toggle").get_attribute("aria-pressed") == "true"
    page.reload()
    ready(page)
    assert page.evaluate("document.documentElement.dataset.theme") == "dark"
    assert page.evaluate("document.cookie") == ""


def test_system_dark_mode_is_respected(make_page, base_url):
    page = make_page(scheme="dark")
    page.goto(base_url)
    ready(page)
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(12, 21, 40)"


# ---------- expiry / publication ----------

def _expiry_config():
    cfg = copy.deepcopy(REAL)
    base = cfg["links"][-2]  # e-mail link as a template
    def mk(i, **kw):
        l = copy.deepcopy(base)
        l.update(id=i, category="aktuell", url="https://example.org/" + i, order=50, **kw)
        l.pop("urls", None)
        return l
    cfg["links"] += [
        mk("t-expired", expiresAt="2026-12-01"),
        mk("t-expires-today", expiresAt="2026-12-10"),
        mk("t-future", publishFrom="2026-12-11"),
        mk("t-window", publishFrom="2026-12-01", expiresAt="2026-12-31"),
        mk("t-inactive", active=False),
        mk("t-bad-date", expiresAt="31.12.2026"),
        mk("t-expired-featured", featured=True, expiresAt="2026-12-05T18:00:00+01:00"),
    ]
    return cfg


@pytest.mark.parametrize("now,expected_visible,expected_hidden", [
    ("2026-12-09T23:59:00", ["t-expires-today", "t-window"], ["t-expired", "t-future", "t-inactive", "t-bad-date", "t-expired-featured"]),
    ("2026-12-10T00:00:00", ["t-window"], ["t-expires-today", "t-future"]),
    ("2026-12-11T08:00:00", ["t-future", "t-window"], ["t-expired", "t-expires-today"]),
    ("2027-01-01T12:00:00", ["t-future"], ["t-window"]),
])
def test_expiry_and_publication_dates(make_page, base_url, now, expected_visible, expected_hidden):
    page = make_page()
    page.clock.set_fixed_time(datetime.fromisoformat(now))
    serve_config(page, _expiry_config())
    page.goto(base_url)
    ready(page)
    shown = set(page.eval_on_selector_all("[data-id]", "els => els.map(e => e.dataset.id)"))
    for i in expected_visible:
        assert i in shown, f"{i} should be visible at {now}"
    for i in expected_hidden:
        assert i not in shown, f"{i} should be hidden at {now}"


def test_real_expired_event_is_hidden(make_page, base_url):
    page = make_page()
    page.clock.set_fixed_time(datetime(2026, 11, 21, 12, 0))
    page.goto(base_url)
    ready(page)
    assert page.locator("[data-id='weihnachtsfeier-2026']").count() == 1
    page2 = make_page()
    page2.clock.set_fixed_time(datetime(2026, 11, 22, 0, 1))
    page2.goto(base_url)
    ready(page2)
    assert page2.locator("[data-id='weihnachtsfeier-2026']").count() == 0


# ---------- error handling ----------

@pytest.mark.parametrize("status,body", [(404, "not found"), (200, "{ this is not json"), (200, "[]"), (200, '{"site": {}}')])
def test_config_errors_show_friendly_message(make_page, base_url, status, body):
    page = make_page()
    serve_config(page, status=status, body=body)
    page.goto(base_url)
    page.wait_for_selector("html.is-error", state="attached")
    notice = page.locator("#status .notice")
    assert "nicht geladen" in notice.inner_text()
    assert notice.locator("a").get_attribute("href").startswith("https://www.donau-nrw.de/")
    # page chrome still works
    assert page.locator("#imprint-link").is_visible()


def test_invalid_links_are_skipped_not_fatal(make_page, base_url):
    cfg = copy.deepcopy(REAL)
    cfg["links"] += [
        {"id": "evil", "title": {"de": "x"}, "url": "javascript:alert(1)", "category": "aktuell", "icon": "link", "order": 1},
        {"id": "no-url", "title": {"de": "x"}, "category": "aktuell", "icon": "link", "order": 1},
        {"id": "html", "title": {"de": "<img src=x onerror=alert(1)>"}, "url": "https://example.org/", "category": "unknown-cat", "icon": "nope", "order": 1},
    ]
    page = make_page()
    dialogs = []
    page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
    serve_config(page, cfg)
    page.goto(base_url)
    ready(page)
    assert page.locator("[data-id='evil']").count() == 0
    assert page.locator("[data-id='no-url']").count() == 0
    html_card = page.locator("[data-id='html']")
    assert html_card.count() == 1  # unknown category goes to a trailing group
    assert "<img" in html_card.inner_text()  # rendered as text, not markup
    assert dialogs == []


def test_missing_image_falls_back_to_icon(make_page, base_url):
    cfg = copy.deepcopy(REAL)
    for l in cfg["links"]:
        if l["id"] == "spenden":
            l["image"] = "assets/images/does-not-exist.webp"
        if l["id"] == "horoteka":
            l["image"] = "assets/images/also-missing.jpg"
    page = make_page()
    serve_config(page, cfg)
    page.goto(base_url)
    ready(page)
    page.wait_for_timeout(300)
    card = page.locator("[data-id='spenden']")
    assert card.locator("img").count() == 0
    assert card.locator(".card-icon").count() == 1
    assert page.locator(".feature img").count() == 0


# ---------- keyboard + dialog ----------

def test_keyboard_navigation(make_page, base_url):
    page = make_page(1440, 900)
    page.goto(base_url)
    ready(page)
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.className") == "skip-link"
    page.keyboard.press("Enter")
    page.wait_for_timeout(100)
    assert page.evaluate("location.hash") == "#main"
    order = []
    page.goto(base_url)
    ready(page)
    for _ in range(14):
        page.keyboard.press("Tab")
        order.append(page.evaluate("(document.activeElement.dataset.lang || document.activeElement.id || document.activeElement.dataset.id || document.activeElement.getAttribute('aria-label') || document.activeElement.className)"))
    assert order[1:4] == ["de", "bg", "theme-toggle"]
    assert "horoteka" in order  # featured card reachable
    # focus indicator is visible on a card
    page.locator("[data-id='spenden']").focus()
    outline = page.evaluate("getComputedStyle(document.activeElement).outlineStyle")
    assert outline != "none"


def test_qr_dialog_open_download_and_escape(make_page, base_url):
    page = make_page()
    page.goto(base_url)
    ready(page)
    page.click("#qr-btn")
    dialog = page.locator("#qr-dialog")
    assert dialog.evaluate("d => d.open")
    href = page.locator("#qr-download").get_attribute("href")
    assert href.startswith("data:image/png;base64,") and len(href) > 1000
    assert page.locator("#qr-url").inner_text() == base_url
    page.keyboard.press("Escape")
    assert not dialog.evaluate("d => d.open")


def test_copy_link(make_page, base_url):
    page = make_page(permissions=["clipboard-read", "clipboard-write"])
    page.goto(base_url + "?lang=de")
    ready(page)
    page.click("#copy-btn")
    page.wait_for_selector("#toast.show")
    assert page.locator("#toast").inner_text() == "Link kopiert"
    assert page.evaluate("navigator.clipboard.readText()") == base_url  # query string stripped


def test_share_falls_back_to_copy(make_page, base_url):
    page = make_page(permissions=["clipboard-read", "clipboard-write"])
    page.add_init_script("delete Navigator.prototype.share")
    page.goto(base_url)
    ready(page)
    page.click("#share-btn")
    page.wait_for_selector("#toast.show")
    assert page.evaluate("navigator.clipboard.readText()") == base_url


def test_reduced_motion_disables_animation(make_page, base_url):
    page = make_page(reduced_motion="reduce")
    page.goto(base_url)
    ready(page)
    assert page.evaluate("getComputedStyle(document.querySelector('.reveal')).animationName") == "none"


# ---------- privacy ----------

def test_no_third_party_requests(make_page, base_url):
    page = make_page()
    hosts = set()
    page.on("request", lambda r: hosts.add(r.url.split("/")[2]))
    page.goto(base_url)
    ready(page)
    page.wait_for_load_state("networkidle")
    assert hosts == {base_url.split("/")[2]}


# ---------- accessibility (axe-core) ----------

@pytest.mark.parametrize("lang", ["de", "bg"])
@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_axe_no_violations(make_page, base_url, lang, scheme):
    from axe_playwright_python.sync_playwright import Axe
    page = make_page(390, 844, scheme, bypass_csp=True, reduced_motion="reduce")
    page.goto(base_url + "?lang=" + lang)
    ready(page)
    results = Axe().run(page, options={"runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]}})
    violations = results.response["violations"]
    report = [(v["id"], v["impact"], [n["target"] for n in v["nodes"]][:3]) for v in violations]
    assert violations == [], report


# ---------- layout stability (Lighthouse CLS) ----------

@pytest.mark.parametrize("width,height", [(390, 844), (1440, 900)])
def test_no_layout_shift_while_links_load(make_page, base_url, width, height):
    page = make_page(width, height)
    page.add_init_script("""
      window.__cls = 0;
      new PerformanceObserver(list => {
        for (const e of list.getEntries()) if (!e.hadRecentInput) window.__cls += e.value;
      }).observe({ type: 'layout-shift', buffered: true });
    """)
    real = open(os.path.join(ROOT, "data", "links.json"), encoding="utf-8").read()
    page.route("**/data/links.json", lambda route: (page.wait_for_timeout(500), route.fulfill(body=real, content_type="application/json")))
    page.goto(base_url)
    ready(page)
    page.wait_for_timeout(800)
    cls = page.evaluate("window.__cls")
    assert cls < 0.1, f"CLS {cls:.3f}"
