.. note::

    Hallo und willkommen in der SunFounder Raspberry Pi & Arduino & ESP32 Enthusiasten-Gemeinschaft auf Facebook! Tauchen Sie tiefer ein in die Welt von Raspberry Pi, Arduino und ESP32 mit anderen Enthusiasten.

    **Warum beitreten?**

    - **Expertenunterstützung**: Lösen Sie Nachverkaufsprobleme und technische Herausforderungen mit Hilfe unserer Gemeinschaft und unseres Teams.
    - **Lernen & Teilen**: Tauschen Sie Tipps und Anleitungen aus, um Ihre Fähigkeiten zu verbessern.
    - **Exklusive Vorschauen**: Erhalten Sie frühzeitigen Zugang zu neuen Produktankündigungen und exklusiven Einblicken.
    - **Spezialrabatte**: Genießen Sie exklusive Rabatte auf unsere neuesten Produkte.
    - **Festliche Aktionen und Gewinnspiele**: Nehmen Sie an Gewinnspielen und Feiertagsaktionen teil.

    👉 Sind Sie bereit, mit uns zu erkunden und zu erschaffen? Klicken Sie auf [|link_sf_facebook|] und treten Sie heute bei!

.. _py_rfid:

6.5 Funkfrequenz-Identifikation
==============================================

Die Funkfrequenz-Identifikation (RFID) ist eine Technologie, die drahtlose Kommunikation zwischen einem Objekt (oder Tag) und einem abfragenden Gerät (oder Lesegerät) zur Identifizierung und Nachverfolgung nutzt. Die Übertragungsreichweite des Tags ist auf einige Meter begrenzt. Eine direkte Sichtlinie zwischen Lesegerät und Tag ist nicht zwingend erforderlich.

Die meisten Tags verfügen über einen integrierten Schaltkreis (IC) und eine Antenne.
Neben der Datenspeicherung ermöglicht der Mikrochip die Kommunikation mit dem Lesegerät via Funkfrequenz (RF).
Passive Tags haben keine eigenständige Energiequelle und sind für ihre Stromversorgung auf ein externes elektromagnetisches Signal des Lesegeräts angewiesen.
Aktive Tags hingegen verfügen über eine unabhängige Energiequelle, etwa eine Batterie, was ihnen eine höhere Leistungsfähigkeit bei der Verarbeitung, Übertragung und Reichweite ermöglicht.

* :ref:`cpn_mfrc522`

**Benötigte Komponenten**

Für dieses Projekt werden die folgenden Komponenten benötigt.

Ein Komplettset ist natürlich praktisch, hier ist der Link:

.. list-table::
    :widths: 20 20 20
    :header-rows: 1

    *   - Bezeichnung	
        - ARTIKEL IN DIESEM KIT
        - LINK
    *   - Kepler Kit	
        - 450+
        - |link_kepler_kit|

Die Komponenten können auch separat über die untenstehenden Links erworben werden.

.. list-table::
    :widths: 5 20 5 20
    :header-rows: 1

    *   - SN
        - KOMPONENTE	
        - ANZAHL
        - LINK
    *   - 1
        - :ref:`cpn_pico_w`
        - 1
        - |link_picow_buy|
    *   - 2
        - Micro-USB-Kabel
        - 1
        - 
    *   - 3
        - :ref:`cpn_breadboard`
        - 1
        - |link_breadboard_buy|
    *   - 4
        - :ref:`cpn_wire`
        - mehrere
        - |link_wires_buy|
    *   - 5
        - :ref:`cpn_mfrc522`
        - 1
        - |link_rfid_buy|

**Schaltplan**

|sch_rfid|

**Verkabelung**

|wiring_rfid|

**Code**

Bitte verwenden Sie die Bibliothek ``mfrc522.py``. Stellen Sie sicher, dass diese auf dem Pico W hochgeladen wurde. Eine detaillierte Anleitung finden Sie unter :ref:`add_libraries_py`.

Die Hauptfunktion ist zweigeteilt:

* ``6.5_rfid_write.py``: Dient dem Schreiben persönlicher Daten (Nachname und Vorname) auf die Karte (oder den Schlüssel).
* ``6.5_rfid_read.py``: Dient dem Auslesen der auf der Karte (oder dem Schlüssel) gespeicherten persönlichen Daten.

Öffnen Sie die Datei ``6.5_rfid_write.py`` im Pfad ``kepler-kit-main/micropython`` oder kopieren Sie diesen Code in Thonny und klicken Sie dann auf "Aktuelles Skript ausführen" oder drücken Sie einfach F5.

Nach dem Ausführen halten Sie die Karte (oder den Schlüssel) in die Nähe des MFRC522-Moduls; UID und PICC-Typ der Karte werden ausgegeben. Geben Sie dann den Nachnamen und den Vornamen in der Shell ein. Der Nachname wird in die Blöcke 1 und 2 und der Vorname in Block 4 geschrieben; anschließend werden die Blöcke zurückgelesen und zur Kontrolle ausgegeben.

.. code-block:: python

    # Write personal data to a MIFARE card (MFRC522, MicroPython)
    # Ported from the Arduino example rfid_write_personal_data.ino (MFRC522 library)
    # Data layout:
    #   block 1 and 2 = Family name (32 bytes, padded with spaces)
    #   block 4       = First name  (16 bytes, padded with spaces)
    # Wiring (SPI0): SDA(CS)=GP17  SCK=GP18  MOSI=GP19  MISO=GP16  RST=GP9
    #                3.3V -> 3V3 (pin 36)  GND -> GND
    #
    # Run the script and type the names in the Thonny Shell (ASCII only), then
    # press Enter. Blocks 1/2/4 are read back and printed after writing.
    import time
    from machine import Pin, SPI
    from mfrc522 import MFRC522

    spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
              sck=Pin(18), mosi=Pin(19), miso=Pin(16))
    mfrc522 = MFRC522(spi, Pin(17, Pin.OUT, value=1), Pin(9, Pin.OUT, value=1))
    mfrc522.PCD_Init()
    print("Write personal data on a MIFARE PICC ")
    print("Version:", hex(mfrc522.PCD_GetVersion()))

    key = [0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]


    def wait_card():
        while True:
            if mfrc522.PICC_IsNewCardPresent():
                if mfrc522.PICC_ReadCardSerial():
                    return True
            # A card that was halted by the previous operation ignores REQA;
            # use WUPA to wake it up again.
            st, atqa = mfrc522.PICC_WakeupA()
            if st == mfrc522.STATUS_OK:
                if mfrc522.PICC_ReadCardSerial():
                    return True
            time.sleep_ms(50)


    def write_block(block, data):
        status = mfrc522.PCD_Authenticate(
            mfrc522.PICC_CMD_MF_AUTH_KEY_A, block, key, mfrc522.uid)
        if status != mfrc522.STATUS_OK:
            print("PCD_Authenticate() failed:", mfrc522.GetStatusCodeName(status))
            return False
        status = mfrc522.MIFARE_Write(block, data)
        if status != mfrc522.STATUS_OK:
            print("MIFARE_Write() failed:", mfrc522.GetStatusCodeName(status))
            return False
        print("MIFARE_Write() success: block", block)
        return True


    def read_block(block):
        status = mfrc522.PCD_Authenticate(
            mfrc522.PICC_CMD_MF_AUTH_KEY_A, block, key, mfrc522.uid)
        if status != mfrc522.STATUS_OK:
            print("PCD_Authenticate() failed:", mfrc522.GetStatusCodeName(status))
            return None
        status, data = mfrc522.MIFARE_Read(block)
        if status != mfrc522.STATUS_OK:
            print("MIFARE_Read() failed:", mfrc522.GetStatusCodeName(status))
            return None
        return bytes(data[:16])


    def ask_text(prompt):
        while True:
            text = input(prompt)
            if "#" in text:
                text = text.split("#", 1)[0]
            try:
                data = text.encode("ascii")
                break
            except Exception:
                print("Only ASCII letters/digits/spaces are allowed, please retry")
        return text, data


    print("Waiting for card... (place the card on the antenna)")
    while True:
        wait_card()
        print("Card UID:", mfrc522.uid.to_string(),
              " PICC type:", mfrc522.PICC_GetTypeName(mfrc522.PICC_GetType(mfrc522.uid.sak)))

        family, family_bytes = ask_text("Type Family name, ending with #")
        family_bytes = family_bytes[:32]
        family_bytes += b" " * (32 - len(family_bytes))
        ok = write_block(1, family_bytes[0:16])
        if ok:
            ok = write_block(2, family_bytes[16:32])

        if ok:
            first, first_bytes = ask_text("Type First name, ending with #")
            first_bytes = first_bytes[:16]
            first_bytes += b" " * (16 - len(first_bytes))
            write_block(4, first_bytes)

        print()
        print("--- read back ---")
        for blk in (1, 2, 4):
            data = read_block(blk)
            if data is not None:
                print("block %d: %r" % (blk, data))
        print("--- done, waiting for next card ---")
        mfrc522.PICC_HaltA()
        mfrc522.PCD_StopCrypto1()

Öffnen Sie die Datei ``6.5_rfid_read.py`` im Pfad ``kepler-kit-main/micropython`` oder kopieren Sie diesen Code in Thonny und klicken Sie dann auf "Aktuelles Skript ausführen" oder drücken Sie einfach F5, um es auszuführen.

Nach dem Ausführen halten Sie die Karte (oder den Schlüssel) in die Nähe des MFRC522-Moduls; die Kartendetails und die gespeicherten Namen werden ausgegeben.

.. code-block:: python

    # Read personal data from a MIFARE card (MFRC522, MicroPython)
    # Ported from the Arduino example rfid_read_personal_data.ino (MFRC522 library)
    # Data layout (same as 6.5_rfid_write.py):
    #   block 4        = First name  (padded with spaces to 16 bytes)
    #   blocks 1 and 2 = Family name (32 bytes, padded with spaces)
    # Wiring (SPI0): SDA(CS)=GP17  SCK=GP18  MOSI=GP19  MISO=GP16  RST=GP9
    #                3.3V -> 3V3 (pin 36)  GND -> GND
    import time
    from machine import Pin, SPI
    from mfrc522 import MFRC522

    spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
              sck=Pin(18), mosi=Pin(19), miso=Pin(16))
    mfrc522 = MFRC522(spi, Pin(17, Pin.OUT, value=1), Pin(9, Pin.OUT, value=1))
    mfrc522.PCD_Init()
    print("Read personal data on a MIFARE PICC:")

    key = [0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF]

    while True:
        if not mfrc522.PICC_IsNewCardPresent():
            time.sleep_ms(20)
            continue
        if not mfrc522.PICC_ReadCardSerial():
            time.sleep_ms(20)
            continue

        print("**Card Detected:**")
        mfrc522.PICC_DumpDetailsToSerial(mfrc522.uid)

        # ---- First name: block 4 ----
        status = mfrc522.PCD_Authenticate(mfrc522.PICC_CMD_MF_AUTH_KEY_A, 4, key, mfrc522.uid)
        if status != mfrc522.STATUS_OK:
            print("Authentication failed:", mfrc522.GetStatusCodeName(status))
            continue
        status, buffer1 = mfrc522.MIFARE_Read(4)
        if status != mfrc522.STATUS_OK:
            print("Reading failed:", mfrc522.GetStatusCodeName(status))
            continue
        name = ""
        for i in range(16):
            if buffer1[i] != 32:
                name += chr(buffer1[i])
        print("Name: " + name)

        # ---- Family name: blocks 1 and 2 ----
        status = mfrc522.PCD_Authenticate(mfrc522.PICC_CMD_MF_AUTH_KEY_A, 1, key, mfrc522.uid)
        if status != mfrc522.STATUS_OK:
            print("Authentication failed:", mfrc522.GetStatusCodeName(status))
            continue
        status, buffer2 = mfrc522.MIFARE_Read(1)
        if status != mfrc522.STATUS_OK:
            print("Reading failed:", mfrc522.GetStatusCodeName(status))
            continue
        status, buffer3 = mfrc522.MIFARE_Read(2)
        if status != mfrc522.STATUS_OK:
            print("Reading failed:", mfrc522.GetStatusCodeName(status))
            continue
        last_name = ""
        for i in range(16):
            last_name += chr(buffer2[i])
        for i in range(16):
            last_name += chr(buffer3[i])
        print("Last name: " + last_name.strip())

        print("**End Reading**")
        time.sleep_ms(1000)
        mfrc522.PICC_HaltA()
        mfrc522.PCD_StopCrypto1()

**Wie funktioniert es?**

.. code-block:: python

    from machine import Pin, SPI
    from mfrc522 import MFRC522

    spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
              sck=Pin(18), mosi=Pin(19), miso=Pin(16))
    mfrc522 = MFRC522(spi, Pin(17, Pin.OUT, value=1), Pin(9, Pin.OUT, value=1))
    mfrc522.PCD_Init()

Initialisieren Sie den SPI-Bus und den MFRC522-Chip.

.. code-block:: python

    if not mfrc522.PICC_IsNewCardPresent():
        continue
    if not mfrc522.PICC_ReadCardSerial():
        continue

Warten Sie mit ``PICC_IsNewCardPresent()`` (REQA) auf eine Karte und wählen Sie sie mit ``PICC_ReadCardSerial()`` (Antikollision) aus. Bei Erfolg wird die UID der Karte in ``mfrc522.uid`` gespeichert.

.. code-block:: python

    status = mfrc522.PCD_Authenticate(mfrc522.PICC_CMD_MF_AUTH_KEY_A, 4, key, mfrc522.uid)

Authentifizieren Sie den Sektor mit dem Standardschlüssel A (``0xFFFFFFFFFFFF``), bevor Sie einen Block lesen oder schreiben.

.. code-block:: python

    status, data = mfrc522.MIFARE_Read(4)
    status = mfrc522.MIFARE_Write(4, data)

``MIFARE_Read()`` und ``MIFARE_Write()`` lesen bzw. schreiben einen 16-Byte-Block des authentifizierten Sektors. In dieser Lektion wird der Vorname in Block 4 und der Nachname in den Blöcken 1 und 2 gespeichert.
