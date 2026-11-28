# Cancello KUBE per Home Assistant

[English](README.md) | [Deutsch](README.de.md) | **Italiano** | [Polski](README.pl.md)

Controlla il tuo cancello da Home Assistant — in locale via **Bluetooth**, con fallback **cloud** quando sei fuori casa. L'app del produttore continua a funzionare.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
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

- **Cover** — apri / chiudi, con stato in tempo reale (aperto, chiuso, in apertura, in chiusura). In Apple HomeKit compare come un singolo accessorio Porta garage.
- **Luce** — luce di cortesia come luce commutabile con stato acceso/spento reale.
- **Pulsante** — pedonale (una anta).
- **Sensori** — stato dettagliato del cancello (ad es. *Opening*, *Closed*, *Photocell activated*), più diagnostica: tipo di connessione, segnale Bluetooth, cicli totali e cicli alla manutenzione.
- **Polling regolabile** — scegli ogni quanto leggere lo stato via Bluetooth, oppure disattiva la lettura periodica.
- **Prima il locale, poi il cloud** — i comandi passano via Bluetooth quando il cancello è a portata (veloce) e ripiegano sul relay cloud quando non lo è.
- **Configurazione semplice** — accedi con l'account del tuo marchio per importare i cancelli automaticamente, oppure inserisci MAC e passkey a mano.

## Installazione

1. In Home Assistant apri **HACS**, cerca **KUBE Gate** → **Scarica**. Il pulsante "Apri in HACS" qui sopra ti porta direttamente lì.
2. **Riavvia Home Assistant** (*Impostazioni → Sistema → Riavvia*).

<details><summary>Non lo trovi in HACS?</summary>

Se non è ancora elencato nel tuo HACS, aggiungilo come repository personalizzato: **⋮ (in alto a destra) → Repository personalizzati**, Repository `https://github.com/frane/ha-kube`, Tipo **Integration** → **Aggiungi**, poi continua dal passo 1.

Senza HACS: copia la cartella `custom_components/kube` nella cartella `custom_components` della tua configurazione di Home Assistant e riavvia.
</details>

> **Prerequisito:** il cancello deve essere già configurato e associato nell'app del produttore (AVO / Easy / Key Automation / Levada). Questa integrazione usa la passkey esistente del cancello — non esegue l'associazione o il provisioning da zero.

## Aggiungere il cancello

*Impostazioni → Dispositivi e servizi → Aggiungi integrazione →* **KUBE Gate**, poi scegli un metodo:

### Accesso (consigliato)

Scegli il **marchio** e accedi con lo stesso account che usi nell'app:

- **E-mail / password** — inserite direttamente.
- **Google / Apple** — qui non c'è una password, quindi c'è un breve passaggio una tantum sul tuo computer. Segui la breve **[guida passo-passo](docs/sign-in-google-apple.md)** — dopodiché funziona senza interazione.

I tuoi cancelli, con passkey e chiavi, vengono importati automaticamente. Se hai più cancelli, scegli quale aggiungere.

### Manuale

Inserisci il **MAC Bluetooth** del cancello e la sua **passkey** (un numero di 16 cifre). Questo abilita solo il controllo locale via Bluetooth.

## Entità

| Entità | Tipo | Cosa fa |
|---|---|---|
| Cancello | Cover (cancello) | Apri / chiudi; aperto, chiuso, in apertura, in chiusura |
| Luce | Luce | Luce di cortesia, stato acceso/spento |
| Pedonale | Pulsante | Apre una anta / parziale |
| Stato cancello | Sensore | Testo di stato dettagliato della centrale (valori grezzi come attributi) |
| Intervallo di lettura stato | Numero (configurazione) | Secondi tra le letture dello stato; `0` = solo dopo un comando |
| Connessione | Sensore (diagnostica) | `bluetooth` / `cloud` / `unavailable`; gli attributi mostrano la versione della libreria e se l'autenticazione Bluetooth è riuscita |
| Intensità del segnale | Sensore (diagnostica) | RSSI Bluetooth del cancello |
| Cicli totali | Sensore (diagnostica) | Contatore cicli della centrale |
| Cicli alla manutenzione | Sensore (diagnostica) | Cicli rimanenti all'intervallo di manutenzione |

L'intervallo di lettura si può cambiare anche nelle opzioni dell'integrazione (*Impostazioni → Dispositivi e servizi → KUBE Gate → Configura*).

Dalla pagina del dispositivo si può scaricare un file di diagnostica (*Scarica diagnostica*) con le credenziali oscurate.

## Come funziona

Ogni comando è un piccolo frame cifrato. Via **Bluetooth** l'integrazione esegue l'handshake KUBE (chiave derivata via AES per ogni connessione) e scrive il comando in locale. Quando il cancello è fuori portata Bluetooth e hai effettuato l'accesso, il comando viene invece cifrato con la chiave pubblica del cancello, firmato con la chiave della tua installazione e scritto nel relay cloud del cancello — esattamente ciò che fa l'app ufficiale da remoto.

Lo stato (stato del cancello, luce, contatori dei cicli) è letto dalla centrale via Bluetooth: subito dopo ogni comando e poi all'intervallo di lettura impostato. Le modifiche fatte con il telecomando o con l'app del produttore compaiono alla lettura successiva. Per lo stato il cancello deve essere a portata Bluetooth — il ripiego cloud invia i comandi ma non riporta lo stato.
## Crediti

Basato su [kubegate](https://github.com/frane/kubegate). Non affiliato a Key Automation né ai marchi elencati; i marchi appartengono ai rispettivi proprietari.

## Licenza

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation e Levada sono marchi dei rispettivi proprietari. Questo progetto è un'integrazione indipendente e non ufficiale, non affiliata né approvata o supportata da nessuno di essi.*
