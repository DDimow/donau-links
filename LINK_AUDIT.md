# Link-Audit – Donau Links

**Stand:** 06.12.2026 · **Quelle:** www.donau-nrw.de (50 Seiten, 18 Beiträge über die WordPress-API ausgewertet, DE und BG) · **Prüfung:** `python tests/check_links.py`

Statuswerte:
- **✅ verifiziert**: auf der offiziellen Website verlinkt und am Prüfdatum mit HTTP 200 erreichbar
- **⏸ inaktiv**: in `links.json` vorhanden, aber `"active": false`, bis der Vorstand entscheidet
- **⌛ abgelaufen**: wird automatisch ausgeblendet
- **❓ nicht gefunden**: kein offizieller Link vorhanden, wird **nicht** angezeigt (keine erfundenen Adressen)
- **⚠ veraltet**: existiert, Inhalt aber nicht aktuell, wird nicht verlinkt

## 1. Angezeigte Links

| Bereich | ID in links.json | DE-Adresse | BG-Adresse | Fundstelle auf der Website | HTTP | Status |
|---|---|---|---|---|---|---|
| Featured: Horoteka (jeden Freitag) | `horoteka` | /de/bulgarische-volkstanze-fur-erwachsene/#horoteka | /bulgarski-narodni-tanci-za-vuzrastni/#horoteka | Startseite „Kommende Veranstaltungen“ | 200 | ✅ |
| Alle Veranstaltungen | `veranstaltungen-facebook` | facebook.com/groups/150470551644579/events | (gleich) | Startseite, Volkstanz-Seiten | 200* | ✅ |
| News „Zuhause für die Gemeinschaft“ | `news-zuhause` | /de/2026/10/03/neuer-schritt-zuhause-… | /2026/10/03/nova-stpka-km-dom-… | Blog, 03.10.2026 | 200 | ✅ (blendet sich am 01.04.2027 aus) |
| Volkstänze für Erwachsene | `volkstanz-erwachsene` | /de/bulgarische-volkstanze-fur-erwachsene/ | /bulgarski-narodni-tanci-za-vuzrastni/ | Menü „Aktivitäten“ | 200 | ✅ |
| Tanzschule Kinder & Jugendliche | `tanzschule-kinder` | /de/bulgarische-volkstaenze-fuer-kinder-und-jugendliche/ | /bulgarski-narodni-tanci-za-deca-i-unoshi/ | Menü „Aktivitäten“ | 200 | ✅ |
| Bulgarische Sprachschule | `sprachschule` | /de/bulgarische-shule-dusseldorf/ | /shkola-po-bulgarski-ezik-za-deca/ | Menü „Aktivitäten“ | 200 | ✅ |
| Anmeldeformular Sprachschule (PDF) | `anmeldung-sprachschule` | /wp-content/uploads/2026/12/anmeldeformular_bulgarische_schule_donau_2026.pdf | (gleich) | Dokumente | 200 | ✅ |
| Mitglied werden | `mitgliedschaft` | /de/mitgliedschaft/ | /chlenstvo/ | Menü „Mitglied werden“ | 200 | ✅ |
| Beitrittserklärung + SEPA (PDF) | `beitrittserklaerung` | /wp-content/uploads/2026/12/beitrittserklaerung_donau_de-bg_sepa_nov2026.pdf | (gleich, zweisprachig) | Mitgliedschaft, Dokumente | 200 | ✅ |
| Beitrag bezahlen | `beitrag-bezahlen` | /de/zahlung-der-gebuhr/ | /zaplasthane-na-tasa/ | Mitgliedschaft | 200 | ✅ |
| Spenden | `spenden` | /de/spenden/ | /dareniya/ | Kopfzeile „Spenden“ | 200 | ✅ |
| Über uns & Team | `ueber-uns` | /de/i-ueber-uns/ | /za-nas/ | Menü „Über den Verein“ | 200 | ✅ |
| Dokumente & Satzung | `dokumente` | /de/unterlagen/ | /dokumenti/ | Menü „Über den Verein“ | 200 | ✅ |
| Partner | `partner` | /de/partner/ | /partnori/ | Menü „Über den Verein“ | 200 | ✅ |
| Blog | `blog` | /de/blog-2/ | /blog/ | Menü „Blog“ | 200 | ✅ |
| Website | `website` | /de/home-bg/ | / | – | 200 | ✅ |
| Kontakt | `kontakt` | /de/kontakte/ | /kontakti/ | Menü „Kontakt“ | 200 | ✅ |
| E-Mail | `email` | mailto:info@donau-nrw.de | (gleich) | Impressum, Footer | n/a | ✅ (Adresse aus Impressum) |
| Generalkonsulat Düsseldorf | `generalkonsulat` | mfa.bg/embassies/germanydusseldorf | (gleich) | vom Vorstand gewünscht, 12/2026; offizielle Seite des bulg. Außenministeriums (Adresse wie im Website-Beitrag zum Literaturabend) | 200* | ✅ |
| Facebook | `site.social` | facebook.com/profile.php?id=100085522233168 | | Impressum, Footer | 200* | ✅ (Weiterleitung auf Profil „DE-BG Gesellschaft Donau NRW eV“) |
| Instagram | `site.social` | instagram.com/ensemble.donau/ | | Impressum | 200* | ✅ |
| YouTube | `site.social` | youtube.com/channel/UCTGZe9RSQJET7EE3YJW5Dmw | | Impressum | 200 | ✅ |
| WhatsApp | `whatsapp-kontakt` | wa.me/4917621656072 | (gleich) | Impressum | n/a | ✅ (vom Vorstand freigegeben, 12/2026) |
| WhatsApp-Community | `site.social` | chat.whatsapp.com/LX16WfHqigxLGBrrEWfejT | | vom Vorstand geliefert, 12/2026 | n/a | ✅ (Einladungslink: jede/r kann beitreten) |
| LinkedIn | `site.social` | linkedin.com/company/de-bg-donau/ | | Impressum | 200* | ✅ |
| Impressum | `site.legal` | /de/impressum-de/ | /impressum/ | Footer | 200 | ✅ |
| Datenschutzerklärung | `site.legal` | /datenschutzerklarung/ | (nur Deutsch vorhanden) | Footer | 200 | ✅ |

\* Soziale Netzwerke liefern automatisierten Abrufen oft HTTP 200 mit Login-Wand. Ob das Profil öffentlich sichtbar und aktuell ist, bitte **einmal manuell im Browser** prüfen.

Alle Adressen ohne Domain beginnen mit `https://www.donau-nrw.de`.

## 2. Abgelaufen (automatisch ausgeblendet)

| ID | Was | Ablauf | Hinweis |
|---|---|---|---|
| `weihnachtsfeier-2026` | Weihnachtsfeier 21.11.2026 (Facebook-Event 1090781163861193) | 22.11.2026 | Bleibt als Beispiel in links.json, kann gelöscht werden |
| – | Literaturabend Gergana Yosifova, 23.11.2026 (Anmeldung per Mail an das Generalkonsulat) | vorbei | nicht aufgenommen |

## 3. Inaktiv – Entscheidung des Vorstands nötig

| ID | Was | Frage |
|---|---|---|
| – | – | Derzeit keine offenen Entscheidungen. |

## 4. Nicht gefunden – bitte Links liefern

| Gesucht | Ergebnis der Recherche | Nächster Schritt |
|---|---|---|
| Bulgarian Business Club Düsseldorf | Kein Hinweis auf www.donau-nrw.de (weder DE noch BG, weder Seiten noch Beiträge noch Partnerseite) | Offizielle URL vom Vorstand erfragen |
| Newsletter | Nur als eingebettetes Anmeldeformular im Footer jeder Seite („Newsletter abonnieren“), **keine eigene Adresse** | Entweder eine eigene Newsletter-Seite auf der Website anlegen und dann verlinken, oder auf die Startseite verweisen |
| Kulturprojekte | Keine eigene Seite. Projekte erscheinen nur als Blogbeiträge | Blog ist verlinkt. Bei Bedarf Projektseite anlegen |
| Veranstaltungsseite (DE) | Nicht vorhanden | Facebook-Gruppe verlinkt |

## 5. Veraltet / nicht verlinkt

| Adresse | Befund |
|---|---|
| /sabitiya/ (Събития) | Events-Manager-Seite, zeigt „Keine Veranstaltungen“ |
| /bulgarische-veranstaltungen/ | Archiv mit Terminen aus 2017 |
| /?page_id=2505, /kolichka/, /porachka/, /moyat-profil/ | Interne Shop-/Profilseiten (WooCommerce), nicht für die Öffentlichkeit gedacht |
| buy.stripe.com/… (Zahlungslinks) | Bewusst **nicht direkt** verlinkt. Es wird die erklärende Seite „Beitrag bezahlen“ bzw. „Spenden“ verlinkt, damit Beträge und Hinweise sichtbar bleiben |

## Erneut prüfen

```bash
python tests/check_links.py           # Tabelle
python tests/check_links.py --json    # maschinenlesbar
```

Automatisch: GitHub Action **„Links prüfen“** jeden Montag. Bei defekten Links wird ein Issue angelegt.
