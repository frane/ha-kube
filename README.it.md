# KUBE Gate per Home Assistant

[English](README.md) | [Deutsch](README.de.md) | **Italiano** | [Polski](README.pl.md)

Controlla il tuo cancello da Home Assistant.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
[![Apri questo repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

Il codice del protocollo è nella libreria [kubegate](https://github.com/frane/kubegate); Home Assistant la installa per te.

## Cancelli supportati

Questi automatismi usano tutti lo stesso modulo Bluetooth **Key Automation KUBE**, venduto con alcuni marchi diversi. La maggior parte dei proprietari non sa nemmeno che sotto c'è un dispositivo KUBE — se la tua app è una di queste, sei nel posto giusto:

| Marchio | App |
|---|---|
| **AVO** | AVO |
| **Easy** | Kube Easy |
| **Key Automation** | Kube Smart / Key Automation |
| **Levada** | Levada |

Se la tua centrale si presenta come `KUBE…` via Bluetooth (es. `KUBEAUW`, `KUBELU`), sei nel posto giusto.

## Funzioni

- **Cover** — apri e chiudi, con stato live (in apertura, aperto, in chiusura, chiuso). Esposto ad Apple HomeKit come singolo accessorio Porta Garage.
- **Luce** — la luce di cortesia come normale luce commutabile, con stato on/off reale.
- **Pulsanti** — pedonale (una anta) e un toggle (una pressione apre o chiude).
- **Sensori** — lo stato dettagliato del cancello (*In apertura*, *Chiuso*, *Fotocellula attiva* …), più diagnostica: connessione, segnale Bluetooth, cicli totali e cicli alla prossima manutenzione.
- **Polling regolabile** — con quale frequenza leggere lo stato via Bluetooth, o disattivare del tutto il polling periodico.

## Installazione

1. In Home Assistant apri **HACS**, cerca **KUBE Gate** → **Download**. Il pulsante "Apri in HACS" qui sopra ti porta direttamente lì.
2. **Riavvia Home Assistant** (*Impostazioni → Sistema → Riavvia*).

<details><summary>Non lo trovi in HACS?</summary>

Se non è ancora elencato, aggiungilo come repository personalizzato: **⋮ (in alto a destra) → Repository personalizzati**, Repository `https://github.com/frane/ha-kube`, Tipo **Integration** → **Aggiungi**, poi prosegui dal passo 1.

Senza HACS: copia la cartella `custom_components/kube` nella cartella `custom_components` della tua configurazione Home Assistant e riavvia.
</details>

## Aggiungere il cancello

*Impostazioni → Dispositivi e servizi → Aggiungi integrazione →* **KUBE Gate**. I moduli nel raggio Bluetooth vengono rilevati automaticamente. Scegli il **marchio**, poi uno dei due modi — è un aut-aut:

### Con il codice segreto della tessera (consigliato)

La via più semplice. Inserisci il **MAC Bluetooth** del modulo (precompilato se rilevato) e il **codice segreto** stampato sulla tessera fornita con il modulo. Home Assistant si accoppia con il modulo e imposta la propria chiave — senza app, senza account, niente a cui accedere.

È un **take-over**, esattamente come il primo accoppiamento dell'app: sostituisce l'accoppiamento attuale dell'app e ogni accesso condiviso. I tuoi radiocomandi continuano a funzionare — risiedono nella centrale, non nel modulo KUBE — ed è reversibile: reinserendo la tessera nell'app ufficiale, la si riaccoppia.

### Con una passkey esistente (continuare a usare l'app)

Scegli questo per far girare Home Assistant **insieme** all'app ufficiale, senza cambiare nulla sul modulo. Inserisci il **MAC Bluetooth** e la **passkey** esistente del cancello. Un po' più laborioso, perché l'app non mostra mai la passkey — va quindi letta una volta.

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
| Connessione | Sensor (diagnostica) | `bluetooth` / `unavailable`; attributi mostrano versione libreria e se l'autenticazione è riuscita |
| Intensità segnale | Sensor (diagnostica) | RSSI Bluetooth del cancello |
| Cicli totali | Sensor (diagnostica) | Contatore cicli della centrale |
| Cicli alla manutenzione | Sensor (diagnostica) | Cicli rimanenti all'intervallo di servizio |

L'intervallo di polling si può cambiare anche in seguito da *Impostazioni → Dispositivi e servizi → KUBE Gate → Configura*. Un file di diagnostica con dati oscurati è scaricabile dalla pagina del dispositivo (*Scarica diagnostica*).

## Come funziona

Ogni comando è un piccolo frame cifrato inviato al modulo via **Bluetooth** dopo l'handshake KUBE (una chiave per-connessione derivata via AES). La configurazione con la tessera scrive il codice segreto come master key del modulo e poi imposta la passkey di Home Assistant; da lì, comandi e letture di stato sono una conversazione diretta con il modulo.

Lo stato (stato cancello, luce, contatori di ciclo) viene letto subito dopo ogni comando e poi all'intervallo scelto, così le modifiche fatte con il radiocomando o l'app del produttore compaiono al polling successivo.

<details><summary>Perché niente cloud o login con account?</summary>

Le versioni precedenti potevano accedere con il tuo account del produttore e recuperare il cancello dal cloud. Ha smesso di funzionare quando il produttore ha chiuso il backend ai terzi — ma non è una vera perdita: il collegamento cloud era lento e instabile, e persino l'app ufficiale si appoggia al Bluetooth per il lavoro vero. Parlare direttamente con il modulo è semplicemente la via affidabile, ed è quella che prende questa integrazione.
</details>

## Crediti

Basato su [kubegate](https://github.com/frane/kubegate). Non affiliato con Key Automation né con alcun marchio elencato; i marchi appartengono ai rispettivi proprietari.

## Licenza

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation e Levada sono marchi dei rispettivi proprietari. Questo progetto è un'integrazione indipendente e non ufficiale, non affiliata né supportata da alcuno di essi.*
