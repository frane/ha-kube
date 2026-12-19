# KUBE Gate for Home Assistant

**English** | [Deutsch](README.de.md) | [Italiano](README.it.md) | [Polski](README.pl.md)

Control your gate from Home Assistant.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

The protocol lives in the library [kubegate](https://github.com/frane/kubegate); Home Assistant installs it for you.

## Supported gates

These gates all use the same **Key Automation KUBE** Bluetooth module under the hood, sold under a handful of brands. Most owners don't realise their gate is a KUBE device at all — if your app is one of these, you're in the right place:

| Brand | App |
|---|---|
| **AVO** | AVO |
| **Easy** | Kube Easy |
| **Key Automation** | Kube Smart / Key Automation |
| **Levada** | Levada |

If your central unit shows up as `KUBE…` over Bluetooth (e.g. `KUBEAUW`, `KUBELU`), this is for you.

## Features

- **Cover** — open and close, with live state (opening, open, closing, closed). Bridges to Apple HomeKit as a single garage-door accessory.
- **Light** — the courtesy light as a normal switchable light, with real on/off state.
- **Buttons** — pedestrian (single leaf) and a toggle (one press opens or closes).
- **Sensors** — the gate's detailed state (*Opening*, *Closed*, *Photocell activated*…), plus diagnostics: connection, Bluetooth signal, total cycles and cycles to the next service.
- **Adjustable polling** — choose how often the status is read over Bluetooth, or turn periodic polling off entirely.

## Install

1. In Home Assistant, open **HACS**, search for **KUBE Gate** → **Download**. The "Open in HACS" button above takes you straight there.
2. **Restart Home Assistant** (*Settings → System → Restart*).

<details><summary>Not found in HACS?</summary>

If it isn't listed yet, add it as a custom repository: **⋮ (top right) → Custom repositories**, Repository `https://github.com/frane/ha-kube`, Type **Integration** → **Add**, then continue with step 1.

Without HACS: copy the folder `custom_components/kube` into your Home Assistant `custom_components` folder and restart.
</details>

## Add your gate

*Settings → Devices & Services → Add Integration →* **KUBE Gate**. Modules in Bluetooth range are discovered automatically. Pick your **brand**, then choose one of two ways to set it up — it's an either/or:

### With the card's secret code (recommended)

The simpler route. Enter the module's **Bluetooth MAC** (prefilled when discovered) and the **secret code** printed on the card that came with your module. Home Assistant pairs with the module and sets its own key — no app, no account, nothing to sign into.

This is a **take-over**, exactly like the app's first pairing: it replaces the current app pairing and any shared access. Your radio hand-transmitters keep working — they live in the control unit, not the KUBE module — and it's reversible: re-entering the card in the official app pairs it back.

### With an existing passkey (keep using the app)

Choose this to run Home Assistant **alongside** the official app, without changing anything on the module. Enter the gate's **Bluetooth MAC** and its existing **passkey**. It's a bit more involved, because the app never shows the passkey — so it has to be read out of the app once.

The easiest way is the small [`kube-passkey`](https://github.com/frane/kube-tools) tool: download it, run it, scan a QR with WireGuard, open your app — it prints the passkey. Works on **iPhone without jailbreak**; Android needs a rooted device or an emulator.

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
| Connection | Sensor (diagnostic) | `bluetooth` / `unavailable`; attributes show the library version and whether authentication succeeded |
| Signal strength | Sensor (diagnostic) | Bluetooth RSSI of the gate |
| Total cycles | Sensor (diagnostic) | Cycle counter of the control unit |
| Cycles to maintenance | Sensor (diagnostic) | Cycles left until the service interval |

The poll interval can also be changed later under *Settings → Devices & Services → KUBE Gate → Configure*. A redacted diagnostics file is available from the device page (*Download diagnostics*).

## How it works

Each command is a small encrypted frame sent to the module over **Bluetooth** after the KUBE handshake (an AES-derived, per-connection key). Setting up with the card writes the secret code as the module's master key and then sets Home Assistant's own passkey; from there, commands and status reads are a direct conversation with the module.

Status (gate state, light, cycle counters) is read right after each command and then at your chosen poll interval, so changes made with the remote or the vendor app show up at the next poll.

<details><summary>Why no cloud or account login?</summary>

Earlier versions could sign in with your vendor account and fetch the gate from the cloud. That stopped working when the manufacturer closed the backend to third parties — but it's no real loss: the cloud link was slow and flaky, and even the official app leans on Bluetooth for the actual work. Talking to the module directly is simply the dependable way, so that's the path this integration takes.
</details>

## Credits

Built on [kubegate](https://github.com/frane/kubegate). Not affiliated with Key Automation or any brand listed above; trademarks belong to their owners.

## License

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation and Levada are trademarks of their respective owners. This project is an independent, unofficial integration and is not affiliated with, endorsed by, or supported by any of them.*
