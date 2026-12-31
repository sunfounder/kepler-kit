.. note::

    Bonjour, bienvenue dans la communauté des passionnés SunFounder Raspberry Pi, Arduino & ESP32 sur Facebook ! Explorez en profondeur le Raspberry Pi, l'Arduino et l'ESP32 avec d'autres passionnés.

    **Pourquoi nous rejoindre ?**

    - **Support d'experts** : Résolvez les problèmes après-vente et les défis techniques avec l'aide de notre communauté et de notre équipe.
    - **Apprendre & Partager** : Échangez des astuces et des tutoriels pour améliorer vos compétences.
    - **Aperçus exclusifs** : Accédez en avant-première aux annonces de nouveaux produits et aux aperçus exclusifs.
    - **Réductions spéciales** : Profitez de réductions exclusives sur nos nouveaux produits.
    - **Promotions festives et concours** : Participez à des concours et des promotions spéciales.

    👉 Prêt à explorer et créer avec nous ? Cliquez sur [|link_sf_facebook|] et rejoignez-nous dès aujourd'hui !

.. _py_rfid:

6.5 Identification par Radiofréquence (RFID)
================================================

L'Identification par Radiofréquence (RFID) est une technologie qui utilise la communication sans fil entre un objet (ou une étiquette) et un dispositif de lecture (ou lecteur) pour le suivre et l'identifier. La portée de transmission de l'étiquette est limitée à plusieurs mètres. Les lecteurs et les étiquettes ne nécessitent pas nécessairement une ligne de vue directe.

La plupart des étiquettes contiennent un circuit intégré (IC) et une antenne. 
En plus de stocker des informations, la puce gère la communication avec le lecteur via la radiofréquence (RF). 
Dans le cas des étiquettes passives, il n'y a pas de source d'énergie indépendante ; elles dépendent d'un signal électromagnétique externe émis par le lecteur pour être alimentées. 
Une étiquette active est alimentée par une source d'énergie indépendante, comme une batterie. En conséquence, elles peuvent offrir des capacités accrues en termes de traitement, de transmission et de portée.


* :ref:`cpn_mfrc522`

**Composants Requis**

Dans ce projet, nous aurons besoin des composants suivants.

Il est plus pratique d'acheter un kit complet, voici le lien :

.. list-table::
    :widths: 20 20 20
    :header-rows: 1

    *   - Nom
        - ÉLÉMENTS DANS CE KIT
        - LIEN
    *   - Kit Kepler
        - 450+
        - |link_kepler_kit|

Vous pouvez également les acheter séparément via les liens ci-dessous.

.. list-table::
    :widths: 5 20 5 20
    :header-rows: 1

    *   - SN
        - COMPOSANT
        - QUANTITÉ
        - LIEN

    *   - 1
        - :ref:`cpn_pico_w`
        - 1
        - |link_picow_buy|
    *   - 2
        - Câble Micro USB
        - 1
        - 
    *   - 3
        - :ref:`cpn_breadboard`
        - 1
        - |link_breadboard_buy|
    *   - 4
        - :ref:`cpn_wire`
        - Plusieurs
        - |link_wires_buy|
    *   - 5
        - :ref:`cpn_mfrc522`
        - 1
        - |link_rfid_buy|

**Schéma**

|sch_rfid|

**Câblage**

|wiring_rfid|

**Code**

Ici, vous devez utiliser la bibliothèque ``mfrc522.py``, veuillez vérifier si elle a été téléchargée sur Pico W, pour un tutoriel détaillé référez-vous à :ref:`add_libraries_py`.

La fonction principale est divisée en deux :

* ``6.5_rfid_write.py`` : utilisé pour écrire des données personnelles (nom de famille et prénom) sur la carte (ou clé).
* ``6.5_rfid_read.py`` : utilisé pour lire les données personnelles stockées dans la carte (ou clé).

Ouvrez le fichier ``6.5_rfid_write.py`` sous le chemin ``kepler-kit-main/micropython`` ou copiez ce code dans Thonny, puis cliquez sur "Run Current Script" ou appuyez simplement sur F5 pour l'exécuter.

Après l'exécution, approchez la carte (ou la clé) du module MFRC522 ; l'UID et le type PICC de la carte s'affichent. Saisissez ensuite le nom de famille et le prénom dans le shell. Le nom de famille est écrit dans les blocs 1 et 2 et le prénom dans le bloc 4, puis les blocs sont relus et affichés pour vérification.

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

Ouvrez le fichier ``6.5_rfid_read.py`` sous le chemin ``kepler-kit-main/micropython`` ou copiez ce code dans Thonny, puis cliquez sur "Run Current Script" ou appuyez simplement sur F5 pour l'exécuter.

Après l'exécution, approchez la carte (ou la clé) du module MFRC522 ; les détails de la carte et les noms stockés s'affichent.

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

**Comment ça fonctionne ?**

.. code-block:: python

    from machine import Pin, SPI
    from mfrc522 import MFRC522

    spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
              sck=Pin(18), mosi=Pin(19), miso=Pin(16))
    mfrc522 = MFRC522(spi, Pin(17, Pin.OUT, value=1), Pin(9, Pin.OUT, value=1))
    mfrc522.PCD_Init()

Initialisez le bus SPI et la puce MFRC522.

.. code-block:: python

    if not mfrc522.PICC_IsNewCardPresent():
        continue
    if not mfrc522.PICC_ReadCardSerial():
        continue

Attendez une carte avec ``PICC_IsNewCardPresent()`` (REQA) et sélectionnez-la avec ``PICC_ReadCardSerial()`` (anticollision). En cas de succès, l'UID de la carte est stocké dans ``mfrc522.uid``.

.. code-block:: python

    status = mfrc522.PCD_Authenticate(mfrc522.PICC_CMD_MF_AUTH_KEY_A, 4, key, mfrc522.uid)

Authentifiez le secteur avec la clé A par défaut (``0xFFFFFFFFFFFF``) avant de lire ou d'écrire un bloc.

.. code-block:: python

    status, data = mfrc522.MIFARE_Read(4)
    status = mfrc522.MIFARE_Write(4, data)

``MIFARE_Read()`` et ``MIFARE_Write()`` lisent et écrivent un bloc de 16 octets du secteur authentifié. Dans cette leçon, le prénom est stocké dans le bloc 4 et le nom de famille dans les blocs 1 et 2.
