# Changelog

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
