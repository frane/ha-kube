# KUBE Gate for Home Assistant

**English** | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Polski](README.pl.md)

Control your gate from Home Assistant — locally over **Bluetooth**, with a **cloud** fallback when you're away. No vendor app required to keep it running.

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz/)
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

- **Cover** — open / close, with live open/closed state. Bridges to Apple HomeKit as a single Garage Door accessory.
- **Buttons** — pedestrian (single leaf) and courtesy light.
- **Sensor** — gate state.
- **Local first, cloud fallback** — commands go over Bluetooth when the gate is in range (fast), and fall back to the cloud relay when it isn't.
- **Easy onboarding** — sign in with your brand account to import your gates automatically, or enter the gate's MAC and passkey by hand.

## Install

1. In Home Assistant, open **HACS**, search for **KUBE Gate** → **Download**. The "Open in HACS" button above takes you straight there.
2. **Restart Home Assistant** (*Settings → System → Restart*).

<details><summary>Not found in HACS?</summary>

Older HACS versions only know it as a custom repository: **⋮ (top right) → Custom repositories**, Repository `https://github.com/frane/ha-kube`, Type **Integration** → **Add**, then continue with step 1.

Without HACS: copy the folder `custom_components/kube` into the `custom_components` folder of your Home Assistant configuration and restart.
</details>

> **Prerequisite:** your gate must already be set up and paired in the vendor app (AVO / Easy / Key Automation / Levada). This integration uses the gate's existing passkey — it does not pair or provision a gate from scratch.

## Add your gate

*Settings → Devices & Services → Add Integration →* **KUBE Gate**, then pick a method:

### Sign in (recommended)

Choose your **brand**, then sign in with the same account you use in the app:

- **Email / password** — entered directly.
- **Google / Apple** — these accounts have no password here. Use the included **login helper** to get a one-time **refresh token**: download [`login_helper.html`](login_helper.html), run `python3 -m http.server 8765` in its folder, open `http://localhost:8765/login_helper.html`, sign in, and paste the shown **Email** + **Refresh token** into Home Assistant. After that it runs headlessly.

Your gates, their passkeys and keys are imported automatically. If you have more than one gate, you pick which to add.

### Manual

Enter the gate's **Bluetooth MAC** and its **passkey** (a 16-digit number). This sets up local Bluetooth control only.

## Entities

| Entity | Type | What it does |
|---|---|---|
| Gate | Cover (garage) | Open / close, open-closed state |
| Pedestrian | Button | Opens a single leaf / partial |
| Light | Button | Courtesy light |
| Gate state | Sensor | `open` / `closed` (raw values as attributes) |

## How it works

Each command is a small encrypted frame. Over **Bluetooth**, the integration performs the KUBE handshake (AES-derived per-connection key) and writes the command locally. When the gate is out of Bluetooth range and you signed in, it instead encrypts the command to the gate's public key, signs it with your installation key, and writes it to the gate's cloud relay — exactly what the official app does remotely.

Open/closed state is read from the gate's live output (`cgrp.r6`). The raw `cstate` field is reported as an attribute but is not a reliable position on current firmware.

## Credits

Built on [kubegate](https://github.com/frane/kubegate). Not affiliated with Key Automation or any brand listed above; trademarks belong to their owners.

## License

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation and Levada are trademarks of their respective owners. This project is an independent, unofficial integration and is not affiliated with, endorsed by, or supported by any of them.*
