# Getting your existing passkey (coexist mode)

Use this **only** if you want to keep the official KUBE app **and** Home Assistant
running side by side. Home Assistant then uses the **same** passkey the app
already has, so nothing on the module changes and the app keeps its ownership.

> **Don't need the official app?** Skip this entirely and set up with the
> **secret code from the card** (the recommended path in the
> [README](../README.md)). That provisions the module locally and needs none of
> the steps below. Note it is a **take-over**: the app and the vendor cloud lose
> their connection to the module. If you want to keep using the app, use the
> passkey/coexist path described here instead.

## Why not just use the cloud?

Earlier versions could read the passkey straight from the vendor cloud. That is
over:

- **Key Automation hardened the backend.** The brand apps now enforce Firebase
  App Check (hardware-attested) and the old account/discovery endpoints were
  locked down or switched off. The simple cloud reads that used to work no longer
  do.
- **The cloud was never reliable anyway.** In practice it proved slow and
  sluggish, with frequent connection drops — not something to depend on for
  opening your gate.

So this project drops the cloud. **Local is the way to go**, in one of two modes:

| Mode | Needs | Keeps the app working? | How |
|---|---|---|---|
| **Local-only** | the **secret code** on the module's card | No — it's a take-over | Enter the code in Home Assistant; it pairs locally over Bluetooth |
| **Coexist** | your existing **passkey** | Yes | Read the passkey out of the app (this guide), enter it in Home Assistant |

The passkey is a 16-character value the app cached when it first paired. The app
never shows it, so it has to be read back out.

---

## The easy way: the `kube-passkey` tool

[`kube-passkey`](https://github.com/frane/kube-tools) is a small self-contained
program (one file, nothing to install). It briefly puts a private WireGuard
tunnel between your phone and your computer, reads the app's own cloud login as it
happens, and prints your passkey. It never stores or sends anything anywhere — it
all runs on your own machine.

Because it rides the genuine app's own request, it works for **every brand**
(the app supplies the valid App Check token; we only read its own reply).

### 1 · Download and run it

**One line (recommended):**

- **macOS / Linux** — open Terminal and paste:
  ```
  curl -fsSL https://github.com/frane/kube-tools/releases/latest/download/install.sh | sh
  ```
- **Windows** — open PowerShell and paste:
  ```
  irm https://github.com/frane/kube-tools/releases/latest/download/install.ps1 | iex
  ```

This downloads the right build for your computer and starts it.

**Or download manually:** open the
[releases page](https://github.com/frane/kube-tools/releases/latest), download
the file for your system (macOS / Windows / Linux) and run it. It isn't
code-signed yet, so your system may warn once:
- **macOS:** right-click the file → **Open** → **Open**.
- **Windows:** **More info** → **Run anyway**.

When it starts it prints a QR code and opens a control page in your browser at
`http://localhost:7337`. Leave the window running.

> **Firewall:** your phone connects *in* to your computer (WireGuard, UDP 51820).
> A local firewall can block that. If your phone's tunnel shows no handshake,
> allow `kube-passkey` through the firewall (macOS and Windows usually pop up a
> prompt — click **Allow**), or briefly turn the firewall off while you do this.

### 2 · Connect your phone (iPhone / iPad — no jailbreak)

1. Install the free **WireGuard** app from the
   [App Store](https://apps.apple.com/app/wireguard/id1441195209).
2. Open WireGuard → **＋** → **Create from QR code** → scan the QR code shown by
   `kube-passkey` (in the terminal or on the control page).
3. Give the tunnel any **name** (e.g. `kube`) and save. Allow the VPN
   configuration when iOS asks.
4. Turn the tunnel **on** (the toggle next to it).
5. On the phone, open **`http://10.13.13.1`** in Safari and tap
   **Download the certificate** → allow the profile download.
6. **Settings → General → VPN & Device Management** → tap the **kube-passkey**
   profile → **Install** (enter your passcode).
7. **Settings → General → About → Certificate Trust Settings** → turn
   **kube-passkey CA** **on**.
8. Open your KUBE app (**AVO / Kube Easy / Kube Smart / Levada**). Just launching
   it is usually enough; if nothing appears, sign out and back in.

Within a few seconds the passkey appears **big on the control page**
(`http://localhost:7337`) and in the terminal — with a **copy** button.

### 3 · When you're done

Turn the WireGuard tunnel **off** and remove the `kube-passkey` profile
(**Settings → General → VPN & Device Management**). You don't need either again.

---

## Android

**Stock (non-rooted) Android does not work.** Since Android 7, apps ignore
user-installed certificates, so the tunnel's certificate is never trusted and
nothing can be read. You need the certificate installed as a **system**
certificate, which means one of:

### Option A — Android emulator (no physical root needed)

1. Install **Android Studio**. In **Device Manager → Create device**, pick a
   phone and a **Google APIs** system image (that variant is rootable *and* has
   Play services for sign-in; "Google Play" images are **not** rootable, plain
   AOSP has no Play services).
2. Start the emulator, then in a terminal:
   ```
   adb root                     # must print "restarting adbd as root"
   adb remount                  # make /system writable
   ```
3. Start `kube-passkey`, get its CA certificate (download it from
   `http://localhost:7337/ca`, it saves as `kube-passkey.cer`), convert and
   install it as a **system** cert:
   ```
   # Android wants PEM named <subject_hash>.0 in /system/etc/security/cacerts
   openssl x509 -inform DER -in kube-passkey.cer -out kube.pem 2>/dev/null || cp kube-passkey.cer kube.pem
   HASH=$(openssl x509 -inform PEM -subject_hash_old -in kube.pem | head -1)
   adb push kube.pem /sdcard/$HASH.0
   adb shell su -c "mv /sdcard/$HASH.0 /system/etc/security/cacerts/ && chmod 644 /system/etc/security/cacerts/$HASH.0"
   adb reboot
   ```
4. Point the emulator's Wi-Fi at the tunnel: import the WireGuard config
   (`kube-passkey-wg.conf`, next to the program) into the emulator's WireGuard
   app, or set the emulator proxy to your computer. Then install the brand APK
   (`adb install your-brand.apk` from a reputable mirror), open it, sign in, and
   the passkey appears on the control page.

### Option B — Rooted Android phone

Same idea on real hardware: with **Magisk**, use the *"Move Certificates"* /
system-cert module to turn the `kube-passkey` CA into a system certificate, turn
the WireGuard tunnel on, open the app. The passkey appears on the control page.

> On a rooted phone you can also just read the passkey out of the app's storage
> directly (`/data/data/com.keyautomation.kubeuf.<brand>`), then
> `grep -rai -e blekey -e passkey .` — but the tunnel route above is usually
> simpler.

---

## Put the passkey into Home Assistant

*Settings → Devices & Services → Add Integration →* **KUBE Gate** → pick your
brand → **I already use the app — enter the passkey** → enter the gate's
Bluetooth MAC and the passkey. Done — Home Assistant now controls the gate
locally, alongside the app.

### The colon-blob form

If a value looks like `114:117:101:…` (numbers separated by colons), that's the
passkey XOR-masked with the module's BLE name. Paste it into the manual-passkey
field while the module is in Bluetooth range and it decodes automatically (or use
`kubegate`'s `decode_passkey(blob, ble_name)`). `kube-passkey` already decodes it
for you and shows the final 16-character passkey.

---

## Troubleshooting

- **Phone tunnel shows no handshake / app says "no internet":** firewall — see
  the note above. Allow `kube-passkey` incoming (UDP 51820) or disable the
  firewall briefly.
- **Nothing appears after opening the app:** fully sign out and back in to force
  a fresh login; keep the tunnel on.
- **Control page not reachable:** make sure the `kube-passkey` window is still
  running; open `http://localhost:7337`.
