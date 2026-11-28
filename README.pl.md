# Brama KUBE dla Home Assistant

[English](README.md) | [Deutsch](README.de.md) | [Italiano](README.it.md) | **Polski**

Steruj bramą z Home Assistant — lokalnie przez **Bluetooth**, z awaryjnym trybem **chmury**, gdy jesteś poza domem. Aplikacja producenta działa dalej.

[![HACS](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://hacs.xyz/)
[![Otwórz w HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=frane&repository=ha-kube&category=integration)

Kod protokołu znajduje się w bibliotece [kubegate](https://github.com/frane/kubegate). Home Assistant instaluje ją automatycznie.

## Obsługiwane bramy

Te napędy bram korzystają z tego samego modułu Wi-Fi/BLE **Key Automation KUBE**, sprzedawanego pod różnymi markami. Większość użytkowników nie wie, że pod ich aplikacją kryje się urządzenie KUBE — jeśli Twoja aplikacja to jedna z poniższych, ta integracja jest dla Ciebie:

| Marka | Aplikacja |
|---|---|
| **AVO** | AVO |
| **Easy** | Easy |
| **Key Automation** | Key Automation / KUBE |
| **Levada** | Levada |

Jeśli Twoja centrala zgłasza się przez Bluetooth jako `KUBE…` (np. `KUBEAUW`), trafiłeś we właściwe miejsce.

## Funkcje

- **Roleta (Cover)** — otwórz / zamknij, z bieżącym stanem (otwarta, zamknięta, otwieranie, zamykanie). W Apple HomeKit pojawia się jako pojedyncze urządzenie Brama garażowa.
- **Światło** — światło jako przełączana encja z rzeczywistym stanem włączone/wyłączone.
- **Przycisk** — pieszy (jedno skrzydło).
- **Czujniki** — szczegółowy stan bramy (np. *Opening*, *Closed*, *Photocell activated*) oraz diagnostyka: rodzaj połączenia, sygnał Bluetooth, łączna liczba cykli i cykle do przeglądu.
- **Regulowane odpytywanie** — ustaw, jak często stan jest odczytywany przez Bluetooth, albo wyłącz okresowe odpytywanie.
- **Najpierw lokalnie, chmura awaryjnie** — polecenia idą przez Bluetooth, gdy brama jest w zasięgu (szybko), a poza zasięgiem przez przekaźnik w chmurze.
- **Proste dodawanie** — zaloguj się kontem swojej marki, aby zaimportować bramy automatycznie, albo wpisz MAC i passkey ręcznie.

## Instalacja

1. W Home Assistant otwórz **HACS**, wyszukaj **KUBE Gate** → **Pobierz**. Przycisk „Otwórz w HACS” powyżej prowadzi prosto tam.
2. **Uruchom ponownie Home Assistant** (*Ustawienia → System → Uruchom ponownie*).

<details><summary>Nie ma w HACS?</summary>

Jeśli nie ma go jeszcze na liście w Twoim HACS, dodaj je jako repozytorium niestandardowe: **⋮ (prawy górny róg) → Niestandardowe repozytoria**, Repozytorium `https://github.com/frane/ha-kube`, Typ **Integration** → **Dodaj**, następnie przejdź do kroku 1.

Bez HACS: skopiuj folder `custom_components/kube` do folderu `custom_components` w konfiguracji Home Assistant i uruchom ponownie.
</details>

> **Wymaganie:** brama musi być już skonfigurowana i sparowana w aplikacji producenta (AVO / Easy / Key Automation / Levada). Ta integracja korzysta z istniejącego passkey bramy — nie paruje ani nie provisionuje bramy od zera.

## Dodawanie bramy

*Ustawienia → Urządzenia i usługi → Dodaj integrację →* **KUBE Gate**, następnie wybierz metodę:

### Logowanie (zalecane)

Wybierz **markę** i zaloguj się tym samym kontem, którego używasz w aplikacji:

- **E-mail / hasło** — wpisywane bezpośrednio.
- **Google / Apple** — tutaj nie ma hasła, więc jest jeden krótki, jednorazowy krok na Twoim komputerze. Wykonaj krótki **[przewodnik krok po kroku](docs/sign-in-google-apple.md)** — potem działa bez interakcji.

Twoje bramy wraz z passkey i kluczami są importowane automatycznie. Przy wielu bramach wybierasz, którą dodać.

### Ręcznie

Wpisz **adres MAC Bluetooth** bramy oraz jej **passkey** (16-cyfrowa liczba). To włącza tylko lokalne sterowanie przez Bluetooth.

## Encje

| Encja | Typ | Działanie |
|---|---|---|
| Brama | Cover (brama) | Otwórz / zamknij; otwarta, zamknięta, otwieranie, zamykanie |
| Światło | Światło | Światło, stan włączone/wyłączone |
| Pieszy | Przycisk | Otwiera jedno skrzydło / częściowo |
| Stan bramy | Czujnik | Szczegółowy tekst stanu z centrali (wartości surowe jako atrybuty) |
| Interwał odczytu stanu | Liczba (konfiguracja) | Sekundy między odczytami stanu; `0` = tylko po poleceniu |
| Połączenie | Czujnik (diagnostyka) | `bluetooth` / `cloud` / `unavailable`; atrybuty pokazują wersję biblioteki i to, czy uwierzytelnienie Bluetooth się powiodło |
| Siła sygnału | Czujnik (diagnostyka) | RSSI Bluetooth bramy |
| Łączna liczba cykli | Czujnik (diagnostyka) | Licznik cykli centrali |
| Cykle do przeglądu | Czujnik (diagnostyka) | Cykle pozostałe do przeglądu |

Interwał odczytu można też zmienić w opcjach integracji (*Ustawienia → Urządzenia i usługi → KUBE Gate → Konfiguruj*).

Na stronie urządzenia można pobrać plik diagnostyczny (*Pobierz diagnostykę*) z zamaskowanymi danymi dostępowymi.

## Jak to działa

Każde polecenie to mały zaszyfrowany ramek. Przez **Bluetooth** integracja wykonuje handshake KUBE (klucz wyprowadzony przez AES dla każdego połączenia) i zapisuje polecenie lokalnie. Gdy brama jest poza zasięgiem Bluetooth, a Ty jesteś zalogowany, polecenie jest szyfrowane kluczem publicznym bramy, podpisywane kluczem Twojej instalacji i zapisywane w przekaźniku chmurowym bramy — dokładnie tak, jak robi to oficjalna aplikacja zdalnie.

Stan (stan bramy, światło, liczniki cykli) jest odczytywany z centrali przez Bluetooth: zaraz po każdym poleceniu, a potem w ustawionym interwale. Zmiany wykonane pilotem lub aplikacją producenta pojawiają się przy następnym odczycie. Do odczytu stanu brama musi być w zasięgu Bluetooth — awaryjna chmura wysyła polecenia, ale nie zwraca stanu.
## Podziękowania

Zbudowane na [kubegate](https://github.com/frane/kubegate). Niepowiązane z Key Automation ani żadną z wymienionych marek; znaki towarowe należą do ich właścicieli.

## Licencja

[Apache-2.0](LICENSE).

---

*KUBE, AVO, Easy, Key Automation i Levada są znakami towarowymi odpowiednich właścicieli. Ten projekt to niezależna, nieoficjalna integracja, niepowiązana z nimi ani przez nie wspierana lub promowana.*
