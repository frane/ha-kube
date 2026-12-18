# KUBE Gate dla Home Assistant

[English](README.md) | [Deutsch](README.de.md) | [Italiano](README.it.md) | **Polski**

Steruj bramą z Home Assistant — w pełni **lokalnie przez Bluetooth**. Bez aplikacji producenta, bez konta, bez chmury.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
[![Otwórz to repozytorium w HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

Kod protokołu znajduje się w bibliotece [kubegate](https://github.com/frane/kubegate). Home Assistant instaluje ją automatycznie.

## Dlaczego lokalnie, a nie w chmurze

Wcześniej dało się korzystać z chmury producenta. Już nie — i to celowo:

- **Key Automation wzmocniło backend.** Aplikacje marek wymuszają teraz Firebase App Check (z atestacją sprzętową), a stare punkty końcowe konta/odkrywania zostały zablokowane lub wyłączone, więc proste odczyty z chmury już nie działają.
- **Chmura i tak była zawodna** — wolna, ociężała, z częstymi zrywami połączenia. Nic, na czym można polegać przy otwieraniu bramy.

Dlatego ta integracja jest **wyłącznie lokalna, przez Bluetooth**. Dwa sposoby konfiguracji: **kod z karty** (lokalne przejęcie) albo twój **istniejący passkey** (równolegle z oficjalną aplikacją). Oba opisane niżej.

## Obsługiwane bramy

Te napędy bram używają tego samego modułu Bluetooth **Key Automation KUBE**, sprzedawanego pod różnymi markami. Większość właścicieli nie wie, że pod spodem jest urządzenie KUBE — jeśli twoja aplikacja to jedna z tych, integracja jest dla ciebie:

| Marka | Aplikacja |
|---|---|
| **AVO** | AVO |
| **Easy** | Kube Easy |
| **Key Automation** | Kube Smart / Key Automation |
| **Levada** | Levada |

Jeśli twoja centrala zgłasza się przez Bluetooth jako `KUBE…` (np. `KUBEAUW`), trafiłeś we właściwe miejsce.

## Funkcje

- **Cover** — otwórz/zamknij, ze stanem na żywo (otwarta, zamknięta, otwieranie, zamykanie). Mostkowana do Apple HomeKit jako pojedyncze urządzenie Brama Garażowa.
- **Światło** — światło dziedzińca jako przełączane światło z realnym stanem wł/wył.
- **Przyciski** — pieszy (jedno skrzydło) i toggle (jedno naciśnięcie otwiera/zamyka).
- **Czujniki** — szczegółowy stan bramy (np. *Otwieranie*, *Zamknięta*, *Fotokomórka aktywna*), plus diagnostyka: połączenie, sygnał Bluetooth, łączne cykle i cykle do przeglądu.
- **Regulowane odpytywanie** — jak często odczytywać stan przez Bluetooth, albo wyłączyć okresowe odpytywanie.
- **W pełni lokalnie** — każda komenda i odczyt stanu idzie przez Bluetooth; bez konta, bez internetu. Jeśli brama jest daleko od Home Assistant, [proxy Bluetooth ESP32](https://esphome.io/projects/?type=bluetooth) w pobliżu zwiększa zasięg.

## Instalacja

1. W Home Assistant otwórz **HACS**, wyszukaj **KUBE Gate** → **Download**. Przycisk „Otwórz w HACS" powyżej prowadzi prosto tam.
2. **Zrestartuj Home Assistant** (*Ustawienia → System → Uruchom ponownie*).

<details><summary>Nie ma w HACS?</summary>

Jeśli jeszcze nie jest na liście, dodaj jako repozytorium niestandardowe: **⋮ (prawy górny róg) → Niestandardowe repozytoria**, Repozytorium `https://github.com/frane/ha-kube`, Typ **Integration** → **Dodaj**, potem kontynuuj od kroku 1.

Bez HACS: skopiuj folder `custom_components/kube` do folderu `custom_components` w konfiguracji Home Assistant i zrestartuj.
</details>

## Dodawanie bramy

*Ustawienia → Urządzenia i usługi → Dodaj integrację →* **KUBE Gate**. Moduły w zasięgu Bluetooth są wykrywane automatycznie. Wybierz **markę**, potem jedną z dwóch metod:

### Z kodem z karty (zalecane)

Wpisz **MAC Bluetooth** modułu (wypełniony przy wykryciu) i **kod** wydrukowany na karcie dołączonej do modułu. Home Assistant paruje się lokalnie przez Bluetooth i ustawia własny klucz — bez aplikacji, konta ani internetu.

To **przejęcie**, dokładnie jak pierwsze parowanie aplikacji: zastępuje obecne parowanie aplikacji i wszystkie udostępnione dostępy. Twoje piloty radiowe działają dalej (są w centrali, nie w module KUBE). Jest odwracalne — ponowne wpisanie kodu w oficjalnej aplikacji paruje ją z powrotem. **Zachowaj kartę z kodem** — służy też do odzyskania konta, jeśli zapomnisz e-maila. Trzymaj moduł zasilany i w zasięgu Bluetooth (proxy Bluetooth pomaga przy dużej odległości).

### Z istniejącym passkey (dalsze używanie aplikacji)

Wybierz to, aby uruchomić Home Assistant **równolegle** z oficjalną aplikacją, nie zmieniając nic w module. Wpisz **MAC Bluetooth** i istniejący **passkey** bramy. Aplikacja nigdy nie pokazuje passkey, trzeba go więc raz odczytać.

Najprościej za pomocą małego narzędzia [`kube-passkey`](https://github.com/frane/kube-tools): pobierz je, uruchom, zeskanuj QR w WireGuard, otwórz aplikację — wypisze passkey. Działa na **iPhone bez jailbreaka**; Android wymaga urządzenia z rootem lub emulatora.

**→ [Instrukcja krok po kroku (iPhone / Android)](docs/extract-passkey.pl.md)**

## Encje

| Encja | Typ | Co robi |
|---|---|---|
| Brama | Cover (brama) | Otwórz/zamknij; otwarta, zamknięta, otwieranie, zamykanie |
| Światło | Light | Światło dziedzińca, stan wł/wył |
| Pieszy | Button | Otwiera jedno skrzydło / częściowo |
| Toggle | Button | Jedno naciśnięcie otwiera lub zamyka (bramy jednokomendowe) |
| Stan bramy | Sensor | Szczegółowy tekst stanu z centrali (surowe wartości jako atrybuty) |
| Interwał odpytywania | Number (konfiguracja) | Sekundy między odczytami stanu; `0` = tylko po komendzie |
| Połączenie | Sensor (diagnostyka) | `bluetooth` / `unavailable`; atrybuty pokazują wersję biblioteki i czy uwierzytelnienie Bluetooth się powiodło |
| Siła sygnału | Sensor (diagnostyka) | RSSI Bluetooth bramy |
| Łączne cykle | Sensor (diagnostyka) | Licznik cykli centrali |
| Cykle do przeglądu | Sensor (diagnostyka) | Pozostałe cykle do interwału serwisowego |

Interwał odpytywania można też zmienić w opcjach integracji (*Ustawienia → Urządzenia i usługi → KUBE Gate → Konfiguruj*).

Zredagowany plik diagnostyczny można pobrać ze strony urządzenia (*Pobierz diagnostykę*).

## Jak to działa

Każda komenda to mała zaszyfrowana ramka zapisywana przez **Bluetooth** po handshake'u KUBE (klucz na połączenie wyprowadzony przez AES). Konfiguracja z kartą zapisuje kod jako master key modułu, a potem ustawia własny passkey Home Assistant; od tego momentu każda komenda i odczyt stanu są lokalne.

Stan (stan bramy, światło, liczniki cykli) jest odczytywany z centrali przez Bluetooth zaraz po każdej komendzie, a potem w ustawionym interwale. Zmiany pilotem lub aplikacją producenta pojawiają się przy następnym odpytaniu. Jeśli brama jest poza zasięgiem Bluetooth, umieść w pobliżu proxy Bluetooth ESP32 — Home Assistant użyje go automatycznie jako mostka radiowego.

## Podziękowania

Oparte na [kubegate](https://github.com/frane/kubegate). Niezwiązane z Key Automation ani żadną z wymienionych marek; znaki towarowe należą do ich właścicieli.

## Licencja

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation i Levada są znakami towarowymi odpowiednich właścicieli. Ten projekt to niezależna, nieoficjalna integracja, niezwiązana z żadnym z nich.*
