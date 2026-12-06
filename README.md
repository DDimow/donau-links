# Donau Links

Die Link-Seite („Link in Bio“) der **Deutsch-Bulgarischen Gesellschaft „Donau“ NRW e.V.**, Düsseldorf.
Eine schlanke, eigene Alternative zu Linktree: eine statische Seite, gehostet kostenlos auf GitHub Pages, ohne Cookies, ohne Tracking, zweisprachig (Deutsch / Български).

Geplante Adresse: **https://links.donau-nrw.de**

---

## Inhalt

1. [Für den Vorstand: Links ändern ohne Programmierkenntnisse](#1-für-den-vorstand-links-ändern)
2. [Felder in links.json](#2-felder-in-linksjson)
3. [Veröffentlichung & eigene Domain (DNS)](#3-veröffentlichung--eigene-domain)
4. [Datenschutz & offene rechtliche Fragen](#4-datenschutz--offene-fragen)
5. [Technik & Tests](#5-technik--tests)

---

## 1. Für den Vorstand: Links ändern

**Alle Inhalte stehen in einer einzigen Datei: [`data/links.json`](data/links.json).** HTML oder JavaScript muss niemand anfassen.

### Einen Link ändern (im Browser, ca. 3 Minuten)

1. Auf GitHub die Datei **`data/links.json`** öffnen.
2. Oben rechts auf das **Stift-Symbol** ✏️ („Edit this file“) klicken.
3. Den Text ändern, z. B. eine Adresse oder Beschreibung. **Nur den Text zwischen den Anführungszeichen ändern.**
4. Unten auf **„Commit changes…“** klicken → **„Create a new branch … and start a pull request“** wählen → **„Propose changes“**.
5. GitHub prüft die Datei automatisch (grüner Haken ✅ oder rotes Kreuz ❌, ca. 2–4 Minuten).
   - ❌ → auf „Details“ klicken. Die Meldung sagt auf Deutsch, was falsch ist (z. B. *„Zeile 42: Komma fehlt“*).
   - ✅ → **„Merge pull request“** klicken. Nach ca. 1 Minute ist die Änderung online.

### Einen neuen Termin hinzufügen

Kopieren Sie diesen Block und fügen Sie ihn in die Liste `"links": [ … ]` ein (nach einem bestehenden `},`):

```json
{
  "id": "sommerfest-2027",
  "category": "aktuell",
  "order": 2,
  "active": true,
  "featured": false,
  "icon": "calendar",
  "title": { "de": "Sommerfest 2027", "bg": "Лятно парти 2027" },
  "description": { "de": "Sa, 12.06.2027, 15:00 Uhr – alle sind willkommen!", "bg": "Събота, 12.06.2027, 15:00 ч. – всички са добре дошли!" },
  "url": "https://www.facebook.com/events/…",
  "publishFrom": "2027-05-01",
  "expiresAt": "2027-06-13"
},
```

- **`expiresAt`**: An diesem Tag (ab 0:00 Uhr) **verschwindet** der Termin automatisch. Für eine Veranstaltung am 12.06. also den **Folgetag** 13.06. eintragen.
- **`publishFrom`**: Erst ab diesem Tag sichtbar (optional).
- **`"featured": true`**: Der Termin erscheint groß oben als Karte. Bitte höchstens 1–2 gleichzeitig.
- **`"active": false`**: Link vorübergehend ausblenden, ohne ihn zu löschen.

### Häufige Fehler

| Fehler | Richtig |
|---|---|
| Komma fehlt zwischen zwei `{ … }`-Blöcken | `},` zwischen den Blöcken |
| Komma nach dem **letzten** Eintrag einer Liste | kein Komma vor `]` |
| `"active": "false"` | `"active": false` (ohne Anführungszeichen) |
| Datum `31.12.2026` | `2026-12-31` |
| `http://…` | nur `https://…`, `mailto:` oder `tel:` |
| Zwei Links mit derselben `id` | jede `id` nur einmal |

### Bilder für Termine

1. Bild verkleinern (max. 1200 px breit, am besten `.webp` oder `.jpg`, unter 200 KB).
2. Auf GitHub in den Ordner `assets/images/` gehen → **„Add file“ → „Upload files“**.
3. Im Link `"image": "assets/images/dateiname.webp"` eintragen.
4. **Nur Bilder verwenden, für die der Verein die Rechte hat** und auf denen abgebildete Personen einverstanden sind (besonders bei Kindern!).

Fehlt ein Bild, zeigt die Seite automatisch das Symbol an.

### Verfügbare Symbole (`icon`)

`calendar` Termin · `dance` Tanz · `child` Kinder · `school` Schule · `music` Chor/Musik · `users` Mitglieder · `document` Formular/PDF · `folder` Dokumente · `card` Bezahlen · `heart` Spenden · `info` Info · `handshake` Partner · `news` Neuigkeiten · `globe` Website · `pin` Ort/Kontakt · `mail` E-Mail · `whatsapp` · `facebook` · `instagram` · `youtube` · `linkedin` · `link` sonstiger Link

### Kategorien

Die Abschnitte (`aktuell`, `mitmachen`, `verein`, `kontakt`) stehen unter `"categories"`. Reihenfolge über `order`, Überschriften über `title.de` / `title.bg`.

> ⚠️ **Alles in `links.json` ist öffentlich lesbar**, auch Felder wie `note` und inaktive Links. Keine privaten Telefonnummern, Adressen oder internen Informationen eintragen.

---

## 2. Felder in links.json

| Feld | Pflicht | Bedeutung |
|---|---|---|
| `id` | ja | eindeutiger Name, nur `a-z`, `0-9`, `-` |
| `title.de` / `title.bg` | de: ja | Titel (fehlt `bg`, wird Deutsch angezeigt) |
| `description.de` / `.bg` | nein | Kurzbeschreibung |
| `meta.de` / `.bg` | nein | Zeile mit Datum/Ort, nur auf der hervorgehobenen Karte |
| `url` | ja | Standard-Adresse |
| `urls.de` / `urls.bg` | nein | Abweichende Adresse je Sprache |
| `category` | ja | ID einer Kategorie |
| `icon` | ja | siehe Liste oben |
| `image` | nein | relativer Pfad, z. B. `assets/images/fest.webp` |
| `order` | ja | Reihenfolge innerhalb der Kategorie (1, 2, 3 …) |
| `active` | nein | `false` = ausgeblendet (Standard: `true`) |
| `featured` | nein | `true` = große Karte oben |
| `publishFrom` | nein | sichtbar ab Datum `JJJJ-MM-TT` (oder `2027-05-01T18:00:00+02:00`) |
| `expiresAt` | nein | ausgeblendet ab Datum (ab 0:00 Uhr Ortszeit des Besuchers) |
| `note` | nein | Notiz für Bearbeiter (wird nicht angezeigt, ist aber öffentlich) |

Außerdem unter `site`: Name, Einleitung, Logo, Social-Media-Profile, Impressum/Datenschutz.
Ein Schema für Editoren mit Autovervollständigung liegt in [`data/links.schema.json`](data/links.schema.json).

---

## 3. Veröffentlichung & eigene Domain

### GitHub Pages einschalten (einmalig)

1. Repository → **Settings → Pages** → *Build and deployment* → **Source: „GitHub Actions“**.
2. Bei jedem Merge in `main` veröffentlicht die Action **„Veröffentlichen (GitHub Pages)“** die Seite. Zusätzlich läuft sie täglich.
3. Vorläufige Adresse: `https://<konto>.github.io/donau-links/`. Die Seite funktioniert dort und unter der eigenen Domain, weil alle Pfade relativ sind.

### Eigene Domain `links.donau-nrw.de` (erst nach Freigabe durch den Vorstand!)

> An der bestehenden Website und den DNS-Einstellungen wurde **nichts** geändert.

1. Beim DNS-Anbieter von `donau-nrw.de` (laut Datenschutzerklärung IONOS) einen Eintrag anlegen:

   | Typ | Name/Host | Wert | TTL |
   |---|---|---|---|
   | `CNAME` | `links` | `<konto>.github.io.` | 3600 |

   `<konto>` = GitHub-Benutzer oder -Organisation, dem das Repository gehört (aktuell `ddimow`). Die bestehende Website `www.donau-nrw.de` ist davon **nicht** betroffen.
2. Empfohlen: unter GitHub **Settings → Pages → „Verified domains“** die Domain `donau-nrw.de` verifizieren (TXT-Eintrag `_github-pages-challenge-<konto>`). Das schützt vor Übernahme der Subdomain durch Dritte.
3. In diesem Repository eine Datei **`CNAME`** (ohne Endung) mit dem Inhalt `links.donau-nrw.de` anlegen **oder** unter Settings → Pages → *Custom domain* eintragen.
4. Warten, bis der DNS-Check grün ist (Minuten bis 24 h), dann **„Enforce HTTPS“** aktivieren. Das Zertifikat (Let's Encrypt) stellt GitHub automatisch aus.
5. Prüfen: `nslookup links.donau-nrw.de` zeigt auf `*.github.io`. https://links.donau-nrw.de lädt mit Schloss-Symbol.

Die Adresse `https://links.donau-nrw.de/` steht bereits in `index.html` (canonical, Open Graph). Wird eine andere Domain gewählt, dort und in `data/links.json` (`site.url`) anpassen.

### QR-Code

Der Button „QR-Code“ erzeugt den Code für **die gerade geöffnete Adresse** direkt im Browser (keine externe Website). Für Druckmaterial den QR-Code erst erzeugen, **wenn die endgültige Domain live ist.**

---

## 4. Datenschutz & offene Fragen

Umgesetzt (Privacy by Design):
- Keine Cookies, keine Analyse-Tools, keine eingebetteten Social-Media-Widgets, keine externen Schriften, keine Anfragen an Dritte (automatisch getestet).
- Nur `localStorage` (`donau-lang`, `donau-theme`) speichert die Sprach- und Design-Wahl im Browser der Besucher. Das ist technisch notwendig und wird nicht übertragen.
- Content-Security-Policy erlaubt nur eigene Dateien. Externe Links mit `rel="noopener noreferrer"`.

**Bitte vom Vorstand / einer fachkundigen Person prüfen lassen.** Dies ist keine Rechtsberatung, und eine automatische Rechtskonformität wird **nicht** zugesichert:

1. **Hosting bei GitHub (USA):** GitHub Pages verarbeitet beim Aufruf IP-Adressen in Server-Logs. Die Datenschutzerklärung auf www.donau-nrw.de nennt derzeit IONOS als Hoster, **nicht GitHub**. Sie sollte vor dem Livegang um einen Abschnitt zu GitHub Pages ergänzt werden (Anbieter, Zweck, Rechtsgrundlage, Drittlandübermittlung/EU-US Data Privacy Framework).
2. **Impressum:** Die Seite verlinkt auf das bestehende Impressum. Prüfen, ob das für die Subdomain ausreicht (üblich und meist ausreichend, da gleicher Anbieter).
3. **Datenschutzerklärung nur auf Deutsch:** Für bulgarischsprachige Besucher ggf. eine Übersetzung bereitstellen.
4. **WhatsApp-Nummer:** Siehe [LINK_AUDIT.md](LINK_AUDIT.md). Vereins- oder Privatnummer?
5. **Fotos:** Für Event-Bilder Bildrechte und Einwilligungen (insbesondere Kinder) sicherstellen.
6. **Logo:** Das Logo stammt von www.donau-nrw.de. Die Lizenz `MIT` dieses Repositories gilt **nur für den Code**, nicht für Logo, Name und Inhalte des Vereins.
7. **Repository-Inhaber:** Aktuell im persönlichen Konto angelegt. Langfristig empfiehlt sich eine GitHub-Organisation des Vereins mit mindestens zwei Admins aus dem Vorstand.

---

## 5. Technik & Tests

```
index.html              Seite (Grundgerüst, SEO, Open Graph, CSP)
css/styles.css          Design (hell/dunkel, mobil zuerst)
js/app.js               Logik: lädt links.json, Sprache, Design, Teilen, QR
js/vendor/qrcode.js     QR-Generator (Kazuhiko Arase, MIT), einzige Fremdbibliothek
data/links.json         ★ alle Inhalte
data/links.schema.json  Schema für Editoren
assets/logo/            Logo, Favicons, App-Icons
assets/icons/sprite.svg alle Symbole (SVG)
assets/images/          Bilder (z. B. og-image.png für Vorschauen)
tests/                  Validator, Browser-Tests, Link-Prüfung
.github/workflows/      Prüfen, Links prüfen, Veröffentlichen, Lighthouse
```

Lokal starten:

```bash
python -m http.server 8000      # dann http://localhost:8000 öffnen
```

Tests (Python 3.9+):

```bash
pip install -r tests/requirements.txt
python -m playwright install chromium
python tests/validate_config.py     # links.json prüfen
python -m pytest                    # Browser-Tests (360/390/768/1440 px, hell/dunkel, DE/BG, axe-core)
python tests/check_links.py         # alle Links online prüfen
```

GitHub Actions:
- **Prüfen**: Validator + Browser-Tests bei jedem Push/PR
- **Links prüfen**: wöchentlich (Montag) + bei Änderungen an links.json. Legt bei defekten Links ein Issue an
- **Veröffentlichen**: Deploy auf GitHub Pages (nur wenn links.json gültig ist)
- **Lighthouse**: Performance/Barrierefreiheit/Best Practices/SEO, Mindestwert 95

Browser-Unterstützung: aktuelle Versionen von Chrome, Edge, Firefox, Safari (iOS/macOS) und Samsung Internet. Getestet wird automatisiert mit Chromium. Firefox/Safari bitte vor dem Livegang einmal manuell ansehen.

## Lizenz

Code: [MIT](LICENSE). Logo, Vereinsname und Inhalte: © Deutsch-Bulgarische Gesellschaft „Donau“ NRW e.V., nicht von der MIT-Lizenz umfasst.
