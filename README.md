# KUBE Gate for Home Assistant

**English** | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Polski](README.pl.md)

Control your gate from Home Assistant — fully **local over Bluetooth**. No vendor app, no account, no cloud.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

The protocol code lives in the library [kubegate](https://github.com/frane/kubegate). Home Assistant installs it automatically.

## Why local, not cloud

Earlier it was possible to use the vendor cloud. Not anymore — and that's by choice:

- **Key Automation hardened the backend.** The brand apps now enforce Firebase App Check (hardware-attested) and the old account/discovery endpoints were locked down or switched off, so the simple cloud reads that used to work no longer do.
- **The cloud was unreliable anyway** — slow, sluggish, with frequent connection drops. Not something to depend on for opening a gate.

So this integration is **local-only over Bluetooth**. Two ways to set it up: the **card's secret code** (a local take-over) or your **existing passkey** (run alongside the official app). Both are covered below.

## Supported gates

These gate automations all use the same **Key Automation KUBE** Bluetooth module, sold under different brands. Most owners don't realise their gate is a KUBE device underneath — if your app is one of these, this integration works for you:

| Brand | App |
|---|---|
| **AVO** | AVO |
| **Easy** | Kube Easy |
| **Key Automation** | Kube Smart / Key Automation |
| **Levada** | Levada |

If your central unit reports as `KUBE…` over Bluetooth (e.g. `KUBEAUW`), you're in the right place.

## Features

- **Cover** — open / close, with live state (open, closed, opening, closing). Bridges to Apple HomeKit as a single Garage Door accessory.
- **Light** — courtesy light as a switchable light with real on/off state.
- **Buttons** — pedestrian (single leaf) and toggle (one press opens/closes).
- **Sensors** — detailed gate state (e.g. *Opening*, *Closed*, *Photocell activated*), plus diagnostics: connection, Bluetooth signal, total cycles and cycles to maintenance.
- **Adjustable polling** — set how often the status is read over Bluetooth, or switch periodic polling off.
- **Fully local** — every command and status read goes over Bluetooth; no account, no internet. If the gate is far from Home Assistant, an [ESP32 Bluetooth proxy](https://esphome.io/projects/?type=bluetooth) near it extends the range.

## Install

1. In Home Assistant, open **HACS**, search for **KUBE Gate** → **Download**. The "Open in HACS" button above takes you straight there.
2. **Restart Home Assistant** (*Settings → System → Restart*).

<details><summary>Not found in HACS?</summary>

If it isn't listed in your HACS yet, add it as a custom repository: **⋮ (top right) → Custom repositories**, Repository `https://github.com/frane/ha-kube`, Type **Integration** → **Add**, then continue with step 1.

Without HACS: copy the folder `custom_components/kube` into the `custom_components` folder of your Home Assistant configuration and restart.
</details>

## Add your gate

*Settings → Devices & Services → Add Integration →* **KUBE Gate**. Modules in Bluetooth range are discovered automatically. Pick your **brand**, then one of two setup methods:

### With the card's secret code (recommended)

Enter the module's **Bluetooth MAC** (prefilled when discovered) and the **secret code** printed on the card that came with your module. Home Assistant pairs with the module locally over Bluetooth and sets its own key — no app, account or internet needed.

This is a **take-over**, exactly like the app's first pairing: it replaces the current app pairing and any shared access. Your radio hand-transmitters keep working (they live in the control unit, not the KUBE module), and it is reversible — re-entering the card in the official app pairs it back. Keep the module powered and in Bluetooth range (a Bluetooth proxy helps if the gate is far from Home Assistant).

### With an existing passkey (keep using the app)

Choose this to run Home Assistant **alongside** the official app, without changing anything on the module. Enter the gate's **Bluetooth MAC** and its existing **passkey**. The app never shows the passkey, so it has to be read out of the app once.

The easiest way is the small [`kube-passkey`](https://github.com/frane/kube-tools) tool: download it, run it, scan a QR with WireGuard, open your app — it prints the passkey. Works on **iPhone without jailbreak**; Android needs a rooted device or emulator.

**→ [Step-by-step extraction guide (iPhone / Android)](docs/extract-passkey.md)**

## Entities

| Entity | Type | What it does |
|---|---|---|
| Gate | Cover (gate) | Open / close; open, closed, opening, closing |
| Light | Light | Courtesy light, on/off state |
| Pedestrian | Button | Opens a single leaf / partial |
| Toggle | Button | One press opens or closes (single-command gates) |
| Gate state | Sensor | Detailed status text from the control unit (raw values as attributes) |
| Status poll interval | Number (configuration) | Seconds between status reads; `0` = only after a command |
| Connection | Sensor (diagnostic) | `bluetooth` / `unavailable`; attributes show library version and whether Bluetooth authentication succeeded |
| Signal strength | Sensor (diagnostic) | Bluetooth RSSI of the gate |
| Total cycles | Sensor (diagnostic) | Cycle counter of the control unit |
| Cycles to maintenance | Sensor (diagnostic) | Cycles left until the service interval |

The poll interval can also be changed in the integration's options (*Settings → Devices & Services → KUBE Gate → Configure*).

A redacted diagnostics file can be downloaded from the device page (*Download diagnostics*).

## How it works

Each command is a small encrypted frame written over **Bluetooth** after the KUBE handshake (an AES-derived, per-connection key). Setting up with the card writes the secret code as the module's master key and then sets Home Assistant's own passkey; from then on every command and status read is local.

The status (gate state, light, cycle counters) is read from the control unit over Bluetooth right after each command and then at the configured poll interval. Changes made with the remote control or the vendor app show up at the next poll. If the gate is out of Bluetooth range, add an ESP32 Bluetooth proxy near it — Home Assistant uses it automatically as a radio bridge.

## Credits

Built on [kubegate](https://github.com/frane/kubegate). Not affiliated with Key Automation or any brand listed above; trademarks belong to their owners.

## License

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation and Levada are trademarks of their respective owners. This project is an independent, unofficial integration and is not affiliated with, endorsed by, or supported by any of them.*
