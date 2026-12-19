# KUBE Gate für Home Assistant

[English](README.md) | **Deutsch** | [Italiano](README.it.md) | [Polski](README.pl.md)

Steuere dein Tor aus Home Assistant.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
[![Dieses Repository in HACS öffnen.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

Der Protokoll-Code liegt in der Bibliothek [kubegate](https://github.com/frane/kubegate); Home Assistant installiert sie für dich.

## Unterstützte Tore

Diese Torantriebe nutzen alle dasselbe **Key Automation KUBE** Bluetooth-Modul, verkauft unter einigen Marken. Den meisten Besitzern ist gar nicht bewusst, dass unter ihrer App ein KUBE-Gerät steckt — wenn deine App eine davon ist, bist du hier richtig:

| Marke | App |
|---|---|
| **AVO** | AVO |
| **Easy** | Kube Easy |
| **Key Automation** | Kube Smart / Key Automation |
| **Levada** | Levada |

Wenn deine Zentrale sich über Bluetooth als `KUBE…` meldet (z. B. `KUBEAUW`, `KUBELU`), bist du richtig.

## Funktionen

- **Cover** — auf und zu, mit Live-Status (öffnet, offen, schließt, geschlossen). Wird als einzelnes Garagentor-Gerät an Apple HomeKit gebrückt.
- **Licht** — die Hofbeleuchtung als normales schaltbares Licht mit echtem An/Aus-Status.
- **Tasten** — Fußgänger (ein Flügel) und ein Toggle (ein Druck öffnet oder schließt).
- **Sensoren** — der detaillierte Tor-Status (*Öffnet*, *Geschlossen*, *Lichtschranke aktiv* …), dazu Diagnose: Verbindung, Bluetooth-Signal, Gesamtzyklen und Zyklen bis zur nächsten Wartung.
- **Einstellbares Polling** — wie oft der Status über Bluetooth gelesen wird, oder periodisches Polling ganz aus.

## Installation

1. In Home Assistant **HACS** öffnen, nach **KUBE Gate** suchen → **Download**. Der „In HACS öffnen"-Button oben führt direkt dorthin.
2. **Home Assistant neu starten** (*Einstellungen → System → Neu starten*).

<details><summary>Nicht in HACS gefunden?</summary>

Falls es noch nicht gelistet ist, als benutzerdefiniertes Repository hinzufügen: **⋮ (oben rechts) → Benutzerdefinierte Repositories**, Repository `https://github.com/frane/ha-kube`, Typ **Integration** → **Hinzufügen**, dann mit Schritt 1 weiter.

Ohne HACS: den Ordner `custom_components/kube` in den `custom_components`-Ordner deiner Home-Assistant-Konfiguration kopieren und neu starten.
</details>

## Tor hinzufügen

*Einstellungen → Geräte & Dienste → Integration hinzufügen →* **KUBE Gate**. Module in Bluetooth-Reichweite werden automatisch erkannt. Wähle deine **Marke**, dann einen von zwei Wegen — es ist ein Entweder/Oder:

### Mit dem Secret Code der Karte (empfohlen)

Der einfachere Weg. Gib die **Bluetooth-MAC** des Moduls (bei Erkennung vorausgefüllt) und den **Secret Code** von der mitgelieferten Karte ein. Home Assistant koppelt mit dem Modul und setzt seinen eigenen Schlüssel — ohne App, ohne Account, nichts zum Anmelden.

Das ist ein **Takeover**, genau wie die Erst-Kopplung der App: er ersetzt die aktuelle App-Kopplung und alle geteilten Zugänge. Deine Funk-Handsender bleiben aktiv — sie sitzen in der Steuerung, nicht im KUBE-Modul — und es ist umkehrbar: gibst du die Karte wieder in der offiziellen App ein, koppelt sie zurück.

### Mit vorhandenem Passkey (App weiter nutzen)

Wähle das, um Home Assistant **parallel** zur offiziellen App zu betreiben, ohne am Modul etwas zu ändern. Gib die **Bluetooth-MAC** und den vorhandenen **Passkey** des Tors ein. Etwas aufwändiger, denn die App zeigt den Passkey nie an — er muss also einmal ausgelesen werden.

Am einfachsten mit dem kleinen Tool [`kube-passkey`](https://github.com/frane/kube-tools): herunterladen, starten, QR mit WireGuard scannen, App öffnen — es gibt den Passkey aus. Läuft auf dem **iPhone ohne Jailbreak**; Android braucht ein gerootetes Gerät oder einen Emulator.

**→ [Schritt-für-Schritt-Anleitung (iPhone / Android)](docs/extract-passkey.de.md)**

## Entitäten

| Entität | Typ | Funktion |
|---|---|---|
| Tor | Cover (Tor) | Auf/zu; offen, geschlossen, öffnet, schließt |
| Licht | Light | Hofbeleuchtung, An/Aus-Status |
| Fußgänger | Button | Öffnet einen Flügel / teilweise |
| Toggle | Button | Ein Druck öffnet oder schließt (Ein-Befehl-Tore) |
| Tor-Status | Sensor | Detaillierter Statustext der Steuerung (Rohwerte als Attribute) |
| Status-Pollintervall | Number (Konfiguration) | Sekunden zwischen Statusabfragen; `0` = nur nach einem Befehl |
| Verbindung | Sensor (Diagnose) | `bluetooth` / `unavailable`; Attribute zeigen Bibliotheksversion und ob die Authentifizierung gelang |
| Signalstärke | Sensor (Diagnose) | Bluetooth-RSSI des Tors |
| Gesamtzyklen | Sensor (Diagnose) | Zyklenzähler der Steuerung |
| Zyklen bis Wartung | Sensor (Diagnose) | Verbleibende Zyklen bis zum Wartungsintervall |

Das Pollintervall lässt sich auch später ändern unter *Einstellungen → Geräte & Dienste → KUBE Gate → Konfigurieren*. Eine redigierte Diagnose-Datei gibt es auf der Geräteseite (*Diagnose herunterladen*).

## Wie es funktioniert

Jeder Befehl ist ein kleiner verschlüsselter Frame, der nach dem KUBE-Handshake über **Bluetooth** an das Modul geht (ein AES-abgeleiteter Schlüssel pro Verbindung). Die Einrichtung mit der Karte schreibt den Secret Code als Master-Key des Moduls und setzt dann Home Assistants eigenen Passkey; ab da sind Befehle und Statusabfragen ein direktes Gespräch mit dem Modul.

Der Status (Tor-Zustand, Licht, Zykluszähler) wird direkt nach jedem Befehl und dann im eingestellten Intervall gelesen, sodass Änderungen per Handsender oder Hersteller-App beim nächsten Poll erscheinen.

<details><summary>Warum keine Cloud bzw. kein Account-Login?</summary>

Frühere Versionen konnten sich mit deinem Hersteller-Account anmelden und das Tor aus der Cloud holen. Das endete, als der Hersteller das Backend für Dritte dichtgemacht hat — aber ein echter Verlust ist das nicht: die Cloud-Verbindung war langsam und wacklig, und selbst die offizielle App erledigt die eigentliche Arbeit über Bluetooth. Direkt mit dem Modul zu sprechen ist einfach der verlässliche Weg, und genau den geht diese Integration.
</details>

## Credits

Basiert auf [kubegate](https://github.com/frane/kubegate). Nicht mit Key Automation oder einer der genannten Marken verbunden; Marken gehören ihren jeweiligen Eigentümern.

## Lizenz

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation und Levada sind Marken ihrer jeweiligen Eigentümer. Dieses Projekt ist eine unabhängige, inoffizielle Integration und steht in keiner Verbindung zu ihnen.*
