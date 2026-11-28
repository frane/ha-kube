# KUBE Gate for Home Assistant

**English** | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Polski](README.pl.md)

Control your gate from Home Assistant — locally over **Bluetooth**, with a **cloud** fallback when you're away. No vendor app required to keep it running.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

The protocol code lives in the library [kubegate](https://github.com/frane/kubegate). Home Assistant installs it automatically.

## Supported gates

These gate automations all use the same **Key Automation KUBE** Wi-Fi/BLE module, sold under different brands. Most owners don't realise their gate is a KUBE device underneath — if your app is one of these, this integration works for you:

| Brand | App |
|---|---|
| **AVO** | AVO |
| **Easy** | Easy |
| **Key Automation** | Key Automation / KUBE |
| **Levada** | Levada |

If your central unit reports as `KUBE…` over Bluetooth (e.g. `KUBEAUW`), you're in the right place.

## Features

- **Cover** — open / close, with live state (open, closed, opening, closing). Bridges to Apple HomeKit as a single Garage Door accessory.
- **Light** — courtesy light as a switchable light with real on/off state.
- **Button** — pedestrian (single leaf).
- **Sensors** — detailed gate state (e.g. *Opening*, *Closed*, *Photocell activated*), plus diagnostics: connection path, Bluetooth signal, total cycles and cycles to maintenance.
- **Adjustable polling** — set how often the status is read over Bluetooth, or switch periodic polling off.
- **Local first, cloud fallback** — commands go over Bluetooth when the gate is in range (fast), and fall back to the cloud relay when it isn't.
- **Easy onboarding** — sign in with your brand account to import your gates automatically, or enter the gate's MAC and passkey by hand.

## Install

1. In Home Assistant, open **HACS**, search for **KUBE Gate** → **Download**. The "Open in HACS" button above takes you straight there.
2. **Restart Home Assistant** (*Settings → System → Restart*).

<details><summary>Not found in HACS?</summary>

If it isn't listed in your HACS yet, add it as a custom repository: **⋮ (top right) → Custom repositories**, Repository `https://github.com/frane/ha-kube`, Type **Integration** → **Add**, then continue with step 1.

Without HACS: copy the folder `custom_components/kube` into the `custom_components` folder of your Home Assistant configuration and restart.
</details>

> **Prerequisite:** your gate must already be set up and paired in the vendor app (AVO / Easy / Key Automation / Levada). This integration uses the gate's existing passkey — it does not pair or provision a gate from scratch.

## Add your gate

*Settings → Devices & Services → Add Integration →* **KUBE Gate**, then pick a method:

### Sign in (recommended)

Choose your **brand**, then sign in with the same account you use in the app:

- **Email / password** — entered directly.
- **Google / Apple** — these accounts have no password here, so there's a quick one-time step on your computer. Just follow the short **[step-by-step guide](docs/sign-in-google-apple.md)** — after that it runs headlessly.

Your gates, their passkeys and keys are imported automatically. If you have more than one gate, you pick which to add.

### Manual

Enter the gate's **Bluetooth MAC** and its **passkey** (a 16-digit number). This sets up local Bluetooth control only.

## Entities

| Entity | Type | What it does |
|---|---|---|
| Gate | Cover (gate) | Open / close; open, closed, opening, closing |
| Light | Light | Courtesy light, on/off state |
| Pedestrian | Button | Opens a single leaf / partial |
| Gate state | Sensor | Detailed status text from the control unit (raw values as attributes) |
| Status poll interval | Number (configuration) | Seconds between status reads; `0` = only after a command |
| Connection | Sensor (diagnostic) | `bluetooth` / `cloud` / `unavailable`; attributes show library version and whether Bluetooth authentication succeeded |
| Signal strength | Sensor (diagnostic) | Bluetooth RSSI of the gate |
| Total cycles | Sensor (diagnostic) | Cycle counter of the control unit |
| Cycles to maintenance | Sensor (diagnostic) | Cycles left until the service interval |

The poll interval can also be changed in the integration's options (*Settings → Devices & Services → KUBE Gate → Configure*).

A redacted diagnostics file can be downloaded from the device page (*Download diagnostics*).

## How it works

Each command is a small encrypted frame. Over **Bluetooth**, the integration performs the KUBE handshake (AES-derived per-connection key) and writes the command locally. When the gate is out of Bluetooth range and you signed in, it instead encrypts the command to the gate's public key, signs it with your installation key, and writes it to the gate's cloud relay — exactly what the official app does remotely.

The status (gate state, light, cycle counters) is read from the control unit over Bluetooth: right after each command and then at the configured poll interval. Changes made with the remote control or the vendor app show up at the next poll. Status needs the gate to be in Bluetooth range — the cloud fallback sends commands but does not report state.
## Credits

Built on [kubegate](https://github.com/frane/kubegate). Not affiliated with Key Automation or any brand listed above; trademarks belong to their owners.

## License

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation and Levada are trademarks of their respective owners. This project is an independent, unofficial integration and is not affiliated with, endorsed by, or supported by any of them.*
