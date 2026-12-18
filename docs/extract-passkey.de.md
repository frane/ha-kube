# Vorhandenen Passkey auslesen (Coexist-Modus)

Nur nötig, wenn du die offizielle KUBE-App **und** Home Assistant parallel
nutzen willst. Home Assistant verwendet dann **denselben** Passkey, den die App
schon hat — am Modul ändert sich nichts, die App behält ihre Ownership.

> **Keine offizielle App nötig?** Überspring das hier und richte mit dem
> **Secret Code der Karte** ein (empfohlener Weg, siehe [README](../README.de.md)).
> Das koppelt das Modul lokal und braucht keinen der Schritte unten. Achtung:
> das ist ein **Takeover** — App und Hersteller-Cloud verlieren ihre Verbindung
> zum Modul. Willst du die App weiter nutzen, nimm den Passkey-/Coexist-Weg hier.

## Warum nicht einfach die Cloud?

Früher ließ sich der Passkey direkt aus der Hersteller-Cloud lesen. Das ist vorbei:

- **Key Automation hat das Backend gehärtet.** Die Marken-Apps erzwingen jetzt
  Firebase App Check (hardware-attestiert), und die alten Account-/Discovery-
  Endpunkte wurden gesperrt oder abgeschaltet. Die einfachen Cloud-Abfragen von
  früher gehen nicht mehr.
- **Die Cloud war ohnehin unzuverlässig** — langsam, träge, mit häufigen
  Verbindungsabbrüchen.

Darum verzichtet dieses Projekt auf die Cloud. **Lokal ist der Weg**, in einem von
zwei Modi:

| Modus | Braucht | App bleibt nutzbar? | Wie |
|---|---|---|---|
| **Local-only** | den **Secret Code** der Karte | Nein — es ist ein Takeover | Code in Home Assistant eingeben; koppelt lokal über Bluetooth |
| **Coexist** | deinen vorhandenen **Passkey** | Ja | Passkey aus der App auslesen (diese Anleitung), in Home Assistant eingeben |

Der Passkey ist ein 16-stelliger Wert, den die App bei der Erst-Kopplung gecacht
hat. Die App zeigt ihn nie an, er muss also ausgelesen werden.

---

## Der einfache Weg: das `kube-passkey`-Tool

[`kube-passkey`](https://github.com/frane/kube-tools) ist ein kleines,
eigenständiges Programm (eine Datei, nichts zu installieren). Es legt kurz einen
privaten WireGuard-Tunnel zwischen Telefon und Rechner, liest den Cloud-Login der
App mit, während er passiert, und gibt deinen Passkey aus. Es speichert und
sendet nichts irgendwohin — alles läuft auf deinem eigenen Rechner.

Weil es auf der echten Anfrage der App mitreitet, funktioniert es für **jede
Marke** (die App liefert den gültigen App-Check-Token; wir lesen nur ihre eigene
Antwort).

### 1 · Herunterladen und starten

**Eine Zeile (empfohlen):**

- **macOS / Linux** — Terminal öffnen und einfügen:
  ```
  curl -fsSL https://github.com/frane/kube-tools/releases/latest/download/install.sh | sh
  ```
- **Windows** — PowerShell öffnen und einfügen:
  ```
  irm https://github.com/frane/kube-tools/releases/latest/download/install.ps1 | iex
  ```

Das lädt die passende Version für deinen Rechner und startet sie.

**Oder manuell:** die
[Releases-Seite](https://github.com/frane/kube-tools/releases/latest) öffnen,
die Datei für dein System (macOS / Windows / Linux) laden und starten. Sie ist
noch nicht signiert, dein System warnt also evtl. einmal:
- **macOS:** Rechtsklick auf die Datei → **Öffnen** → **Öffnen**.
- **Windows:** **Weitere Informationen** → **Trotzdem ausführen**.

Beim Start zeigt es einen QR-Code und öffnet eine Kontrollseite im Browser unter
`http://localhost:7337`. Lass das Fenster laufen.

> **Firewall:** dein Telefon verbindet sich **eingehend** zum Rechner (WireGuard,
> UDP 51820). Eine lokale Firewall kann das blockieren. Zeigt der Tunnel am
> Telefon keinen Handshake, lass `kube-passkey` durch die Firewall (macOS und
> Windows zeigen meist einen Prompt — **Zulassen**), oder schalte die Firewall
> kurz aus.

### 2 · Telefon verbinden (iPhone / iPad — ohne Jailbreak)

1. Die kostenlose **WireGuard**-App aus dem
   [App Store](https://apps.apple.com/app/wireguard/id1441195209) installieren.
2. WireGuard → **＋** → **Aus QR-Code erstellen** → den QR-Code von `kube-passkey`
   scannen (im Terminal oder auf der Kontrollseite).
3. Dem Tunnel einen beliebigen **Namen** geben (z. B. `kube`) und speichern.
   Die VPN-Konfiguration erlauben, wenn iOS fragt.
4. Den Tunnel **einschalten** (Schalter daneben).
5. Am Telefon **`http://10.13.13.1`** in Safari öffnen und **Zertifikat
   herunterladen** tippen → Profil-Download erlauben.
6. **Einstellungen → Allgemein → VPN & Geräteverwaltung** → auf das Profil
   **kube-passkey** tippen → **Installieren** (Code eingeben).
7. **Einstellungen → Allgemein → Info → Zertifikatsvertrauen** → **kube-passkey
   CA** **einschalten**.
8. Deine KUBE-App öffnen (**AVO / Kube Easy / Kube Smart / Levada**). Meist reicht
   das Starten; erscheint nichts, ab- und wieder anmelden.

Innerhalb weniger Sekunden erscheint der Passkey **groß auf der Kontrollseite**
(`http://localhost:7337`) und im Terminal — mit **Kopieren**-Button.

### 3 · Danach

Den WireGuard-Tunnel **ausschalten** und das `kube-passkey`-Profil entfernen
(**Einstellungen → Allgemein → VPN & Geräteverwaltung**). Beides brauchst du nicht
wieder.

---

## Android

**Stock-Android (ohne Root) funktioniert nicht.** Seit Android 7 ignorieren Apps
vom Nutzer installierte Zertifikate, also wird das Tunnel-Zertifikat nie vertraut
und es lässt sich nichts lesen. Das Zertifikat muss als **System**-Zertifikat
installiert sein — also eines von:

### Variante A — Android-Emulator (kein physisches Root nötig)

1. **Android Studio** installieren. In **Device Manager → Create device** ein
   Telefon und ein **Google APIs**-System-Image wählen (diese Variante ist
   rootbar *und* hat Play-Dienste zum Anmelden; „Google Play"-Images sind **nicht**
   rootbar, reines AOSP hat keine Play-Dienste).
2. Emulator starten, dann im Terminal:
   ```
   adb root                     # muss "restarting adbd as root" zeigen
   adb remount                  # /system beschreibbar machen
   ```
3. `kube-passkey` starten, dessen CA-Zertifikat holen (von
   `http://localhost:7337/ca` herunterladen, speichert als `kube-passkey.cer`),
   als **System**-Cert umwandeln und installieren:
   ```
   # Android will PEM, benannt <subject_hash>.0 in /system/etc/security/cacerts
   openssl x509 -inform DER -in kube-passkey.cer -out kube.pem 2>/dev/null || cp kube-passkey.cer kube.pem
   HASH=$(openssl x509 -inform PEM -subject_hash_old -in kube.pem | head -1)
   adb push kube.pem /sdcard/$HASH.0
   adb shell su -c "mv /sdcard/$HASH.0 /system/etc/security/cacerts/ && chmod 644 /system/etc/security/cacerts/$HASH.0"
   adb reboot
   ```
4. Das WLAN des Emulators auf den Tunnel richten: die WireGuard-Config
   (`kube-passkey-wg.conf`, neben dem Programm) in die WireGuard-App des Emulators
   importieren, oder den Emulator-Proxy auf deinen Rechner setzen. Dann die
   Marken-APK installieren (`adb install deine-marke.apk` von einem seriösen
   Mirror), öffnen, anmelden — der Passkey erscheint auf der Kontrollseite.

### Variante B — Gerootetes Android-Telefon

Gleiches Prinzip auf echter Hardware: mit **Magisk** das *„Move Certificates"*- /
System-Cert-Modul nutzen, um die `kube-passkey`-CA zum System-Zertifikat zu
machen, Tunnel einschalten, App öffnen. Der Passkey erscheint auf der
Kontrollseite.

> Auf einem gerooteten Telefon kannst du den Passkey auch direkt aus dem
> App-Speicher lesen (`/data/data/com.keyautomation.kubeuf.<marke>`), dann
> `grep -rai -e blekey -e passkey .` — der Tunnel-Weg oben ist aber meist
> einfacher.

---

## Passkey in Home Assistant eintragen

*Einstellungen → Geräte & Dienste → Integration hinzufügen →* **KUBE Gate** →
Marke wählen → **Ich nutze die App bereits — Passkey eingeben** → Bluetooth-MAC
des Tors und den Passkey eingeben. Fertig — Home Assistant steuert das Tor nun
lokal, parallel zur App.

### Die Colon-Blob-Form

Sieht ein Wert aus wie `114:117:101:…` (Zahlen mit Doppelpunkten), ist das der
Passkey, XOR-maskiert mit dem BLE-Namen des Moduls. In das Passkey-Feld einfügen,
während das Modul in Bluetooth-Reichweite ist — es wird automatisch dekodiert
(oder `kubegate`s `decode_passkey(blob, ble_name)` nutzen). `kube-passkey`
dekodiert das bereits und zeigt den fertigen 16-stelligen Passkey.

---

## Fehlersuche

- **Tunnel zeigt keinen Handshake / App sagt „kein Internet":** Firewall — siehe
  Hinweis oben. `kube-passkey` eingehend (UDP 51820) zulassen oder Firewall kurz
  aus.
- **Nach dem App-Start passiert nichts:** vollständig ab- und wieder anmelden, um
  einen frischen Login zu erzwingen; Tunnel anlassen.
- **Kontrollseite nicht erreichbar:** sicherstellen, dass das `kube-passkey`-
  Fenster noch läuft; `http://localhost:7337` öffnen.
