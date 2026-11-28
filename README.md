# ha-kube — Home Assistant integration for KUBE gate automations

Control your gate from Home Assistant — locally over **Bluetooth (BLE)**.
The KUBE WiFi/BLE module is sold under several brands; if your app is one of
these, this works for you:

> **AVO · Easy · Key Automation · Levada**

Many owners don't realise their "AVO" or "Levada" gate runs on the KUBE
platform underneath.

Built on the [`kubegate`](https://github.com/frane/kubegate) protocol library.

## Features
- **Cover** entity: open / close, with live state (opening / closing / open / closed).
- **Buttons**: pedestrian (single leaf) and courtesy light.
- **Sensor**: detailed gate state.
- **Hybrid onboarding**: sign in with your brand account to auto-discover gates
  and passkeys, or enter MAC + passkey manually.

## Status
- ✅ Local BLE control & status — verified on real hardware.
- ✅ Cloud (remote) fallback — BLE-preferred, cloud relay when out of range; verified on real hardware.

## Install (HACS)
1. HACS → Integrations → Custom repositories → add this repo (category: Integration).
2. Install, restart Home Assistant.
3. Settings → Devices & Services → Add Integration → **KUBE Gate**.

### Onboarding
- **Sign in**: pick your brand, enter email/password (or paste a refresh token
  for Google/Apple logins). Gates, passkeys and keys import automatically.
- **Manual**: enter the Bluetooth MAC and the 16-digit passkey.

## Notes
- A Bluetooth adapter/proxy in range of the gate is required for local control.
- Gate-state codes can vary by central firmware; see `kubegate/states.py`.

## License
Apache-2.0. Not affiliated with Key Automation or any brand listed above.
