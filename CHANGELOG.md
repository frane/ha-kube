# Changelog

## 1.0.9

- Requires kubegate 0.2.9. Two fixes: setup now generates the passkey in the vendor app's exact format (a zero-padded decimal number, which the module stores as a number — a plain alphanumeric key is mangled by some firmware), and the card's secret code is checksum-validated before setup writes anything (a mistyped/wrong code is caught up front).


## 1.0.8

- Requires kubegate 0.2.8: setup verification now matches the vendor app's enrollment exactly (writes and handshake on one connection, no reconnect), and logs whether the new key committed.


## 1.0.7

- Requires kubegate 0.2.7. Fixes a regression where control broke on ESPHome/other BLE proxies (command writes are no longer acknowledged, matching the vendor app). Setup log now also captures what the module responds during the handshake.


## 1.0.6

- Requires kubegate 0.2.6. Includes the 1.0.5 setup-verify fix (full control handshake) and adds module model + firmware/device-info to the setup log, so a failed setup report identifies the exact KUBE variant.


## 1.0.5

- Requires kubegate 0.2.5: setup verifies with the full control handshake, fixing modules that reject setup verification unless the status notify is subscribed first.


## 1.0.4

- Requires kubegate 0.2.4: setup now verifies on a fresh connection (the path control uses), fixing a false "wrong passkey" failure right after a successful pairing.


## 1.0.3

- Requires kubegate 0.2.3: all BLE writes are acknowledged now, fixing setup/control on weaker Bluetooth adapters.


## 1.0.2

- Requires kubegate 0.2.2: more robust Bluetooth handshake on weak links (acknowledged auth-token write).


## 1.0.1

Set up on an already-paired gate now works with the secret code too (take-over), not just factory-fresh modules.

- Requires kubegate 0.2.1.
- Secret-code setup takes over a module that is still paired to the vendor app, exactly like the app's own re-pair. Verified end-to-end on hardware.


## 1.0.0

Local-only rewrite. The vendor cloud path is gone.

**Why:** Key Automation hardened the backend — the brand apps now enforce
Firebase App Check (hardware-attested) and the old account/discovery endpoints
were locked down or switched off, so third-party cloud reads no longer work. The
cloud was slow and unreliable anyway. Bluetooth is the dependable, local way to
run a gate, so that's all this integration does now.

**Two ways to set up — your choice:**
- **Secret code (recommended):** a local take-over with the card's code. Home
  Assistant becomes the controller and the official app is replaced.
- **Existing passkey:** run alongside the official app (coexist). Getting the
  passkey is more involved — see the guide.

**Changes**
- Removed the cloud/account login and discovery entirely.
- Set up via the card's secret code (local take-over) or an existing passkey.
- Reconfigure an installed gate without deleting it — re-pair with the secret
  code, or enter a passkey.
- Bluetooth discovery no longer re-offers a gate that is already set up.
- Detailed, redacted provisioning logs for easier bug reports.
- Requires kubegate 0.2.0.

Addresses the cloud lockout reported in #1 and #2.
