# KUBE-Tor für Home Assistant

[English](README.md) | **Deutsch** | [Italiano](README.it.md) | [Polski](README.pl.md)

Steuere dein Tor aus Home Assistant — lokal über **Bluetooth**, mit **Cloud**-Fallback, wenn du unterwegs bist. Die Hersteller-App funktioniert weiter.

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz/)
[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

Der Protokoll-Code steckt in der Bibliothek [kubegate](https://github.com/frane/kubegate). Home Assistant installiert sie automatisch.

## Unterstützte Tore

Diese Torantriebe nutzen alle dasselbe **Key Automation KUBE** WLAN/BLE-Modul, verkauft unter verschiedenen Marken. Den meisten ist nicht bewusst, dass unter ihrer App ein KUBE-Gerät steckt — wenn deine App eine davon ist, funktioniert diese Integration für dich:

| Marke | App |
|---|---|
| **AVO** | AVO |
| **Easy** | Easy |
| **Key Automation** | Key Automation / KUBE |
| **Levada** | Levada |

Wenn sich deine Zentrale über Bluetooth als `KUBE…` meldet (z. B. `KUBEAUW`), bist du richtig.

## Funktionen

- **Cover** — öffnen / schließen mit Live-Zustand offen/geschlossen. Erscheint in Apple HomeKit als einzelnes Garagentor.
- **Buttons** — Fußgänger (ein Flügel) und Licht.
- **Sensor** — Tor-Zustand.
- **Lokal zuerst, Cloud als Fallback** — Befehle gehen über Bluetooth, wenn das Tor in Reichweite ist (schnell), sonst über das Cloud-Relay.
- **Einfaches Onboarding** — mit deinem Marken-Account anmelden und Tore automatisch importieren, oder MAC und passkey von Hand eintragen.

## Installation

1. In Home Assistant **HACS** öffnen, nach **KUBE Gate** suchen → **Herunterladen**. Der Button „In HACS öffnen“ oben führt direkt dorthin.
2. **Home Assistant neu starten** (*Einstellungen → System → Neu starten*).

<details><summary>In HACS nicht gefunden?</summary>

Ältere HACS-Versionen kennen es nur als benutzerdefiniertes Repository: **⋮ (oben rechts) → Benutzerdefinierte Repositories**, Repository `https://github.com/frane/ha-kube`, Typ **Integration** → **Hinzufügen**, dann weiter mit Schritt 1.

Ohne HACS: den Ordner `custom_components/kube` in den Ordner `custom_components` deiner Home-Assistant-Konfiguration kopieren und neu starten.
</details>

> **Voraussetzung:** Dein Tor muss bereits in der Hersteller-App (AVO / Easy / Key Automation / Levada) eingerichtet und gekoppelt sein. Diese Integration nutzt den vorhandenen passkey des Tors — sie koppelt oder provisioniert kein Tor von Grund auf.

## Tor hinzufügen

*Einstellungen → Geräte & Dienste → Integration hinzufügen →* **KUBE Gate**, dann Methode wählen:

### Anmelden (empfohlen)

**Marke** wählen und mit demselben Account anmelden, den du in der App nutzt:

- **E-Mail / Passwort** — direkt eingeben.
- **Google / Apple** — hier gibt es kein Passwort. Hol dir mit dem mitgelieferten **Login-Helfer** einen einmaligen **Refresh-Token**: [`login_helper.html`](login_helper.html) herunterladen, im Ordner `python3 -m http.server 8765` starten, `http://localhost:8765/login_helper.html` öffnen, anmelden und die angezeigte **E-Mail** + **Refresh-Token** in Home Assistant eintragen. Danach läuft es headless weiter.

Deine Tore samt passkeys und Schlüsseln werden automatisch importiert. Bei mehreren Toren wählst du aus, welches hinzugefügt wird.

### Manuell

Die **Bluetooth-MAC** des Tors und den **passkey** (eine 16-stellige Zahl) eintragen. Das richtet nur lokale Bluetooth-Steuerung ein.

## Entitäten

| Entität | Typ | Funktion |
|---|---|---|
| Tor | Cover (Garage) | Öffnen / schließen, Zustand offen/zu |
| Fußgänger | Button | Öffnet einen Flügel / teilweise |
| Licht | Button | Licht |
| Tor-Zustand | Sensor | `open` / `closed` (Rohwerte als Attribute) |

## Wie es funktioniert

Jeder Befehl ist ein kleiner verschlüsselter Frame. Über **Bluetooth** macht die Integration den KUBE-Handshake (AES-abgeleiteter Schlüssel pro Verbindung) und schreibt den Befehl lokal. Ist das Tor außer Reichweite und du bist angemeldet, wird der Befehl stattdessen mit dem Public-Key des Tors verschlüsselt, mit deinem Installations-Schlüssel signiert und ins Cloud-Relay geschrieben — genau wie die offizielle App aus der Ferne.

Der Zustand offen/zu kommt aus dem Live-Ausgang des Tors (`cgrp.r6`). Das rohe Feld `cstate` wird als Attribut gemeldet, ist auf aktueller Firmware aber keine verlässliche Position.

## Dank

Basiert auf [kubegate](https://github.com/frane/kubegate). Nicht verbunden mit Key Automation oder einer der genannten Marken; Markenzeichen gehören ihren Eigentümern.

## Lizenz

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation und Levada sind Marken ihrer jeweiligen Eigentümer. Dieses Projekt ist eine unabhängige, inoffizielle Integration und steht in keiner Verbindung zu ihnen; es wird von ihnen weder unterstützt noch empfohlen.*
