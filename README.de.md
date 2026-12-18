# KUBE Gate für Home Assistant

[English](README.md) | **Deutsch** | [Italiano](README.it.md) | [Polski](README.pl.md)

Steuere dein Tor aus Home Assistant — vollständig **lokal über Bluetooth**. Keine Hersteller-App, kein Account, keine Cloud.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
[![Dieses Repository in HACS öffnen.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

Der Protokoll-Code liegt in der Bibliothek [kubegate](https://github.com/frane/kubegate). Home Assistant installiert sie automatisch.

## Warum lokal, nicht Cloud

Früher ging der Cloud-Weg. Nicht mehr — und das mit Absicht:

- **Key Automation hat das Backend gehärtet.** Die Marken-Apps erzwingen jetzt Firebase App Check (hardware-attestiert), und die alten Account-/Discovery-Endpunkte wurden gesperrt oder abgeschaltet. Die einfachen Cloud-Abfragen von früher funktionieren nicht mehr.
- **Die Cloud war ohnehin unzuverlässig** — langsam, träge, mit häufigen Verbindungsabbrüchen. Nichts, worauf man sich fürs Toröffnen verlassen will.

Deshalb ist diese Integration **rein lokal über Bluetooth**. Zwei Einrichtungswege: der **Secret Code der Karte** (ein lokaler Takeover) oder dein **vorhandener Passkey** (parallel zur offiziellen App). Beides unten erklärt.

## Unterstützte Tore

Diese Torantriebe nutzen alle dasselbe **Key Automation KUBE** Bluetooth-Modul, verkauft unter verschiedenen Marken. Den meisten Besitzern ist nicht bewusst, dass unter ihrer App ein KUBE-Gerät steckt — wenn deine App eine davon ist, passt diese Integration:

| Marke | App |
|---|---|
| **AVO** | AVO |
| **Easy** | Kube Easy |
| **Key Automation** | Kube Smart / Key Automation |
| **Levada** | Levada |

Wenn deine Zentrale sich über Bluetooth als `KUBE…` meldet (z. B. `KUBEAUW`), bist du richtig.

## Funktionen

- **Cover** — auf/zu, mit Live-Status (offen, geschlossen, öffnet, schließt). Wird als einzelnes Garagentor-Gerät an Apple HomeKit gebrückt.
- **Licht** — Hofbeleuchtung als schaltbares Licht mit echtem An/Aus-Status.
- **Tasten** — Fußgänger (ein Flügel) und Toggle (ein Druck öffnet/schließt).
- **Sensoren** — detaillierter Tor-Status (z. B. *Öffnet*, *Geschlossen*, *Lichtschranke aktiv*), plus Diagnose: Verbindung, Bluetooth-Signal, Gesamtzyklen und Zyklen bis zur Wartung.
- **Einstellbares Polling** — wie oft der Status über Bluetooth gelesen wird, oder periodisches Polling aus.
- **Vollständig lokal** — jeder Befehl und jede Statusabfrage läuft über Bluetooth; kein Account, kein Internet. Ist das Tor weit von Home Assistant entfernt, verlängert ein [ESP32-Bluetooth-Proxy](https://esphome.io/projects/?type=bluetooth) in seiner Nähe die Reichweite.

## Installation

1. In Home Assistant **HACS** öffnen, nach **KUBE Gate** suchen → **Download**. Der „In HACS öffnen"-Button oben führt direkt dorthin.
2. **Home Assistant neu starten** (*Einstellungen → System → Neu starten*).

<details><summary>Nicht in HACS gefunden?</summary>

Falls es noch nicht gelistet ist, als benutzerdefiniertes Repository hinzufügen: **⋮ (oben rechts) → Benutzerdefinierte Repositories**, Repository `https://github.com/frane/ha-kube`, Typ **Integration** → **Hinzufügen**, dann mit Schritt 1 weiter.

Ohne HACS: den Ordner `custom_components/kube` in den `custom_components`-Ordner deiner Home-Assistant-Konfiguration kopieren und neu starten.
</details>

## Tor hinzufügen

*Einstellungen → Geräte & Dienste → Integration hinzufügen →* **KUBE Gate**. Module in Bluetooth-Reichweite werden automatisch erkannt. Wähle deine **Marke**, dann eine von zwei Methoden:

### Mit dem Secret Code der Karte (empfohlen)

Gib die **Bluetooth-MAC** des Moduls (bei Erkennung vorausgefüllt) und den **Secret Code** von der mitgelieferten Karte ein. Home Assistant koppelt lokal über Bluetooth mit dem Modul und setzt seinen eigenen Schlüssel — ohne App, Account oder Internet.

Das ist ein **Takeover**, genau wie die Erst-Kopplung der App: er ersetzt die aktuelle App-Kopplung und alle geteilten Zugänge. Deine Funk-Handsender bleiben aktiv (sie sitzen in der Steuerung, nicht im KUBE-Modul). Es ist umkehrbar — gibst du den Code wieder in der offiziellen App ein, koppelt sie zurück. **Bewahre die Karte mit dem Secret Code auf** — sie dient auch der Konto-Wiederherstellung, falls du die Account-E-Mail vergisst. Modul mit Strom und in Bluetooth-Reichweite halten (ein Bluetooth-Proxy hilft bei großer Entfernung).

### Mit vorhandenem Passkey (App weiter nutzen)

Wähle das, um Home Assistant **parallel** zur offiziellen App zu betreiben, ohne am Modul etwas zu ändern. Gib die **Bluetooth-MAC** und den vorhandenen **Passkey** des Tors ein. Die App zeigt den Passkey nie an, er muss also einmal ausgelesen werden.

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
| Verbindung | Sensor (Diagnose) | `bluetooth` / `unavailable`; Attribute zeigen Bibliotheksversion und ob die Bluetooth-Authentifizierung gelang |
| Signalstärke | Sensor (Diagnose) | Bluetooth-RSSI des Tors |
| Gesamtzyklen | Sensor (Diagnose) | Zyklenzähler der Steuerung |
| Zyklen bis Wartung | Sensor (Diagnose) | Verbleibende Zyklen bis zum Wartungsintervall |

Das Pollintervall lässt sich auch in den Optionen der Integration ändern (*Einstellungen → Geräte & Dienste → KUBE Gate → Konfigurieren*).

Eine redigierte Diagnose-Datei kann auf der Geräteseite heruntergeladen werden (*Diagnose herunterladen*).

## Wie es funktioniert

Jeder Befehl ist ein kleiner verschlüsselter Frame, der nach dem KUBE-Handshake über **Bluetooth** geschrieben wird (ein AES-abgeleiteter Schlüssel pro Verbindung). Die Einrichtung mit der Karte schreibt den Secret Code als Master-Key des Moduls und setzt dann Home Assistants eigenen Passkey; ab da ist jeder Befehl und jede Statusabfrage lokal.

Der Status (Tor-Zustand, Licht, Zykluszähler) wird direkt nach jedem Befehl und dann im eingestellten Intervall aus der Steuerung über Bluetooth gelesen. Änderungen per Handsender oder Hersteller-App erscheinen beim nächsten Poll. Ist das Tor außer Bluetooth-Reichweite, einen ESP32-Bluetooth-Proxy in der Nähe anbringen — Home Assistant nutzt ihn automatisch als Funkbrücke.

## Credits

Basiert auf [kubegate](https://github.com/frane/kubegate). Nicht mit Key Automation oder einer der genannten Marken verbunden; Marken gehören ihren jeweiligen Eigentümern.

## Lizenz

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation und Levada sind Marken ihrer jeweiligen Eigentümer. Dieses Projekt ist eine unabhängige, inoffizielle Integration und steht in keiner Verbindung zu ihnen.*
