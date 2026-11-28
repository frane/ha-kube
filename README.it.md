# Cancello KUBE per Home Assistant

[English](README.md) | [Deutsch](README.de.md) | **Italiano** | [Polski](README.pl.md)

Controlla il tuo cancello da Home Assistant — in locale via **Bluetooth**, con fallback **cloud** quando sei fuori casa. L'app del produttore continua a funzionare.

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz/)
[![Apri in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

Il codice del protocollo è nella libreria [kubegate](https://github.com/frane/kubegate). Home Assistant la installa automaticamente.

## Cancelli supportati

Queste automazioni per cancelli usano tutte lo stesso modulo Wi-Fi/BLE **Key Automation KUBE**, venduto con marchi diversi. La maggior parte degli utenti non sa che sotto l'app c'è un dispositivo KUBE — se la tua app è una di queste, questa integrazione fa per te:

| Marchio | App |
|---|---|
| **AVO** | AVO |
| **Easy** | Easy |
| **Key Automation** | Key Automation / KUBE |
| **Levada** | Levada |

Se la tua centrale si presenta come `KUBE…` via Bluetooth (es. `KUBEAUW`), sei nel posto giusto.

## Funzioni

- **Cover** — apri / chiudi, con stato aperto/chiuso in tempo reale. In Apple HomeKit compare come un singolo accessorio Porta garage.
- **Pulsanti** — pedonale (una anta) e luce di cortesia.
- **Sensore** — stato del cancello.
- **Prima il locale, poi il cloud** — i comandi passano via Bluetooth quando il cancello è a portata (veloce) e ripiegano sul relay cloud quando non lo è.
- **Configurazione semplice** — accedi con l'account del tuo marchio per importare i cancelli automaticamente, oppure inserisci MAC e passkey a mano.

## Installazione

1. In Home Assistant apri **HACS**, cerca **KUBE Gate** → **Scarica**. Il pulsante "Apri in HACS" qui sopra ti porta direttamente lì.
2. **Riavvia Home Assistant** (*Impostazioni → Sistema → Riavvia*).

<details><summary>Non lo trovi in HACS?</summary>

Le versioni più vecchie di HACS lo riconoscono solo come repository personalizzato: **⋮ (in alto a destra) → Repository personalizzati**, Repository `https://github.com/frane/ha-kube`, Tipo **Integration** → **Aggiungi**, poi continua dal passo 1.

Senza HACS: copia la cartella `custom_components/kube` nella cartella `custom_components` della tua configurazione di Home Assistant e riavvia.
</details>

> **Prerequisito:** il cancello deve essere già configurato e associato nell'app del produttore (AVO / Easy / Key Automation / Levada). Questa integrazione usa la passkey esistente del cancello — non esegue l'associazione o il provisioning da zero.

## Aggiungere il cancello

*Impostazioni → Dispositivi e servizi → Aggiungi integrazione →* **KUBE Gate**, poi scegli un metodo:

### Accesso (consigliato)

Scegli il **marchio** e accedi con lo stesso account che usi nell'app:

- **E-mail / password** — inserite direttamente.
- **Google / Apple** — qui non c'è una password. Usa l'**helper di login** incluso per ottenere un **refresh token** monouso: scarica [`login_helper.html`](login_helper.html), nella sua cartella esegui `python3 -m http.server 8765`, apri `http://localhost:8765/login_helper.html`, accedi e incolla l'**Email** + il **Refresh token** mostrati in Home Assistant. Dopodiché funziona senza interazione.

I tuoi cancelli, con passkey e chiavi, vengono importati automaticamente. Se hai più cancelli, scegli quale aggiungere.

### Manuale

Inserisci il **MAC Bluetooth** del cancello e la sua **passkey** (un numero di 16 cifre). Questo abilita solo il controllo locale via Bluetooth.

## Entità

| Entità | Tipo | Cosa fa |
|---|---|---|
| Cancello | Cover (garage) | Apri / chiudi, stato aperto/chiuso |
| Pedonale | Pulsante | Apre una anta / parziale |
| Luce | Pulsante | Luce di cortesia |
| Stato cancello | Sensore | `open` / `closed` (valori grezzi come attributi) |

## Come funziona

Ogni comando è un piccolo frame cifrato. Via **Bluetooth** l'integrazione esegue l'handshake KUBE (chiave derivata via AES per ogni connessione) e scrive il comando in locale. Quando il cancello è fuori portata Bluetooth e hai effettuato l'accesso, il comando viene invece cifrato con la chiave pubblica del cancello, firmato con la chiave della tua installazione e scritto nel relay cloud del cancello — esattamente ciò che fa l'app ufficiale da remoto.

Lo stato aperto/chiuso è letto dall'uscita in tempo reale del cancello (`cgrp.r6`). Il campo grezzo `cstate` è riportato come attributo, ma sul firmware attuale non è una posizione affidabile.

## Crediti

Basato su [kubegate](https://github.com/frane/kubegate). Non affiliato a Key Automation né ai marchi elencati; i marchi appartengono ai rispettivi proprietari.

## Licenza

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation e Levada sono marchi dei rispettivi proprietari. Questo progetto è un'integrazione indipendente e non ufficiale, non affiliata né approvata o supportata da nessuno di essi.*
