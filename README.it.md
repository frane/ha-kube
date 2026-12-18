# KUBE Gate per Home Assistant

[English](README.md) | [Deutsch](README.de.md) | **Italiano** | [Polski](README.pl.md)

Controlla il tuo cancello da Home Assistant — completamente **locale via Bluetooth**. Nessuna app del produttore, nessun account, nessun cloud.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
[![Apri questo repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

Il codice del protocollo è nella libreria [kubegate](https://github.com/frane/kubegate). Home Assistant la installa automaticamente.

## Perché locale, non cloud

Prima si poteva usare il cloud. Non più — e per scelta:

- **Key Automation ha irrigidito il backend.** Le app dei marchi ora impongono Firebase App Check (con attestazione hardware) e i vecchi endpoint di account/discovery sono stati bloccati o spenti, quindi le semplici letture cloud di prima non funzionano più.
- **Il cloud era comunque inaffidabile** — lento, pigro, con frequenti cadute di connessione. Non qualcosa su cui contare per aprire un cancello.

Perciò questa integrazione è **solo locale via Bluetooth**. Due modi per configurarla: il **codice segreto della tessera** (un take-over locale) oppure la tua **passkey esistente** (in parallelo all'app ufficiale). Entrambi spiegati sotto.

## Cancelli supportati

Questi automatismi usano tutti lo stesso modulo Bluetooth **Key Automation KUBE**, venduto con marchi diversi. La maggior parte dei proprietari non sa che sotto c'è un dispositivo KUBE — se la tua app è una di queste, l'integrazione fa per te:

| Marchio | App |
|---|---|
| **AVO** | AVO |
| **Easy** | Kube Easy |
| **Key Automation** | Kube Smart / Key Automation |
| **Levada** | Levada |

Se la tua centrale si presenta come `KUBE…` via Bluetooth (es. `KUBEAUW`), sei nel posto giusto.

## Funzioni

- **Cover** — apri/chiudi, con stato live (aperto, chiuso, in apertura, in chiusura). Esposto ad Apple HomeKit come singolo accessorio Porta Garage.
- **Luce** — luce di cortesia come luce commutabile con stato on/off reale.
- **Pulsanti** — pedonale (una anta) e toggle (una pressione apre/chiude).
- **Sensori** — stato dettagliato del cancello (es. *In apertura*, *Chiuso*, *Fotocellula attiva*), più diagnostica: connessione, segnale Bluetooth, cicli totali e cicli alla manutenzione.
- **Polling regolabile** — con quale frequenza leggere lo stato via Bluetooth, o disattivare il polling periodico.
- **Completamente locale** — ogni comando e lettura di stato passa via Bluetooth; nessun account, nessuna internet. Se il cancello è lontano da Home Assistant, un [proxy Bluetooth ESP32](https://esphome.io/projects/?type=bluetooth) vicino estende la portata.

## Installazione

1. In Home Assistant apri **HACS**, cerca **KUBE Gate** → **Download**. Il pulsante "Apri in HACS" qui sopra ti porta direttamente lì.
2. **Riavvia Home Assistant** (*Impostazioni → Sistema → Riavvia*).

<details><summary>Non lo trovi in HACS?</summary>

Se non è ancora elencato, aggiungilo come repository personalizzato: **⋮ (in alto a destra) → Repository personalizzati**, Repository `https://github.com/frane/ha-kube`, Tipo **Integration** → **Aggiungi**, poi prosegui dal passo 1.

Senza HACS: copia la cartella `custom_components/kube` nella cartella `custom_components` della tua configurazione Home Assistant e riavvia.
</details>

## Aggiungere il cancello

*Impostazioni → Dispositivi e servizi → Aggiungi integrazione →* **KUBE Gate**. I moduli nel raggio Bluetooth vengono rilevati automaticamente. Scegli il **marchio**, poi uno dei due metodi:

### Con il codice segreto della tessera (consigliato)

Inserisci il **MAC Bluetooth** del modulo (precompilato se rilevato) e il **codice segreto** stampato sulla tessera fornita con il modulo. Home Assistant si accoppia localmente via Bluetooth e imposta la propria chiave — senza app, account o internet.

È un **take-over**, esattamente come il primo accoppiamento dell'app: sostituisce l'accoppiamento attuale dell'app e ogni accesso condiviso. I tuoi radiocomandi continuano a funzionare (risiedono nella centrale, non nel modulo KUBE). È reversibile — reinserendo il codice nell'app ufficiale la si riaccoppia. **Conserva la tessera con il codice segreto** — serve anche al recupero dell'account se dimentichi l'email. Tieni il modulo alimentato e nel raggio Bluetooth (un proxy Bluetooth aiuta se il cancello è lontano).

### Con una passkey esistente (continuare a usare l'app)

Scegli questo per far girare Home Assistant **insieme** all'app ufficiale, senza cambiare nulla sul modulo. Inserisci il **MAC Bluetooth** e la **passkey** esistente del cancello. L'app non mostra mai la passkey, va quindi letta una volta.

Il modo più semplice è il piccolo strumento [`kube-passkey`](https://github.com/frane/kube-tools): scaricalo, avvialo, scansiona un QR con WireGuard, apri l'app — stampa la passkey. Funziona su **iPhone senza jailbreak**; Android richiede un dispositivo con root o un emulatore.

**→ [Guida passo-passo (iPhone / Android)](docs/extract-passkey.it.md)**

## Entità

| Entità | Tipo | Cosa fa |
|---|---|---|
| Cancello | Cover (cancello) | Apri/chiudi; aperto, chiuso, in apertura, in chiusura |
| Luce | Light | Luce di cortesia, stato on/off |
| Pedonale | Button | Apre una anta / parziale |
| Toggle | Button | Una pressione apre o chiude (cancelli a comando singolo) |
| Stato cancello | Sensor | Testo di stato dettagliato della centrale (valori grezzi come attributi) |
| Intervallo di polling | Number (configurazione) | Secondi tra le letture di stato; `0` = solo dopo un comando |
| Connessione | Sensor (diagnostica) | `bluetooth` / `unavailable`; attributi mostrano versione libreria e se l'autenticazione Bluetooth è riuscita |
| Intensità segnale | Sensor (diagnostica) | RSSI Bluetooth del cancello |
| Cicli totali | Sensor (diagnostica) | Contatore cicli della centrale |
| Cicli alla manutenzione | Sensor (diagnostica) | Cicli rimanenti all'intervallo di servizio |

L'intervallo di polling si può cambiare anche nelle opzioni dell'integrazione (*Impostazioni → Dispositivi e servizi → KUBE Gate → Configura*).

Un file di diagnostica con dati oscurati è scaricabile dalla pagina del dispositivo (*Scarica diagnostica*).

## Come funziona

Ogni comando è un piccolo frame cifrato scritto via **Bluetooth** dopo l'handshake KUBE (una chiave per-connessione derivata via AES). La configurazione con la tessera scrive il codice segreto come master key del modulo e poi imposta la passkey di Home Assistant; da lì ogni comando e lettura di stato è locale.

Lo stato (stato cancello, luce, contatori di ciclo) viene letto dalla centrale via Bluetooth subito dopo ogni comando e poi all'intervallo configurato. Le modifiche fatte con il radiocomando o l'app del produttore compaiono al polling successivo. Se il cancello è fuori dal raggio Bluetooth, metti un proxy Bluetooth ESP32 vicino — Home Assistant lo usa automaticamente come ponte radio.

## Crediti

Basato su [kubegate](https://github.com/frane/kubegate). Non affiliato con Key Automation né con alcun marchio elencato; i marchi appartengono ai rispettivi proprietari.

## Licenza

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation e Levada sono marchi dei rispettivi proprietari. Questo progetto è un'integrazione indipendente e non ufficiale, non affiliata né supportata da alcuno di essi.*
