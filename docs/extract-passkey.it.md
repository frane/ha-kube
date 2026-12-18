# Leggere la tua passkey esistente (modalità coexist)

Serve **solo** se vuoi usare l'app ufficiale KUBE **e** Home Assistant in
parallelo. Home Assistant usa allora la **stessa** passkey che l'app ha già — sul
modulo non cambia nulla e l'app mantiene la sua proprietà.

> **Non ti serve l'app ufficiale?** Salta tutto questo e configura con il
> **codice segreto della tessera** (il metodo consigliato, vedi
> [README](../README.it.md)). Accoppia il modulo in locale e non richiede nessuno
> dei passaggi sotto. Attenzione: è un **take-over** — app e cloud del produttore
> perdono la connessione al modulo. Se vuoi continuare a usare l'app, usa il
> metodo passkey/coexist descritto qui.

## Perché non usare semplicemente il cloud?

Prima la passkey si leggeva direttamente dal cloud del produttore. È finita:

- **Key Automation ha irrigidito il backend.** Le app ora impongono Firebase App
  Check (con attestazione hardware) e i vecchi endpoint di account/discovery sono
  stati bloccati o spenti. Le semplici letture cloud di prima non funzionano più.
- **Il cloud era comunque inaffidabile** — lento, pigro, con frequenti cadute di
  connessione.

Perciò questo progetto rinuncia al cloud. **Il locale è la strada**, in una di due
modalità:

| Modalità | Richiede | L'app resta utilizzabile? | Come |
|---|---|---|---|
| **Solo locale** | il **codice segreto** della tessera | No — è un take-over | Inserisci il codice in Home Assistant; accoppia in locale via Bluetooth |
| **Coexist** | la tua **passkey** esistente | Sì | Leggi la passkey dall'app (questa guida), inseriscila in Home Assistant |

La passkey è un valore di 16 caratteri che l'app ha memorizzato al primo
accoppiamento. L'app non la mostra mai, va quindi riletta.

---

## Il modo semplice: lo strumento `kube-passkey`

[`kube-passkey`](https://github.com/frane/kube-tools) è un piccolo programma
autonomo (un file, niente da installare). Crea per un momento un tunnel WireGuard
privato tra telefono e computer, legge il login cloud dell'app mentre avviene, e
stampa la tua passkey. Non memorizza né invia nulla da nessuna parte — gira tutto
sulla tua macchina.

Poiché sfrutta la richiesta autentica dell'app, funziona per **ogni marchio**
(l'app fornisce il token App Check valido; noi leggiamo solo la sua risposta).

### 1 · Scarica ed esegui

**Una riga (consigliato):**

- **macOS / Linux** — apri il Terminale e incolla:
  ```
  curl -fsSL https://github.com/frane/kube-tools/releases/latest/download/install.sh | sh
  ```
- **Windows** — apri PowerShell e incolla:
  ```
  irm https://github.com/frane/kube-tools/releases/latest/download/install.ps1 | iex
  ```

Scarica la versione giusta per il tuo computer e la avvia.

**Oppure scarica a mano:** apri la
[pagina delle release](https://github.com/frane/kube-tools/releases/latest),
scarica il file per il tuo sistema (macOS / Windows / Linux) ed eseguilo. Non è
ancora firmato, quindi il sistema potrebbe avvisarti una volta:
- **macOS:** clic destro sul file → **Apri** → **Apri**.
- **Windows:** **Ulteriori informazioni** → **Esegui comunque**.

All'avvio mostra un codice QR e apre una pagina di controllo nel browser su
`http://localhost:7337`. Lascia la finestra in esecuzione.

> **Firewall:** il telefono si connette **in entrata** al computer (WireGuard, UDP
> 51820). Un firewall locale può bloccarlo. Se il tunnel sul telefono non mostra
> handshake, consenti `kube-passkey` nel firewall (macOS e Windows mostrano di
> solito un prompt — **Consenti**), oppure disattiva brevemente il firewall.

### 2 · Collega il telefono (iPhone / iPad — senza jailbreak)

1. Installa l'app gratuita **WireGuard** dall'
   [App Store](https://apps.apple.com/app/wireguard/id1441195209).
2. WireGuard → **＋** → **Crea da codice QR** → scansiona il QR mostrato da
   `kube-passkey` (nel terminale o sulla pagina di controllo).
3. Dai al tunnel un **nome** qualsiasi (es. `kube`) e salva. Consenti la
   configurazione VPN quando iOS lo chiede.
4. **Attiva** il tunnel (l'interruttore accanto).
5. Sul telefono apri **`http://10.13.13.1`** in Safari e tocca **Scarica il
   certificato** → consenti il download del profilo.
6. **Impostazioni → Generali → VPN e gestione dispositivi** → tocca il profilo
   **kube-passkey** → **Installa** (inserisci il codice).
7. **Impostazioni → Generali → Info → Impostazioni di fiducia certificati** →
   attiva **kube-passkey CA**.
8. Apri la tua app KUBE (**AVO / Kube Easy / Kube Smart / Levada**). Di solito
   basta avviarla; se non compare nulla, esci e rientra.

In pochi secondi la passkey compare **grande sulla pagina di controllo**
(`http://localhost:7337`) e nel terminale — con un pulsante **copia**.

### 3 · Quando hai finito

**Disattiva** il tunnel WireGuard e rimuovi il profilo `kube-passkey`
(**Impostazioni → Generali → VPN e gestione dispositivi**). Non servono più.

---

## Android

**Android normale (senza root) non funziona.** Da Android 7 le app ignorano i
certificati installati dall'utente, quindi il certificato del tunnel non è mai
considerato attendibile e non si può leggere nulla. Serve il certificato
installato come certificato di **sistema**, cioè una di queste:

### Opzione A — Emulatore Android (niente root fisico)

1. Installa **Android Studio**. In **Device Manager → Create device** scegli un
   telefono e un'immagine di sistema **Google APIs** (questa variante è rootabile
   *e* ha i Play services per l'accesso; le immagini "Google Play" **non** sono
   rootabili, AOSP puro non ha i Play services).
2. Avvia l'emulatore, poi nel terminale:
   ```
   adb root                     # deve stampare "restarting adbd as root"
   adb remount                  # rende /system scrivibile
   ```
3. Avvia `kube-passkey`, prendi il suo certificato CA (scaricalo da
   `http://localhost:7337/ca`, si salva come `kube-passkey.cer`), convertilo e
   installalo come cert di **sistema**:
   ```
   # Android vuole PEM chiamato <subject_hash>.0 in /system/etc/security/cacerts
   openssl x509 -inform DER -in kube-passkey.cer -out kube.pem 2>/dev/null || cp kube-passkey.cer kube.pem
   HASH=$(openssl x509 -inform PEM -subject_hash_old -in kube.pem | head -1)
   adb push kube.pem /sdcard/$HASH.0
   adb shell su -c "mv /sdcard/$HASH.0 /system/etc/security/cacerts/ && chmod 644 /system/etc/security/cacerts/$HASH.0"
   adb reboot
   ```
4. Indirizza il Wi-Fi dell'emulatore sul tunnel: importa la config WireGuard
   (`kube-passkey-wg.conf`, accanto al programma) nell'app WireGuard
   dell'emulatore, oppure imposta il proxy dell'emulatore sul tuo computer. Poi
   installa l'APK del marchio (`adb install tuo-marchio.apk` da un mirror
   affidabile), aprila, accedi — la passkey compare sulla pagina di controllo.

### Opzione B — Telefono Android con root

Stessa idea su hardware reale: con **Magisk**, usa il modulo *"Move Certificates"*
/ cert di sistema per rendere la CA `kube-passkey` un certificato di sistema,
attiva il tunnel, apri l'app. La passkey compare sulla pagina di controllo.

> Su un telefono con root puoi anche leggere la passkey direttamente dallo
> storage dell'app (`/data/data/com.keyautomation.kubeuf.<marchio>`), poi
> `grep -rai -e blekey -e passkey .` — ma la via del tunnel è di solito più
> semplice.

---

## Inserire la passkey in Home Assistant

*Impostazioni → Dispositivi e servizi → Aggiungi integrazione →* **KUBE Gate** →
scegli il marchio → **Uso già l'app — inserisci la passkey** → inserisci il MAC
Bluetooth del cancello e la passkey. Fatto — Home Assistant ora controlla il
cancello in locale, in parallelo all'app.

### La forma colon-blob

Se un valore è tipo `114:117:101:…` (numeri separati da due punti), è la passkey
mascherata in XOR con il nome BLE del modulo. Incollala nel campo passkey mentre
il modulo è nel raggio Bluetooth e viene decodificata da sola (oppure usa
`decode_passkey(blob, ble_name)` di `kubegate`). `kube-passkey` la decodifica già
e mostra la passkey finale di 16 caratteri.

---

## Risoluzione problemi

- **Il tunnel non mostra handshake / l'app dice "nessuna connessione":** firewall —
  vedi la nota sopra. Consenti `kube-passkey` in entrata (UDP 51820) o disattiva
  brevemente il firewall.
- **Dopo aver aperto l'app non compare nulla:** esci e rientra completamente per
  forzare un login fresco; tieni il tunnel attivo.
- **Pagina di controllo non raggiungibile:** assicurati che la finestra
  `kube-passkey` sia ancora in esecuzione; apri `http://localhost:7337`.
