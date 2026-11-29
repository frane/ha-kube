# Signing in with Google or Apple

**Do you sign in to your gate app (AVO / Easy / Key Automation / Levada) with an
email address and a password?**
Then you don't need this page at all — just type that email and password straight
into Home Assistant and you're done. 🎉

This guide is **only** for people who tap *"Sign in with Google"* or
*"Sign in with Apple"* in the app.

---

## Why is there an extra step?

Google and Apple only allow their sign-in window to open on **your own computer**
(a web address called `localhost`), never on a random device like your Home
Assistant box. That's their security rule, not ours — so there's one small,
**one-time** step on your computer. After it's done, Home Assistant logs in by
itself from then on. You never have to repeat this.

---

## Step by step

### 1. Download the helper
Download **[`login_helper.html`](../login_helper.html)** to your computer
(right-click → *Save link as…*). Put it anywhere you like, e.g. your Downloads
folder.

### 2. Open it the right way
It has to open through `localhost`. Pick whichever is easiest for you:

**Easiest — double-click a starter** (put it in the same folder as the helper):
- **Mac:** download **[`login_helper.command`](../login_helper.command)** and
  double-click it. (First time, macOS may say *"unidentified developer"* →
  right-click it → **Open** → **Open**.)
- **Windows:** download **[`login_helper.bat`](../login_helper.bat)** and
  double-click it.

A sign-in page opens in your browser automatically. ✅

**Or, by hand** (any system with Python):
open a terminal in the folder with the file and run
```
python3 -m http.server 8765 --bind 127.0.0.1
```
then open **http://localhost:8765/login_helper.html** in your browser.

### 3. Sign in
On the page: pick your **brand**, click **Sign in with Google** (or Apple), and
log in exactly like you do in the app.

### 4. Copy the two values
The page then shows your **Email** and a **Refresh token**, each with a *Copy*
button.

### 5. Paste them into Home Assistant
Back in Home Assistant's *Sign in → Google or Apple* screen, paste the **Email**
and the **Refresh token** into the two fields and press **Submit**. Done — your
gates are imported automatically.

---

## If something goes wrong

- **"unauthorized domain" / nothing happens after clicking Google:** you opened
  the file directly (as `file://…`). Use one of the `localhost` methods in step 2.
- **The popup doesn't appear:** your browser blocked it — allow popups for the
  page and click the button again.
- **"Python not found":** install it from [python.org](https://www.python.org/downloads/)
  (Windows) — on most Macs it's already there. Or just use email + password in
  Home Assistant instead, if your account has one.

---

Your email and token stay **on your own computer and in your Home Assistant** —
the helper talks only to Google/Firebase and uploads nothing anywhere else.
