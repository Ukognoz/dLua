# dlua – Lua-Injector für Discord (Prototyp)

Spicetify-artig: Lua-Skripte laufen direkt im Discord-Renderer (DOM-Zugriff, CSS-Injection)
und werden live nachgeladen. **dLua Studio** bietet dafür einen nativen Editor zum Verwalten,
Laden und Entladen deiner Skripte; Kate bleibt weiterhin vollständig unterstützt.

Bitte lies vor der Nutzung den [Hinweis zum Kontorisiko](disclaimer.md).

## Installation (CachyOS)

### Installer herunterladen und ausführen

Die eigenständige [install-dlua.sh](https://github.com/Ukognoz/dLua/releases/download/v0.1.0-5/install-dlua.sh)
richtet das Arch-Paket einschließlich seiner Abhängigkeiten ein:

```bash
bash install-dlua.sh
```

Den Befehl im Download-Ordner als normaler Benutzer ausführen, nicht mit `sudo`.
Der Installer installiert `git` und `base-devel`, klont den veröffentlichten
Git-Stand und führt `makepkg -si` aus. Pacman fragt bei Bedarf nach dem Passwort
und bestätigt die Paketinstallation. Studio, Marketplace, Sprachdateien,
Anwendungsmenü-Eintrag und Update-Hook werden dabei eingerichtet.
Discord selbst muss bereits installiert sein; die Startintegration bleibt opt-in.
Eigene Skripte und Einstellungen bleiben erhalten. Bei einer älteren Installation
über `install.sh` die Umstiegshinweise weiter unten beachten und zunächst
`/usr/bin/dlua gui` starten.

Der Installer ist an Version 0.1.0, Paketrevision 5 gebunden. Für spätere Updates
den Installer der neuen Veröffentlichung herunterladen. Bei einem Fehler bleiben
die Build-Dateien unter `~/.cache/dlua-installer/` bzw. `$XDG_CACHE_HOME/dlua-installer/`
zur Diagnose erhalten; nach erfolgreicher Installation werden sie entfernt.

### Arch-Paket (0.1.0 · Vorabstand)

Bis zum ersten Release bleibt die Projektversion **0.1.0**. Vorabänderungen
werden durch feste Git-Commits und Paketrevisionen (`pkgrel`) unterschieden.
Neue Versionsnummern folgen erst mit Updates nach dem ersten Release.

Das Paket heißt `dlua`. Es ist über [GitHub Releases](https://github.com/Ukognoz/dLua/releases/tag/v0.1.0-5)
als Build-Paket verfügbar. Eine Veröffentlichung im AUR ist noch nicht erfolgt.
Für Arch Linux und CachyOS zuerst die Build-Werkzeuge installieren:

```bash
sudo pacman -S --needed base-devel
```

Danach das Build-Paket herunterladen, entpacken und als normaler Benutzer bauen:

```bash
curl -fLO https://github.com/Ukognoz/dLua/releases/download/v0.1.0-5/dlua-0.1.0-5-build.tar.gz
tar -xzf dlua-0.1.0-5-build.tar.gz
cd dlua-0.1.0-5
makepkg -si
```

`makepkg` lädt den festgelegten Quellcode, prüft seine SHA-256-Prüfsummen,
installiert benötigte Abhängigkeiten und bietet anschließend die Paketinstallation
an. Den Build nicht mit `sudo` starten. Danach öffnet `dlua gui` das Studio.

`PKGBUILD` und die daraus erzeugte `.SRCINFO` liegen auch direkt im Repository.
In einem ausgecheckten Repository genügt:

```bash
makepkg -si
```

Das Paket enthält Studio, den lokalen Marketplace mit vier Themes und Fengari 0.1.4.
Programmcode liegt unter `/usr/lib/dlua`, Ressourcen unter `/usr/share/dlua`,
die Befehle unter `/usr/bin`. Die Installation legt keine Benutzerskripte oder
Opt-ins an. Die Themes lassen sich anschließend im Marketplace installieren.

Bei einer bisherigen Installation mit `install.sh` können Kopien unter
`~/.local/bin/dlua*` und ein persönlicher Studio-Starter die Paketversion überlagern.
Vor dem Umstieg eine aktive Discord-Startintegration in der alten Version
ausschalten. Nach der Paketinstallation lassen sich die alten Programmdateien
und `~/.local/share/applications/dlua-studio.desktop` entfernen; anschließend
bei Bedarf in `/usr/bin/dlua gui` die Startintegration erneut einschalten.
Eigene Skripte und Einstellungen unter `~/.config/dlua` bleiben erhalten.

### Pacman-Update-Hook

`95-dlua-reinitialize.hook` wird unter `/usr/share/libalpm/hooks/` installiert.
Nach einer erfolgreichen Installation oder Aktualisierung von dLua, Discord,
Vesktop oder Legcord markiert er `/run/dlua/reinitialize`. Das gilt auch für
entsprechende Updates während `pacman -Syu`.

Der laufende dLua-Hintergrundlader erkennt die Markierung und initialisiert nur
die für **Auto-Initialize** ausgewählten Skripte erneut. Ein laufender **Live Sync**
lädt wie gewohnt alle Benutzerskripte neu. Ist kein Lader aktiv, erfolgt die
Initialisierung beim nächsten dLua-Discord-Start. Der Hook aktiviert keine
Opt-ins, startet kein Discord und führt keine Benutzerskripte als root aus.
Neue Python-Programmversionen werden beim nächsten dLua-Start verwendet.
Flatpak-Updates lösen keinen Pacman-Hook aus.

`pacman -Syu` aktualisiert Pakete aus konfigurierten Paketquellen; ein aus dem
AUR gebautes `dlua` wird über einen erneuten Paketbau bzw. einen AUR-Helper
aktualisiert. Der Hook selbst lädt keine Updates aus dem Internet herunter.

### Lokale Installation ohne Paket

```bash
cd dlua
chmod +x install.sh dlua
./install.sh
```

Danach `dlua gui` ausführen oder „dLua Studio“ im Anwendungsmenü starten.
Erkannt werden `discord`, `vesktop`, `legcord` und die Flatpaks `com.discordapp.Discord` / `dev.vencord.Vesktop`.
Anderes Binary: `DLUA_DISCORD="mein-discord" dlua start`.
Wenn noch kein eigenes Skript vorhanden ist, legt der Installer das mitgelieferte
`Nocturnev2.1.lua` als Ausgangspunkt im Skriptordner an.

### Discord-Neustart für dLua

Discord akzeptiert Debug-Flags nur beim ersten Start. Deshalb beendet dLua beim Klick auf
**Discord mit dLua starten** oder **Live Sync starten** eine bereits laufende Discord-Hauptinstanz
und startet sie anschließend mit dem Debug-Port neu. Deine normale Discord-Sitzung und Anmeldung
bleiben erhalten, offene Discord-Fenster werden dabei jedoch geschlossen und neu geöffnet.

**`pkill discord`** beendet auch Discord, wenn es über dLua gestartet wurde.
Der dLua-Hintergrundlader registriert sich dafür unter dem Prozessnamen `discord`
und leitet SIGTERM an die Discord-Hauptprozesse desselben Benutzers mit seinem
Debug-Port weiter. Danach endet der Lader. Eine normale Discord-Instanz ohne diesen
Port wird dabei nicht zusätzlich beendet. `pkill -9` umgeht die Signalbehandlung;
verwende den normalen Befehl ohne `-9`. Bei bereits laufenden alten dLua-Ladern
wird das Verhalten beim nächsten Start über dLua aktiv.

## dLua Studio

### Wayland und X11

Studio verwendet das native GTK4-Backend der Sitzung und funktioniert mit Wayland
sowie X11 (einschließlich XWayland). Unter **Einstellungen → Discord-Anzeige**
kann Discord unabhängig davon auf **Automatisch**, **Wayland** oder **X11 / XWayland**
gestellt werden. Standard ist Automatisch: In einer X11-Sitzung wird X11 genutzt;
sonst wird ein vorhandener Wayland-Socket bevorzugt. Ohne Wayland-Socket wird bei
gesetztem `DISPLAY` auf X11 zurückgegriffen. Das ist eine Erkennung beim Start,
kein automatischer Neustart bei einem späteren Grafikfehler.

Die Auswahl mit **Anwenden** speichern. Sie gilt nach vollständigem Beenden von Discord und erneutem Start
über dLua. Fehlt der gewählte Displayserver, meldet dLua dies vor dem Beenden
einer bestehenden Instanz. Zum einmaligen Überschreiben:

```bash
DLUA_DISPLAY_BACKEND=x11 dlua launch
DLUA_DISPLAY_BACKEND=wayland dlua launch
```

Eigene `--ozone-platform`- oder `--ozone-platform-hint`-Argumente in `DLUA_DISCORD`
bzw. im Discord-Starter bleiben vorrangig. Bei Flatpak müssen die Display-Sockets
zusätzlich durch die vorhandenen Flatpak-Berechtigungen zugänglich sein.
Die Auswahl ändert diese Berechtigungen nicht.

Studio selbst lässt sich zur Diagnose mit `GDK_BACKEND=wayland dlua gui` bzw.
`GDK_BACKEND=x11 dlua gui` starten (vorher Studio vollständig schließen).
Die Unterstützung für Bildschirmfreigabe hängt weiterhin vom Discord-Client,
Compositor und dessen Portal-/PipeWire-Einrichtung ab.

```bash
dlua gui
```

Die native GTK4-Oberfläche verwaltet Dateien aus `~/.config/dlua/scripts/` und bietet:

- Lua-Editor mit Skriptbibliothek und Vorlage für neue Dateien
- **Jetzt laden** und **Entladen** für das ausgewählte Skript
- sichtbare Runtime-Steuerung für **Discord starten**, **Live Sync** und Verbindungsprüfung
- Lua-Konsole für `eval` direkt im Discord-Renderer
- Aktivitätsprotokoll und Verbindungsstatus

`dlua start` und die bestehenden CLI-Befehle stehen weiterhin zur Verfügung.
Die üblichen Aktionen – Discord starten, Live Sync, Skripte laden/entladen,
Verbindung prüfen und Lua-Code ausführen – sind vollständig über dLua Studio erreichbar.

### Automatisch mit Discord laden (Opt-in)

Im Editor hat jedes Skript den Schalter **Auto-Initialize with Discord**.
Er ist standardmäßig aus, auch für neu installierte Marketplace-Skripte.
Eingeschaltete Skripte werden beim Start über **Discord mit dLua starten** bzw.
`dlua launch` geladen, sobald Discord bereit ist, und nach einem Renderer-Neustart
erneut initialisiert. Ein kleiner Hintergrundprozess wartet auf Discord; Studio
muss dafür nicht geöffnet bleiben. Er endet nach dem Schließen von Discord
nach etwa 30 Sekunden ohne Verbindung (beim ersten Start nach 120 Sekunden).

Die Auswahl liegt in `$XDG_CONFIG_HOME/dlua/settings.json`
(standardmäßig `~/.config/dlua/settings.json`). Das Ausschalten entlädt ein bereits
laufendes Skript nicht; dafür gibt es **Entladen**. Ein manuell entladenes Skript
wird in derselben Renderer-Sitzung nicht ständig wieder eingeschaltet.
**Live Sync** bleibt ein ausdrücklich gestarteter Entwicklungsmodus und lädt
weiterhin **alle** Skripte aus dem Skriptordner bei Änderungen.

Unter **Einstellungen → Always use dLua Discord** lässt sich der normale
Discord-Anwendungsstarter auf dLua umstellen. Auch Discord-Links werden über
diesen Starter weitergereicht. Diese Einstellung ist anfangs aus und startet
Discord beim Umschalten nicht neu; sie gilt für den nächsten Aufruf.

Die Integration erstellt ausschließlich einen benutzerspezifischen Desktop-Eintrag
und einen Shell-Starter unter `$XDG_DATA_HOME/dlua/integration/`. Discords Programmdateien
und systemweite Starter werden nicht geändert. Ein vorhandener persönlicher Starter
wird gesichert und beim Ausschalten unverändert wiederhergestellt. Wurde der von dLua
erzeugte Eintrag zwischenzeitlich von Hand geändert, bricht das Ausschalten mit einem
Hinweis ab, statt diese Änderungen zu überschreiben. Die Sicherungsdaten stehen in
`~/.config/dlua/discord-integration.json` (bzw. unter `$XDG_CONFIG_HOME`).

Direkte Terminal-Aufrufe wie `/usr/bin/discord` umgehen den Desktop-Starter;
verwende dort `dlua launch`. Vor dem Deinstallieren von dLua die Integration
im Studio oder mit `dlua integration off` ausschalten.
Diagnosen des Hintergrundladers: `$XDG_DATA_HOME/dlua/auto-initialize.log`
(standardmäßig `~/.local/share/dlua/auto-initialize.log`).

## Clean Discord · Nocturne

### Studio-Sprachen

Unter **Einstellungen → Studio-Sprache** stehen Deutsch, Englisch, Polnisch,
Japanisch und Französisch zur Auswahl. **Anwenden** speichert die Einstellungen
und stellt die Studio-Oberfläche sofort um. Editorinhalt, ungespeicherte Änderungen,
Protokoll und laufender Live Sync bleiben erhalten. Auch die Startintegration und
Discord-Anzeige werden erst mit **Anwenden** gespeichert. Ein Wechsel zwischen
Wayland und X11 erfordert weiterhin einen Neustart von Discord, nicht von Studio.
Ohne Sprachauswahl wird die Systemsprache genutzt
(Englisch bei nicht unterstützten Sprachen). Die UTF-8-Sprachdateien liegen unter
`locales/de.json`, `en.json`, `pl.json`, `ja.json` und `fr.json`. `ja` ist der
Sprachcode für Japanisch. Fehlende Übersetzungen fallen auf den deutschen Quelltext
zurück. Technische CLI-/Aktivitätsmeldungen und Nocturnes Discord-Menü bleiben
vorerst in ihrer bisherigen Sprache.

### Marketplace in Studio

Oben in Studio zwischen **Editor** und **Marketplace** wechseln. Der lokal
mitgelieferte Katalog enthält vier Themes mit schematischen Vorschauen:

- **Nocturne v2.1:** Graphit, einstellbare Mint-Akzente und Server-Pins.
- **Aurora:** Blau-violette Verläufe und großzügige Rundungen.
- **Ember:** Warme Kupfertöne, kompakter Rahmen und klare Kanten.
- **Paperlight:** Cremeweiße Flächen, dunkle Schrift und blaue Akzente.

Die drei neuen Themes sind eigenständige Lua-Dateien und benötigen Nocturne nicht.
Sie verändern nur das Design und enthalten keine Server-Pin-Funktion.

**Installieren** legt die Datei im aktiven Skriptordner ab; **In Discord laden**
führt sie aus. Bei aktivem Live Sync erfolgt das Laden bereits nach der Installation.
**Im Editor öffnen** erlaubt eigene Anpassungen.

Abweichende lokale Versionen werden vor einem bestätigten Update unter
~/.config/dlua/backups/ gesichert. Der Marketplace benötigt weder Konto noch Server.
Weitere Einträge lassen sich über die mitgelieferte marketplace.json ergänzen.

Neue Downloads heißen **`Nocturnev2.1.lua`**. Vorhandene `discord_clean.lua`-Dateien
bleiben unangetastet und unterstützen ebenfalls die Farbanpassung.
Beim Laden eines mitgelieferten Themes entlädt dLua die anderen mitgelieferten
Themes. Auto-Initialize erlaubt ebenfalls nur eines davon gleichzeitig; eigene
Zusatzskripte bleiben ausgewählt. Live Sync lädt beim Start alle Skripte in
Dateinamenreihenfolge: Bei mehreren Themes gilt das zuletzt geladene. Für einen
festen Start-Look das gewünschte Theme über Auto-Initialize auswählen.

Die Nocturne-Karte bietet unter **Akzentfarbe** fünf Presets und einen freien
Farbwähler mit sofortiger Vorschau. **Farbe übernehmen** speichert die Wahl und
lädt ein bereits aktives Nocturne mit der neuen Farbe erneut. Ist Discord offline
oder das Theme noch nicht geladen, gilt sie beim nächsten Laden. **Standardfarbe**
entfernt die Farbanpassung. Die Einstellung liegt in `settings.json`; eigene
Lua-Dateien werden nicht überschrieben. Ungespeicherte Änderungen am ausgewählten
Theme müssen zuerst gespeichert werden. Marketplace-Updates erhalten die Farbwahl.

Das mitgelieferte `Nocturnev2.1.lua` gestaltet Discord in Graphit mit Mint-Akzenten:
abgesetzte Seitenleisten, klar markierte Kanäle und Direktnachrichten, ein Eingabefeld
mit Fokusrahmen sowie abgestimmte Nachrichtenkarten, Menüs und Suchergebnisse.
Die Abstände passen sich schmaleren Fenstern an. Schriftgröße, kompakter Chatmodus,
Profilbilder, Rollenfarben und Statusanzeigen bleiben Discord-Einstellungen.

Die Farben, Ecken und Abstände stehen oben im CSS-Block des Lua-Skripts
(`--nc-accent`, `--nc-radius`, `--nc-gap`). Zum Anpassen die aktive Datei im
dLua-Skriptordner bearbeiten und speichern. Live Sync lädt sie neu.
Das Theme benötigt keine zusätzlichen Downloads und wird beim Entladen vollständig entfernt.

### Server anpinnen (Nocturne 2.1)

Rechtsklick auf ein Serversymbol → **Anpinnen**. Die angepinnten Server erscheinen
am Anfang der Serverliste unter dem Home-Symbol, in der Reihenfolge des Anpinnens.
Ein kleiner Mint-Punkt markiert Pins. Rechtsklick → **Loslösen** stellt die
ursprüngliche Position wieder her. Die Pins werden lokal im Discord-Profil in
der eigenen IndexedDB-Datenbank `dlua-nocturne` gespeichert, ohne Discords
kontoweite Serverreihenfolge zu verändern.

Beim Entladen verschwinden die Sortierung und Menüergänzung; beim erneuten Laden
werden gespeicherte Pins wiederhergestellt. Serverordner behalten ihre Struktur:
Bei sichtbaren Servern in einem Ordner wird der Ordner mit nach oben sortiert,
der angepinnte Server steht innerhalb des Ordners zuerst.

## Kate-Anbindung

Kate → **Einstellungen → Kate einrichten → Externe Werkzeuge → Hinzufügen → Neues Werkzeug**

**Werkzeug 1: Run in Discord**

| Feld | Wert |
|---|---|
| Name | `Run in Discord (dlua)` |
| Ausführbare Datei | `dlua` (ggf. `/home/DEINNAME/.local/bin/dlua`) |
| Argumente | `run %{Document:FilePath}` |
| Eingabe | Nichts |
| Ausgabe | In Werkzeugansicht anzeigen |
| Speichern | Aktuelles Dokument |
| Tastenkürzel | z. B. `F5` |

**Werkzeug 2: Unload** – gleiche Einstellungen, Argumente `unload %{Document:BaseName}`.

Skripte aus `~/.config/dlua/scripts/` werden außerdem automatisch bei jedem Speichern neu geladen,
solange `dlua start` / `dlua watch` läuft. Mit F5 kannst du auch Dateien von anderswo testen.
`console.log`-Ausgaben und Lua-Fehler erscheinen im Kate-Ausgabebereich.

## Lua-API

Verfügbar sind `dlua`, `window`, `document` und die komplette fengari-`js`-Bibliothek (Lua 5.3).
JS-Methoden werden mit **Doppelpunkt** aufgerufen.

| Aufruf | Wirkung |
|---|---|
| `dlua:css(text)` | CSS injizieren, wird beim Entladen entfernt |
| `dlua:log(...)` | Ausgabe nach Kate/Terminal |
| `dlua:on_unload(fn)` | Aufräum-Callback |
| `document:querySelector(sel)` | normales DOM |
| `js.new(window.Foo, ...)`, `js.createproxy(...)` | JS-Interop (siehe fengari-Doku) |

## Befehle

```
dlua launch          Discord mit Debug-Port starten
dlua start           launch + watch
dlua watch           Skriptordner live nachladen
dlua gui             dLua Studio öffnen
dlua run FILE        eine Datei injizieren
dlua unload NAME     Skript entladen
dlua list            geladene Skripte
dlua eval 'CODE'     Lua direkt ausführen
dlua auto-initialize Nocturnev2.1.lua on   Autoladen für dieses Skript einschalten
dlua auto-initialize Nocturnev2.1.lua off  Autoladen ausschalten
dlua accent '#b4a0ff'    Nocturne-Akzentfarbe speichern und aktives Theme aktualisieren
dlua accent reset        Akzentfarbe zurücksetzen
dlua integration on     Discord-Anwendungsstarter auf dLua umstellen
dlua integration off    Bisherigen Discord-Starter wiederherstellen
dlua integration status Status der Startintegration anzeigen
```

## Entwicklung und Lizenz

Repository: https://github.com/Ukognoz/dLua

dLua wird unter der **GNU Affero General Public License v3.0** veröffentlicht;
der vollständige Lizenztext steht in [LICENSE](LICENSE).

Die Tests laufen mit isolierten Konfigurationsverzeichnissen und starten kein echtes Discord:

```bash
python -m unittest discover -s tests -v
python tests/check_studio.py  # optional, benötigt eine grafische Sitzung
```

## Hinweise

- Das ist ein Prototyp. Discord-Updates können das Verhalten ändern.
- Der Debug-Port (127.0.0.1:9222, änderbar mit `DLUA_PORT`) erlaubt jedem lokalen Prozess, Discord zu steuern.
  Führe nur Skripte aus, denen du vertraust.
- Clientmodifikationen verstoßen laut Discord-ToS gegen die Nutzungsbedingungen (wie BetterDiscord/Vencord).
  Nutzung auf eigenes Risiko; Finger weg von Selfbot-/Automatisierungs-Skripten.
- Entwurf im Hintergrund: Es wird nichts an Discords Dateien gepatcht (kein asar-Eingriff),
  nach Deaktivierung der Startintegration startet Discord wieder über seinen bisherigen Starter.
