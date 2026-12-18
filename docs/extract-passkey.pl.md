# Odczyt istniejącego passkey (tryb coexist)

Potrzebne **tylko**, jeśli chcesz używać oficjalnej aplikacji KUBE **i** Home
Assistant równolegle. Home Assistant używa wtedy **tego samego** passkey, który
aplikacja już ma — w module nic się nie zmienia, aplikacja zachowuje własność.

> **Nie potrzebujesz oficjalnej aplikacji?** Pomiń to i skonfiguruj za pomocą
> **kodu z karty** (zalecana droga, zobacz [README](../README.pl.md)). Paruje
> moduł lokalnie i nie wymaga żadnego z poniższych kroków. Uwaga: to
> **przejęcie** — aplikacja i chmura producenta tracą połączenie z modułem.
> Jeśli chcesz dalej używać aplikacji, użyj metody passkey/coexist opisanej tutaj.

## Dlaczego nie po prostu chmura?

Wcześniej passkey można było odczytać wprost z chmury producenta. To koniec:

- **Key Automation wzmocniło backend.** Aplikacje wymuszają teraz Firebase App
  Check (z atestacją sprzętową), a stare punkty końcowe konta/odkrywania zostały
  zablokowane lub wyłączone. Proste odczyty z chmury już nie działają.
- **Chmura i tak była zawodna** — wolna, ociężała, z częstymi zrywami połączenia.

Dlatego ten projekt rezygnuje z chmury. **Lokalnie to właściwa droga**, w jednym z
dwóch trybów:

| Tryb | Wymaga | Aplikacja dalej działa? | Jak |
|---|---|---|---|
| **Tylko lokalnie** | **kodu** z karty | Nie — to przejęcie | Wpisz kod w Home Assistant; paruje lokalnie przez Bluetooth |
| **Coexist** | twojego istniejącego **passkey** | Tak | Odczytaj passkey z aplikacji (ta instrukcja), wpisz w Home Assistant |

Passkey to 16-znakowa wartość, którą aplikacja zapisała przy pierwszym parowaniu.
Aplikacja nigdy jej nie pokazuje, trzeba ją więc odczytać.

---

## Łatwy sposób: narzędzie `kube-passkey`

[`kube-passkey`](https://github.com/frane/kube-tools) to mały, samodzielny
program (jeden plik, nic do instalowania). Na chwilę tworzy prywatny tunel
WireGuard między telefonem a komputerem, odczytuje logowanie aplikacji do chmury,
gdy ono zachodzi, i wypisuje twój passkey. Niczego nie zapisuje ani nie wysyła —
wszystko działa na twojej maszynie.

Ponieważ korzysta z autentycznego żądania aplikacji, działa dla **każdej marki**
(aplikacja dostarcza ważny token App Check; my czytamy tylko jej własną
odpowiedź).

### 1 · Pobierz i uruchom

**Jedna linijka (zalecane):**

- **macOS / Linux** — otwórz Terminal i wklej:
  ```
  curl -fsSL https://github.com/frane/kube-tools/releases/latest/download/install.sh | sh
  ```
- **Windows** — otwórz PowerShell i wklej:
  ```
  irm https://github.com/frane/kube-tools/releases/latest/download/install.ps1 | iex
  ```

Pobiera właściwą wersję dla twojego komputera i ją uruchamia.

**Albo pobierz ręcznie:** otwórz
[stronę wydań](https://github.com/frane/kube-tools/releases/latest), pobierz
plik dla swojego systemu (macOS / Windows / Linux) i uruchom. Nie jest jeszcze
podpisany, więc system może raz ostrzec:
- **macOS:** kliknij plik prawym przyciskiem → **Otwórz** → **Otwórz**.
- **Windows:** **Więcej informacji** → **Uruchom mimo to**.

Po uruchomieniu pokazuje kod QR i otwiera stronę sterowania w przeglądarce pod
`http://localhost:7337`. Zostaw okno uruchomione.

> **Zapora:** telefon łączy się **przychodząco** z komputerem (WireGuard, UDP
> 51820). Lokalna zapora może to blokować. Jeśli tunel na telefonie nie pokazuje
> handshake'u, zezwól `kube-passkey` w zaporze (macOS i Windows zwykle pokazują
> monit — **Zezwól**), albo na chwilę wyłącz zaporę.

### 2 · Podłącz telefon (iPhone / iPad — bez jailbreaka)

1. Zainstaluj darmową aplikację **WireGuard** z
   [App Store](https://apps.apple.com/app/wireguard/id1441195209).
2. WireGuard → **＋** → **Utwórz z kodu QR** → zeskanuj kod QR pokazany przez
   `kube-passkey` (w terminalu lub na stronie sterowania).
3. Nadaj tunelowi dowolną **nazwę** (np. `kube`) i zapisz. Zezwól na konfigurację
   VPN, gdy iOS zapyta.
4. **Włącz** tunel (przełącznik obok).
5. Na telefonie otwórz **`http://10.13.13.1`** w Safari i dotknij **Pobierz
   certyfikat** → zezwól na pobranie profilu.
6. **Ustawienia → Ogólne → VPN i zarządzanie urządzeniem** → dotknij profil
   **kube-passkey** → **Zainstaluj** (wpisz kod).
7. **Ustawienia → Ogólne → To urządzenie → Ustawienia zaufania certyfikatów** →
   włącz **kube-passkey CA**.
8. Otwórz swoją aplikację KUBE (**AVO / Kube Easy / Kube Smart / Levada**). Zwykle
   wystarczy ją uruchomić; jeśli nic się nie pojawi, wyloguj się i zaloguj
   ponownie.

W kilka sekund passkey pojawia się **duży na stronie sterowania**
(`http://localhost:7337`) i w terminalu — z przyciskiem **kopiuj**.

### 3 · Po zakończeniu

**Wyłącz** tunel WireGuard i usuń profil `kube-passkey`
(**Ustawienia → Ogólne → VPN i zarządzanie urządzeniem**). Żadne z nich nie jest
już potrzebne.

---

## Android

**Zwykły (bez roota) Android nie działa.** Od Androida 7 aplikacje ignorują
certyfikaty zainstalowane przez użytkownika, więc certyfikat tunelu nigdy nie jest
zaufany i nic nie da się odczytać. Certyfikat musi być zainstalowany jako
certyfikat **systemowy**, czyli jedno z:

### Wariant A — Emulator Androida (bez roota fizycznego)

1. Zainstaluj **Android Studio**. W **Device Manager → Create device** wybierz
   telefon i obraz systemu **Google APIs** (ten wariant jest rootowalny *i* ma
   usługi Play do logowania; obrazy „Google Play" **nie** są rootowalne, czyste
   AOSP nie ma usług Play).
2. Uruchom emulator, potem w terminalu:
   ```
   adb root                     # musi wypisać "restarting adbd as root"
   adb remount                  # zrób /system zapisywalnym
   ```
3. Uruchom `kube-passkey`, pobierz jego certyfikat CA (pobierz z
   `http://localhost:7337/ca`, zapisuje się jako `kube-passkey.cer`), przekonwertuj
   i zainstaluj jako cert **systemowy**:
   ```
   # Android chce PEM o nazwie <subject_hash>.0 w /system/etc/security/cacerts
   openssl x509 -inform DER -in kube-passkey.cer -out kube.pem 2>/dev/null || cp kube-passkey.cer kube.pem
   HASH=$(openssl x509 -inform PEM -subject_hash_old -in kube.pem | head -1)
   adb push kube.pem /sdcard/$HASH.0
   adb shell su -c "mv /sdcard/$HASH.0 /system/etc/security/cacerts/ && chmod 644 /system/etc/security/cacerts/$HASH.0"
   adb reboot
   ```
4. Skieruj Wi-Fi emulatora na tunel: zaimportuj konfigurację WireGuard
   (`kube-passkey-wg.conf`, obok programu) do aplikacji WireGuard w emulatorze,
   albo ustaw proxy emulatora na swój komputer. Potem zainstaluj APK marki
   (`adb install twoja-marka.apk` z wiarygodnego źródła), otwórz, zaloguj się —
   passkey pojawi się na stronie sterowania.

### Wariant B — Telefon Android z rootem

Ta sama idea na prawdziwym sprzęcie: z **Magisk** użyj modułu *„Move
Certificates"* / cert systemowy, aby uczynić CA `kube-passkey` certyfikatem
systemowym, włącz tunel, otwórz aplikację. Passkey pojawi się na stronie
sterowania.

> Na telefonie z rootem możesz też odczytać passkey wprost z pamięci aplikacji
> (`/data/data/com.keyautomation.kubeuf.<marka>`), potem
> `grep -rai -e blekey -e passkey .` — ale droga przez tunel jest zwykle
> prostsza.

---

## Wpisanie passkey do Home Assistant

*Ustawienia → Urządzenia i usługi → Dodaj integrację →* **KUBE Gate** → wybierz
markę → **Już używam aplikacji — wpisz passkey** → wpisz MAC Bluetooth bramy i
passkey. Gotowe — Home Assistant steruje teraz bramą lokalnie, równolegle z
aplikacją.

### Postać colon-blob

Jeśli wartość wygląda jak `114:117:101:…` (liczby rozdzielone dwukropkami), to
passkey zamaskowany XOR-em z nazwą BLE modułu. Wklej go w pole passkey, gdy moduł
jest w zasięgu Bluetooth — zostanie zdekodowany automatycznie (albo użyj
`decode_passkey(blob, ble_name)` z `kubegate`). `kube-passkey` już to dekoduje i
pokazuje gotowy 16-znakowy passkey.

---

## Rozwiązywanie problemów

- **Tunel nie pokazuje handshake'u / aplikacja mówi „brak internetu":** zapora —
  zobacz uwagę powyżej. Zezwól `kube-passkey` przychodząco (UDP 51820) lub na
  chwilę wyłącz zaporę.
- **Po otwarciu aplikacji nic się nie pojawia:** wyloguj się i zaloguj całkowicie,
  aby wymusić świeże logowanie; zostaw tunel włączony.
- **Strona sterowania nieosiągalna:** upewnij się, że okno `kube-passkey` wciąż
  działa; otwórz `http://localhost:7337`.
