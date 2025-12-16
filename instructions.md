# Vorschlag: Albert-Python-Plugin „Cheatsheets“ (Codex-Instruktion)

## Ziel

Ein Albert-Plugin in **Python**, das wie Alfred-Cheatsheets funktioniert: Cheatsheets liegen als **Textdateien** (z. B. Markdown/YAML/Plain) in einem Verzeichnis. Über ein **Keyword** werden zunächst Cheatsheets (Dateien) und anschließend die **einzelnen Cheats** innerhalb eines Sheets angezeigt. Auswahl eines Cheats kopiert **genau eine Command-Zeile** in die Zwischenablage.

## Rahmenbedingungen

* Sprache: **Python** (kein C++).
* Keine externen Dependencies (nur Python-Stdlib).
* Cheatsheets liegen als Dateien in einem Ordner:

  * Default: `~/cheatsheet`
  * Konfigurierbar in Albert Settings.

## Datenmodell / Definitionen

* **Sheet**: eine Datei im Cheatsheet-Verzeichnis.

  * `sheet_key` = Dateiname ohne Extension (z. B. `docker` für `docker.md`)
  * `path` = voller Dateipfad
* **Cheat**: ein Eintrag innerhalb einer Sheet-Datei.

  * `title` = Überschrift (Markdown-Header)
  * `command` = **erste nicht-leere Zeile nach der Überschrift**, **genau 1 Zeile** (q6/q7)

## Dateiformat (Parser-Regeln, MVP)

Cheats werden aus einer Datei anhand von Markdown-Überschriften erkannt:

Beispiel:

```md
# Docker auflisten
docker ps

# docker container restarten
docker restart <container>
```

Parser-Regeln:

1. Eine Zeile beginnt einen neuen Cheat, wenn sie mit `#` oder `##` oder `###` … beginnt (alle Markdown-Header-Level akzeptieren).
2. Der Cheat-Titel ist der Text nach den führenden `#` (getrimmt).
3. Das Command ist die **erste folgende Zeile**, die **nicht leer** ist.
4. Das Command ist **immer genau eine Zeile** (keine Multi-Line-Commands).
5. Alles zwischen Command und nächster Überschrift wird ignoriert (optional später als Beschreibung).

Fehlerfälle:

* Header ohne nachfolgende non-empty Command-Zeile ⇒ Cheat ignorieren oder als „invalid“ nicht anzeigen (MVP: ignorieren).
* Leere/kaputte Datei ⇒ keine Cheats.

## Query Syntax (Keyword-basiert)

Keyword: `cs` (konfigurierbar optional; MVP: fix `cs`)

### 1) Sheets anzeigen

* Query: `cs` oder `cs <filter>`
* Verhalten:

  * Ohne Filter: listet alle Sheets im Verzeichnis.
  * Mit Filter: filtert Sheets nach `sheet_key` (Substring/Case-insensitive).

Treffer-Darstellung (Sheet):

* Primary: `sheet_key`
* Secondary: Dateiname oder Pfad (kurz)
* Action (Enter): **Drill-down** über Query (siehe unten) *oder* alternativ „Paste next query“:

  * Beim Auswählen soll Albert die Query zu `cs <sheet_key>` erweitern (damit danach die Cheats erscheinen).
  * Falls “Query erweitern” nicht sauber möglich ist: Auswahl öffnet Cheats als Result-Liste direkt, sofern Albert-API das unterstützt; sonst fallback: Kopieraktion deaktivieren auf Sheet-Level.

### 2) Cheats eines Sheets anzeigen

* Query: `cs <sheet_key>` oder `cs <sheet_key> <cheat_filter...>`
* Verhalten:

  * Das Plugin lädt/parst die Datei des Sheets und liefert Cheats als einzelne Treffer.
  * Filtert Cheats primär über `title` (Substring/Case-insensitive).
  * Optional zusätzlich über `command` matchen (kann im MVP auch schon drin sein, aber Titel reicht).

Treffer-Darstellung (Cheat):

* Primary: `<title>`
* Secondary: `<command>` (oder gekürzt)
* Action (Enter): **Copy `<command>` to clipboard**

## Actions

* Pflicht:

  * **Copy to Clipboard**: kopiert exakt die `command`-Zeile.
* Optional (nice-to-have, nicht MVP):

  * “Open sheet file” (öffnet die Datei im Editor)
  * “Reveal in folder”

## Settings (Albert UI)

* `root_dir` (string): Pfad zum Cheatsheet-Verzeichnis

  * Default `~/cheatsheet`
* `auto_reload` (bool): wenn aktiv, werden Änderungen an Dateien automatisch erkannt

## Indexing, Caching, Auto-Reload

Ziel: schnell reagieren, keine dauernden vollständigen Reads.

### Sheet-Index

* Beim Start und danach bei Bedarf:

  * Scan `root_dir` (MVP: nicht rekursiv; optional später rekursiv).
  * Baue Map: `sheet_key -> path`
* Dirty-Check:

  * Signatur aus (Directory mtime) oder Hash/Set aus `(filename, mtime, size)`.

### Cheat-Cache pro Datei

* Cache: `path -> (mtime, cheats[])`
* Bei `cs <sheet_key> ...`:

  * Wenn `auto_reload` aktiv und `mtime` verändert: Datei neu parsen, Cache aktualisieren.
  * Sonst Cache verwenden.

## Matching / Sorting (MVP)

* Case-insensitive substring matching.
* Sortierung:

  * Exakte/Prefix Matches vor Substring
  * Danach alphabetisch

## Installations-/Plugin-Struktur (für Codex)

* Plugin-Ordner: `~/.local/share/albert/python/plugins/cheatsheets/`
* Enthält mindestens:

  * `__init__.py` (Plugin-Klasse, Metadata, Handler, Parser, Caches)

## “Definition of Done” (MVP)

1. `cs` listet vorhandene Cheatsheet-Dateien (sheet_key).
2. `cs docker` zeigt Cheats aus `docker.*` als einzelne Treffer (Titel + Command).
3. `cs docker rest` filtert die Cheats über Titel.
4. Enter auf einem Cheat kopiert **nur** die Command-Zeile in die Zwischenablage.
5. `root_dir` in Settings änderbar, Default `~/cheatsheet`.
6. Optional `auto_reload`: Änderungen an Datei werden ohne Albert-Neustart berücksichtigt.

## Implementierungs-Hinweise (für Codex)

* Parser strikt nach „Header → erste nicht-leere Zeile“.
* Commands sind **1 Zeile**, keine Code-Blöcke.
* Keine zusätzlichen Libraries (kein watchdog); Auto-Reload über mtime/signature.
* Bei fehlendem Sheet oder leerem Ergebnis: keine Items oder ein informatives “No cheats found” Item (ohne Action).

