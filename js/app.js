/* Donau Links — renders data/links.json. No dependencies except js/vendor/qrcode.js (MIT).
   Privacy: no cookies, no analytics, no third-party requests. Only localStorage keys
   "donau-lang" and "donau-theme" are used, to remember the visitor's own choice. */
(function () {
  "use strict";

  var CONFIG_URL = "data/links.json";
  var ICONS = "assets/icons/sprite.svg";
  var LANGS = ["de", "bg"];
  var KEY_LANG = "donau-lang";
  var KEY_THEME = "donau-theme";

  var UI = {
    de: {
      skip: "Zum Inhalt springen", settings: "Einstellungen", socialNav: "Soziale Medien",
      shareNav: "Seite teilen", legalNav: "Rechtliches", featured: "Hervorgehoben",
      share: "Teilen", copy: "Link kopieren", qr: "QR-Code", qrTitle: "QR-Code für diese Seite",
      qrDownload: "QR-Code herunterladen (PNG)", close: "Schließen",
      imprint: "Impressum", privacy: "Datenschutzerklärung",
      noTracking: "Keine Cookies, kein Tracking. Sprache und Design werden nur lokal in Ihrem Browser gespeichert.",
      themeToDark: "Dunkles Design aktivieren", themeToLight: "Helles Design aktivieren",
      logoAlt: "Logo: Rosette der Gesellschaft „Donau“",
      copied: "Link kopiert", copyFailed: "Kopieren nicht möglich – bitte Adresse manuell kopieren",
      shareText: "Alle Links der Deutsch-Bulgarischen Gesellschaft „Donau“",
      featuredKicker: "Aktuell", more: "Mehr erfahren", opensPdf: "PDF",
      loadError: "Die Links konnten gerade nicht geladen werden.",
      loadErrorHint: "Alle Informationen finden Sie auch auf unserer Website:",
      empty: "Zurzeit sind keine Links verfügbar.",
      title: "Donau Links – Deutsch-Bulgarische Gesellschaft „Donau“ NRW e.V.",
      description: "Alle Links der Deutsch-Bulgarischen Gesellschaft „Donau“ NRW e.V. in Düsseldorf: Volkstanz, Sprachschule, Mitgliedschaft, Spenden und Veranstaltungen."
    },
    bg: {
      skip: "Към съдържанието", settings: "Настройки", socialNav: "Социални мрежи",
      shareNav: "Споделяне", legalNav: "Правна информация", featured: "Акцент",
      share: "Сподели", copy: "Копирай връзката", qr: "QR код", qrTitle: "QR код за тази страница",
      qrDownload: "Изтегли QR кода (PNG)", close: "Затвори",
      imprint: "Impressum", privacy: "Защита на данните",
      noTracking: "Без бисквитки и без проследяване. Езикът и темата се запазват само локално във вашия браузър.",
      themeToDark: "Включи тъмна тема", themeToLight: "Включи светла тема",
      logoAlt: "Лого: розетата на дружество „Дунав“",
      copied: "Връзката е копирана", copyFailed: "Копирането не е възможно – копирайте адреса ръчно",
      shareText: "Всички връзки на Германо-българско дружество „Дунав“",
      featuredKicker: "Актуално", more: "Научете повече", opensPdf: "PDF",
      loadError: "В момента връзките не могат да бъдат заредени.",
      loadErrorHint: "Цялата информация е налична и на нашия уебсайт:",
      empty: "В момента няма налични връзки.",
      title: "Donau Links – Германо-българско дружество „Дунав“ NRW e.V.",
      description: "Всички връзки на Германо-българско дружество „Дунав“ NRW e.V. в Дюселдорф: народни танци, училище по български език, членство, дарения и събития."
    }
  };

  var state = { lang: "de", config: null };
  var $ = function (id) { return document.getElementById(id); };

  /* ---------- helpers ---------- */

  function store(key, value) { try { localStorage.setItem(key, value); } catch (e) { /* private mode */ } }
  function read(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }

  function t(key) { return (UI[state.lang] && UI[state.lang][key]) || UI.de[key] || key; }

  /** Pick the text for the current language from {de, bg}; falls back to the other language. */
  function pick(obj) {
    if (!obj) return "";
    if (typeof obj === "string") return obj;
    return obj[state.lang] || obj.de || obj.bg || "";
  }

  /** Only allow https, mailto and tel links. Everything else is dropped. */
  function safeUrl(url) {
    if (typeof url !== "string") return null;
    var u = url.trim();
    if (/^https:\/\//i.test(u) || /^mailto:[^\s]+$/i.test(u) || /^tel:\+?[0-9 ()-]+$/i.test(u)) return u;
    return null;
  }

  /** Relative asset paths only (no protocol, no "..") so images stay local. */
  function safeAsset(path) {
    if (typeof path !== "string" || !path) return null;
    if (/^[a-z]+:/i.test(path) || path.indexOf("..") !== -1 || path.charAt(0) === "/") return null;
    return path;
  }

  /** "2026-11-22" means local midnight of that day; full ISO strings are used as given. */
  function parseDate(value) {
    if (!value) return null;
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
    var d = m ? new Date(+m[1], +m[2] - 1, +m[3]) : new Date(value);
    return isNaN(d.getTime()) ? null : d;
  }

  function isVisible(item, now) {
    if (!item || item.active === false) return false;
    var from = parseDate(item.publishFrom);
    var until = parseDate(item.expiresAt);
    if (item.publishFrom && !from) return false;   // malformed date: hide rather than guess
    if (item.expiresAt && !until) return false;
    if (from && now < from) return false;
    if (until && now >= until) return false;
    return true;
  }

  function linkUrl(item) {
    var byLang = item.urls && item.urls[state.lang];
    return safeUrl(byLang) || safeUrl(item.url);
  }

  function byOrder(a, b) { return (a.order || 0) - (b.order || 0); }

  function icon(name, cls) {
    var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", cls || "i");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
    var use = document.createElementNS("http://www.w3.org/2000/svg", "use");
    use.setAttribute("href", ICONS + "#" + (name || "link"));
    svg.appendChild(use);
    return svg;
  }

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }

  function decorateLink(a, url) {
    a.href = url;
    if (/^https:/i.test(url)) a.rel = "noopener noreferrer";
  }

  function pageUrl() { return location.origin + location.pathname; }

  /* ---------- validation ---------- */

  function validate(cfg) {
    if (!cfg || typeof cfg !== "object") throw new Error("config is not an object");
    if (!cfg.site || typeof cfg.site !== "object") throw new Error("config.site missing");
    if (!Array.isArray(cfg.links)) throw new Error("config.links must be an array");
    if (!Array.isArray(cfg.categories)) cfg.categories = [];
    var seen = {};
    cfg.links = cfg.links.filter(function (l) {
      var ok = l && typeof l.id === "string" && !seen[l.id] && l.title && (safeUrl(l.url) || (l.urls && (safeUrl(l.urls.de) || safeUrl(l.urls.bg))));
      if (!ok && window.console) console.warn("[donau-links] skipped invalid link", l && l.id);
      if (ok) seen[l.id] = true;
      return ok;
    });
    return cfg;
  }

  /* ---------- rendering ---------- */

  function renderCard(item, index) {
    var url = linkUrl(item);
    if (!url) return null;
    var li = el("li", "reveal");
    li.style.setProperty("--i", index);
    var a = el("a", "card");
    decorateLink(a, url);
    a.dataset.id = item.id;

    var media = el("span", "card-icon");
    media.appendChild(icon(item.icon));
    var img = safeAsset(item.image);
    if (img) {
      var thumb = el("img", "card-thumb");
      thumb.alt = "";
      thumb.loading = "lazy";
      thumb.decoding = "async";
      thumb.width = 56; thumb.height = 56;
      thumb.addEventListener("error", function () { thumb.replaceWith(media); });
      thumb.src = img;
      a.appendChild(thumb);
    } else {
      a.appendChild(media);
    }

    var body = el("span", "card-body");
    body.appendChild(el("span", "card-title", pick(item.title)));
    var desc = pick(item.description);
    if (desc) body.appendChild(el("span", "card-desc", desc));
    a.appendChild(body);
    a.appendChild(icon("arrow", "card-arrow"));
    li.appendChild(a);
    return li;
  }

  function renderFeature(item) {
    var url = linkUrl(item);
    if (!url) return null;
    var a = el("a", "feature reveal");
    decorateLink(a, url);
    a.dataset.id = item.id;
    var img = safeAsset(item.image);
    if (img) {
      var pic = el("img", "feature-img");
      pic.alt = "";
      pic.decoding = "async";
      pic.width = 640; pic.height = 360;
      pic.addEventListener("error", function () { pic.remove(); });
      pic.src = img;
      a.appendChild(pic);
    }
    var body = el("span", "feature-body");
    body.appendChild(el("span", "feature-kicker", t("featuredKicker")));
    body.appendChild(el("span", "feature-title", pick(item.title)));
    if (item.meta) body.appendChild(el("span", "feature-meta", pick(item.meta)));
    if (item.description) body.appendChild(el("span", "feature-desc", pick(item.description)));
    var cta = el("span", "feature-cta", t("more"));
    cta.appendChild(icon("arrow"));
    body.appendChild(cta);
    a.appendChild(body);
    return a;
  }

  function renderSocial(site) {
    var list = $("social-list");
    list.textContent = "";
    (site.social || []).forEach(function (s) {
      var url = s && s.active !== false && safeUrl(s.url);
      if (!url) return;
      var li = el("li");
      var a = el("a");
      decorateLink(a, url);
      a.setAttribute("aria-label", pick(s.label) || s.id);
      a.title = pick(s.label) || s.id;
      a.appendChild(icon(s.icon || s.id));
      li.appendChild(a);
      list.appendChild(li);
    });
  }

  function renderLinks(cfg) {
    var now = new Date();
    var visible = cfg.links.filter(function (l) { return isVisible(l, now); }).sort(byOrder);

    var featured = visible.filter(function (l) { return l.featured === true; });
    var fWrap = $("featured"), fList = $("featured-list");
    fList.textContent = "";
    featured.forEach(function (l) { var n = renderFeature(l); if (n) fList.appendChild(n); });
    fWrap.hidden = !fList.children.length;

    var container = $("sections");
    container.textContent = "";
    var cats = cfg.categories.slice().sort(byOrder);
    var known = {};
    cats.forEach(function (c) { known[c.id] = true; });
    // links with unknown category still show up, in a trailing untitled group
    if (visible.some(function (l) { return !known[l.category]; })) cats.push({ id: "__other", title: null });

    var counter = 0;
    cats.forEach(function (cat) {
      var items = visible.filter(function (l) {
        if (l.featured === true) return false;
        return cat.id === "__other" ? !known[l.category] : l.category === cat.id;
      });
      if (!items.length) return;
      var section = el("section", "section");
      var headingId = "cat-" + cat.id;
      section.setAttribute("aria-labelledby", headingId);
      var h = el("h2", "section-title", cat.title ? pick(cat.title) : "Links");
      h.id = headingId;
      section.appendChild(h);
      var ul = el("ul", "link-list");
      items.forEach(function (item) { var li = renderCard(item, counter++); if (li) ul.appendChild(li); });
      section.appendChild(ul);
      container.appendChild(section);
    });

    if (!container.children.length && fWrap.hidden) showStatus(t("empty"), false);
  }

  function renderSite(cfg) {
    var site = cfg.site;
    $("site-name").textContent = pick(site.name) || $("site-name").textContent;
    $("site-location").textContent = pick(site.location);
    $("site-intro").textContent = pick(site.intro);
    var legal = site.legal || {};
    var imp = safeUrl(pick(legal.imprint)); if (imp) $("imprint-link").href = imp;
    var priv = safeUrl(pick(legal.privacy)); if (priv) $("privacy-link").href = priv;
    renderSocial(site);
  }

  function showStatus(message, withLink) {
    var box = $("status");
    box.textContent = "";
    var n = el("div", "notice");
    n.appendChild(el("p", null, message));
    if (withLink) {
      var p = el("p");
      p.appendChild(document.createTextNode(t("loadErrorHint") + " "));
      var a = el("a", null, "www.donau-nrw.de");
      a.href = state.lang === "bg" ? "https://www.donau-nrw.de/" : "https://www.donau-nrw.de/de/home-bg/";
      p.appendChild(a);
      n.appendChild(p);
    }
    box.appendChild(n);
  }

  /* ---------- language ---------- */

  function detectLang() {
    var q = new URLSearchParams(location.search).get("lang");
    if (LANGS.indexOf(q) !== -1) return q;
    var saved = read(KEY_LANG);
    if (LANGS.indexOf(saved) !== -1) return saved;
    var nav = (navigator.languages || [navigator.language || ""]).join(",").toLowerCase();
    return /(^|,)bg/.test(nav) ? "bg" : "de";
  }

  function applyLang(lang, persist) {
    state.lang = lang;
    if (persist) store(KEY_LANG, lang);
    document.documentElement.lang = lang;
    document.title = t("title");
    var meta = document.querySelector('meta[name="description"]');
    if (meta) meta.setAttribute("content", t("description"));

    document.querySelectorAll("[data-i18n]").forEach(function (n) { n.textContent = t(n.getAttribute("data-i18n")); });
    document.querySelectorAll("[data-i18n-aria]").forEach(function (n) { n.setAttribute("aria-label", t(n.getAttribute("data-i18n-aria"))); });
    document.querySelectorAll("[data-i18n-alt]").forEach(function (n) { n.setAttribute("alt", t(n.getAttribute("data-i18n-alt"))); });
    document.querySelectorAll(".lang-btn").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-lang") === lang));
    });
    updateThemeLabel();
    if (state.config) { renderSite(state.config); renderLinks(state.config); }
  }

  /* ---------- theme ---------- */

  function effectiveTheme() {
    var attr = document.documentElement.getAttribute("data-theme");
    if (attr === "light" || attr === "dark") return attr;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function updateThemeLabel() {
    var btn = $("theme-toggle");
    var dark = effectiveTheme() === "dark";
    btn.setAttribute("aria-label", t(dark ? "themeToLight" : "themeToDark"));
    btn.setAttribute("aria-pressed", String(dark));
    var meta = document.querySelectorAll('meta[name="theme-color"]');
    meta.forEach(function (m) { m.setAttribute("content", dark ? "#0c1528" : "#f7f3ea"); });
  }

  function toggleTheme() {
    var next = effectiveTheme() === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    store(KEY_THEME, next);
    updateThemeLabel();
  }

  /* ---------- share / copy / QR ---------- */

  var toastTimer;
  function toast(msg) {
    var n = $("toast");
    n.textContent = msg;
    n.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { n.classList.remove("show"); }, 2600);
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return legacyCopy(text); });
    }
    return Promise.resolve(legacyCopy(text));
  }

  function legacyCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    ta.remove();
    return ok;
  }

  function doCopy() {
    copyText(pageUrl()).then(function (ok) { toast(ok ? t("copied") : t("copyFailed")); });
  }

  function doShare() {
    var data = { title: document.title, text: t("shareText"), url: pageUrl() };
    if (navigator.share) {
      navigator.share(data).catch(function (err) { if (err && err.name !== "AbortError") doCopy(); });
    } else {
      doCopy();
    }
  }

  function drawQr(canvas, text) {
    if (typeof window.qrcode !== "function") throw new Error("QR library missing");
    var qr = window.qrcode(0, "M");
    qr.addData(text);
    qr.make();
    var count = qr.getModuleCount();
    var quiet = 4;
    var scale = Math.max(4, Math.floor(640 / (count + quiet * 2)));
    var size = (count + quiet * 2) * scale;
    canvas.width = size; canvas.height = size;
    var ctx = canvas.getContext("2d");
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, size, size);
    ctx.fillStyle = "#0c1d3c";
    for (var r = 0; r < count; r++) {
      for (var c = 0; c < count; c++) {
        if (qr.isDark(r, c)) ctx.fillRect((c + quiet) * scale, (r + quiet) * scale, scale, scale);
      }
    }
  }

  function openQr() {
    var dialog = $("qr-dialog");
    var url = pageUrl();
    try {
      drawQr($("qr-canvas"), url);
      $("qr-download").href = $("qr-canvas").toDataURL("image/png");
      $("qr-download").hidden = false;
    } catch (e) {
      $("qr-download").hidden = true;
    }
    $("qr-canvas").setAttribute("aria-label", t("qr") + ": " + url);
    $("qr-url").textContent = url;
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
  }

  function closeQr() {
    var dialog = $("qr-dialog");
    if (typeof dialog.close === "function") dialog.close(); else dialog.removeAttribute("open");
    $("qr-btn").focus();
  }

  /* ---------- boot ---------- */

  function bind() {
    document.querySelectorAll(".lang-btn").forEach(function (b) {
      b.addEventListener("click", function () { applyLang(b.getAttribute("data-lang"), true); });
    });
    $("theme-toggle").addEventListener("click", toggleTheme);
    $("share-btn").addEventListener("click", doShare);
    $("copy-btn").addEventListener("click", doCopy);
    $("qr-btn").addEventListener("click", openQr);
    $("qr-close").addEventListener("click", closeQr);
    $("qr-dialog").addEventListener("click", function (e) { if (e.target === e.currentTarget) closeQr(); });
    if (window.matchMedia) {
      var mq = window.matchMedia("(prefers-color-scheme: dark)");
      if (mq.addEventListener) mq.addEventListener("change", updateThemeLabel);
    }
    $("year").textContent = String(new Date().getFullYear());
  }

  function load() {
    return fetch(CONFIG_URL, { cache: "no-cache", credentials: "same-origin" })
      .then(function (res) { if (!res.ok) throw new Error("HTTP " + res.status); return res.json(); })
      .then(function (cfg) {
        state.config = validate(cfg);
        renderSite(state.config);
        renderLinks(state.config);
        document.documentElement.classList.add("is-ready");
      })
      .catch(function (err) {
        if (window.console) console.error("[donau-links] could not load configuration:", err);
        document.documentElement.classList.add("is-error");
        showStatus(t("loadError"), true);
      });
  }

  // exposed for tests and for maintainers debugging in the console
  window.DonauLinks = { isVisible: isVisible, parseDate: parseDate, safeUrl: safeUrl };

  function init() {
    bind();
    applyLang(detectLang(), false);
    load();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
