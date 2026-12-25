# Firmware update, backup and development workflow

Stand 24.12.2026. **Noch keine installierbare Custom-Firmware.** Das vorhandene
`firmware.bin` ist ein PMRA-A1-Flash-Dump, keine für PMRDA A1/B1 freigegebene
Update-Datei. Nicht auf Verdacht in den Mäher schreiben.

## 1. Vor dem Update: Geräteversion dokumentieren

- Typenschild: Modell und IAN, ggf. Produktionsdatum.
- Display: Einstellungen → Information; alle angezeigten Versionsnummern und
  Arbeits-/Fehlerprotokoll dokumentieren, soweit vorhanden.
- Keine Seriennummer, PIN, WLAN-Daten oder unbereinigten RAM-Dumps öffentlich
  ins Repository stellen.
- Für unser Projekt zuerst die aktuelle Version dokumentieren, bevor ein
  Herstellerupdate sie eventuell ersetzt. Ein Foto des Typenschildes reicht
  zunächst; das Öffnen des Gerätes ist dafür nicht erforderlich.

## 2. Offizielles Firmware-Update

Für den PMRDA 20-Li A1 beschreibt die Herstelleranleitung, S. 30 (DE),
folgenden Ablauf:

1. Mäher in sicheren Zustand bringen, nicht während des Mähens aktualisieren.
2. Klappe öffnen und Display mit der eigenen PIN entsperren.
3. Über OK ins Hauptmenü wechseln.
4. Einstellungen und anschließend Versionscheck auswählen.
5. Bei verfügbarer neuer Firmware erfolgt Download und Installation
   automatisch. Für zuverlässige Versorgung und die erforderliche Verbindung
   sorgen; den Updatevorgang nicht unterbrechen.
6. Nach Abschluss Versionsnummer und Funktion gemäß Betriebsanleitung prüfen.

Die genaue Menüführung und der Updateweg bei PMRDA B1 sind anhand der IAN
noch zu bestätigen. Eine WLAN-Verbindung bzw. die Hersteller-App kann für das
offizielle Verfahren erforderlich sein; eine beliebige BIN-Datei lässt sich
damit nicht nachweislich installieren.

Quelle: [Grizzly Tools, PMRDA 20-Li A1, IAN 356377_2007, Betriebsanleitung](https://grizzlytools.de/wp-content/uploads/2023/04/Grizzly-Tools-Werkzeuge-Gartengeraete-Reinigungsgeraete-BDA-Maehroboter-PMRDA_20-Li_A1.pdf), S. 30/66.

## 3. Entwicklungszugang und Backup — erst nach Identifikation

Das PMRA-A1-Reverse-Engineering spricht für einen GD32F303-basierten
Hauptcontroller (siehe upstream [Schaltplan](https://github.com/Nekraus/PARKSIDE_PMRA/blob/main/PMRA/GDF303.kicad_sch)).
Der PMRDA kann eine andere Hauptplatine, ein anderes Firmwarelayout und
separate Kommunikations- oder Motorcontroller haben.

Bei bestätigtem GD32 und zugänglicher SWD-Schnittstelle kommt ein
GD-Link-Programmer mit der GD-Link Utility Programmer Software in Betracht.
Ein kompatibler J-Link ist eine weitere Möglichkeit, nachdem der konkrete MCU
und dessen Support geprüft wurden. Ein USB-TTL-Adapter allein ist kein
SWD-Programmiergerät. Nichts bestellen oder anschließen, bevor die
Platinenvariante bekannt ist.

### Read-only Vorbereitung

- Akku entnehmen und Ladeversorgung trennen, bevor das Gehäuse geöffnet wird.
  ESD-Schutz und die Herstellervorgaben für Wartung beachten. Nur qualifizierte
  Personen sollten interne Elektronikarbeiten ausführen.
- Platinenaufdruck, MCU-Laserbeschriftung und mögliche Debug-Testpads
  dokumentieren. Belegung anhand des konkreten Schaltplans/Datenblatts und
  Messungen verifizieren (SWDIO, SWCLK, GND, Referenzspannung, ggf. NRST).
  Eine Steckverbinderform oder Kabelfarbe ist kein Beleg für die Belegung.
- Nur einen physisch gesicherten Entwicklungsaufbau ohne montierte Messer
  und ohne mögliche unbeabsichtigte Bewegung verwenden. Nicht am laufenden
  Mäher experimentieren. Keine Spannung über einen Programmieradapter
  ungeprüft einspeisen.
- Nach Identifikation des Controllers ausschließlich eine Read-only-Verbindung
  herstellen. Flash-Größe, Speicherlayout und Schutzstatus auslesen.
  Falls Lesen geschützt ist, abbrechen: keine Entsperrung, kein Mass Erase,
  keine Veränderung der Option Bytes.
- Den vorhandenen Flash zweimal in getrennte Dateien auslesen, inklusive
  dokumentierter Adressbereiche; separat die Konfiguration/Option Bytes
  sichern, soweit die Tools dies lesend unterstützen. Nicht unterstellen,
  dass der Main-Flash sämtliche Gerätekonfiguration enthält.
- Beide Dateien lokal mit SHA-256 vergleichen (Linux/macOS etwa
  `sha256sum stock-read-1.bin stock-read-2.bin`; Windows PowerShell:
  `Get-FileHash stock-read-1.bin -Algorithm SHA256` und entsprechend für
  die zweite Datei). Bei Abweichung die Ursache klären und nicht weitergehen.
  Originale unverändert und privat aufbewahren. Nur Hash und bereinigte
  technische Metadaten öffentlich dokumentieren.

Herstellerreferenzen: [GigaDevice GD-Link Utility Programmer](https://www.gd32mcu.com/en/download/7?kw=gd-link),
[GD-Link Programmer User Manual](https://www.tme.eu/Document/c52a4ed369b948cdcd5be06bd88d6771/GigaDevice%2BGD-Link%2BProgrammer.pdf).

## 4. Voraussetzungen für spätere Custom-Firmware

Noch nicht freigegeben, kein Flash-Rezept für den vorliegenden Dump:
- Exakter Zielcontroller, Hardwarelayout und Originalversion identifiziert;
  reproduzierbares, vollständiges Backup sowie geprüfter Wiederherstellungsweg.
- Identische Navigationsfunktionen in der Ziel-Firmware nachgewiesen.
- Bootloader, gültiges Updateformat, Adressbereiche, Integritätsprüfung und
  eventuelle Signaturbedingungen verstanden und unverändert eingehalten.
- Zunächst Simulation; anschließend validierter, bewegungsgesicherter Aufbau
  ohne Messer mit unabhängiger Abschaltmöglichkeit. Keine Schutzfunktion
  deaktivieren oder umgehen.
- Vollständige Regression von STOP, Anheben, Kippen, Drahtverlust,
  Begrenzung, Messermotor, Antriebsstrom/Blockierung, Watchdog,
  Kommunikationsverlust und Fehlerzuständen; Nachweis sicherer Eigenschaften
  auch beim Rückwärtsfahren.
- Erst nach diesen Nachweisen ist eine gerätespezifische Schreib- und
  Verifizierungsanleitung sinnvoll. Bis dahin bleibt der Serienzustand
  unverändert. Ein gültiger Hash oder erfolgreicher Flash allein belegt
  keine sichere Funktion.

Nächster Schritt: IAN und Firmwareanzeige; danach entscheiden, ob ein
Herstellerverfahren, ein lesender Debugzugang oder ein anderer dokumentierter
Serviceweg für genau dieses Gerät geeignet ist.

## 5. Alternative SWD-Adapter (ESP32 / Raspberry Pi Pico)

Ein vorhandenes Entwicklungsboard kann statt eines gekauften Debuggers als CMSIS-DAP-Probe dienen. Kandidaten (für diesen Mäher noch nicht getestet):

- ESP32-S2/S3, USB: [Espressif ESP USB Bridge](https://github.com/espressif/esp-usb-bridge), native USB-Schnittstelle, CMSIS-DAP über USB-Bulk.
- ESP32/ESP8266, WLAN: [wireless-esp8266-dap](https://github.com/windowsair/wireless-esp8266-dap); alternativ [cmsis_dap_tcp_esp32](https://github.com/bkuschak/cmsis_dap_tcp_esp32) für unterstützte ESP32-Varianten und einen passenden OpenOCD-TCP-Backend.
- Raspberry Pi Pico/Pico 2, USB: [offizielle debugprobe-Firmware](https://github.com/raspberrypi/debugprobe/releases), siehe [Dokumentation](https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html). Die UF2-Datei wird auf den Pico geladen, nicht auf den Mäher.

Ein USB-SWD-Adapter ist für erste Sicherungen zu bevorzugen. OpenOCD muss den tatsächlichen Zielcontroller und dessen Flash unterstützen; CMSIS-DAP allein garantiert das nicht. Die konkrete Zielplatinenbelegung, elektrische Pegel, Versorgung und Flash-Schutzstatus müssen vor einem lesenden Zugriff bestätigt werden. WLAN-Debugzugang weder dauerhaft im Mäher belassen noch öffentlich/netzweit zugänglich machen. Keine Fernprogrammierung während des Betriebs. Keine Schreib-/Löschvorgänge am Mäher in dieser Forschungsphase.

Ein ESP32 als zusätzliche Steuerung wäre ein anderes Projekt: zunächst nur passive Telemetrie auf einer bestätigten Schnittstelle. Eine externe Steuerung von Fahrmotoren oder Übernahme von Sicherheitsfunktionen setzt eine vollständig validierte Schnittstelle und Sicherheitsarchitektur voraus. Für die aktuelle Aufgabe ist eine unveränderte Originalsteuerung mit gezielter Analyse sinnvoller.

## 6. Confirmed target device — 2026-12-25

Aus dem Typenschild bestätigt: **PMRDA 20-Li B2, IAN 462731_2307**, Fertigung 09/2023, 20 V, 8,8 kg, Schnittbreite 220 mm, 3100 min⁻¹, IPX4. Seriennummer und Typenschildfoto werden bewusst nicht veröffentlicht.

[Passende deutsche Herstelleranleitung](https://www.lidl.de/assets/gcp5f5b3b88ef7b4e79ae71bb5e3644ee60.pdf): S. 26, Menü **Einstellung → Information → Geräteinformationen**; dort zunächst vorhandene Informationen und eventuell angezeigte Softwareversion(en) dokumentieren. S. 30 bestätigt den automatischen Herstellerupdateweg über Versionscheck. Diesen vor der Bestandserfassung nicht auslösen.

[PMRA B2 Firmware Playground](https://github.com/christian-nils/PMRA_B2_firmware_playground) nennt einen GD32F303ZET6 für den **PMRA** B2 (ohne D). Das ist ein relevanter Vergleichshinweis, aber kein Nachweis für denselben Controller im **PMRDA** B2. Noch offen: Firmwareversion, PCB-Revision, MCU-Beschriftung, Debugschnittstelle und kompatibles Speicherlayout. Der analysierte A1-Dump bleibt eine Referenz; keine Übertragung seiner Adressen oder Binärdatei auf die Zielhardware ohne Nachweis.
