.. note::

    Hello, welcome to the SunFounder Raspberry Pi & Arduino & ESP32 Enthusiasts Community on Facebook! Dive deeper into Raspberry Pi, Arduino, and ESP32 with fellow enthusiasts.

    **Why Join?**

    - **Expert Support**: Solve post-sale issues and technical challenges with help from our community and team.
    - **Learn & Share**: Exchange tips and tutorials to enhance your skills.
    - **Exclusive Previews**: Get early access to new product announcements and sneak peeks.
    - **Special Discounts**: Enjoy exclusive discounts on our newest products.
    - **Festive Promotions and Giveaways**: Take part in giveaways and holiday promotions.

    👉 Ready to explore and create with us? Click [|link_sf_facebook|] and join today!

.. _py_rfid:


6.5 Radio Frequency Identification
================================================

Radio Frequency Identification (RFID) is a technology that uses wireless communication between an object (or tag) and an interrogating device (or reader) to track and identify it. The tag's transmission range is limited to several meters. Readers and tags do not necessarily require a line of sight.

An integrated circuit (IC) and an antenna are usually present on most tags. 
As well as storing information, the microchip manages communication with the reader via radio frequency (RF).
In passive tags, there is no independent energy source and they rely on an external electromagnetic signal from the reader for power. 
An active tag is powered by an independent energy source, such as a battery. As a result, they may be more powerful in terms of processing, transmission, and range.


* :ref:`cpn_mfrc522`

**Required Components**

In this project, we need the following components. 

It's definitely convenient to buy a whole kit, here's the link: 

.. list-table::
    :widths: 20 20 20
    :header-rows: 1

    *   - Name	
        - ITEMS IN THIS KIT
        - LINK
    *   - Kepler Kit	
        - 450+
        - |link_kepler_kit|

You can also buy them separately from the links below.


.. list-table::
    :widths: 5 20 5 20
    :header-rows: 1

    *   - SN
        - COMPONENT	
        - QUANTITY
        - LINK

    *   - 1
        - :ref:`cpn_pico_w`
        - 1
        - |link_picow_buy|
    *   - 2
        - Micro USB Cable
        - 1
        - 
    *   - 3
        - :ref:`cpn_breadboard`
        - 1
        - |link_breadboard_buy|
    *   - 4
        - :ref:`cpn_wire`
        - Several
        - |link_wires_buy|
    *   - 5
        - :ref:`cpn_mfrc522`
        - 1
        - |link_rfid_buy|

**Schematic**

|sch_rfid|

**Wiring**



|wiring_rfid|

**Code**

Here you need to use the library ``mfrc522.py``, please check if it has been uploaded to Pico W, for a detailed tutorial refer to :ref:`add_libraries_py`.

The main function is divided into two:

* ``6.5_rfid_write.py``: Used to write personal data (family name and first name) to the card (or key).
* ``6.5_rfid_read.py``: Used to read the personal data stored in the card (or key).

Open the ``6.5_rfid_write.py`` file under the path of ``kepler-kit-main/micropython`` or copy this code into Thonny, then click "Run Current Script" or simply press F5 to run it.

After running, put the card (or key) close to the MFRC522 module; the card UID and PICC type are printed. Then type the family name and the first name in the shell. The family name is written to blocks 1 and 2 and the first name to block 4, and the blocks are read back and printed for confirmation.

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

Open the ``6.5_rfid_read.py`` file under the path of ``kepler-kit-main/micropython`` or copy this code into Thonny, then click "Run Current Script" or simply press F5 to run it.

After running, put the card (or key) close to the MFRC522 module; the card details and the stored names are printed.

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

**How it works?**

.. code-block:: python

    from machine import Pin, SPI
    from mfrc522 import MFRC522

    spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
              sck=Pin(18), mosi=Pin(19), miso=Pin(16))
    mfrc522 = MFRC522(spi, Pin(17, Pin.OUT, value=1), Pin(9, Pin.OUT, value=1))
    mfrc522.PCD_Init()

Initialize the SPI bus and the MFRC522 chip.

.. code-block:: python

    if not mfrc522.PICC_IsNewCardPresent():
        continue
    if not mfrc522.PICC_ReadCardSerial():
        continue

Wait for a card with ``PICC_IsNewCardPresent()`` (REQA) and select it with ``PICC_ReadCardSerial()`` (anticollision). On success the card UID is stored in ``mfrc522.uid``.

.. code-block:: python

    status = mfrc522.PCD_Authenticate(mfrc522.PICC_CMD_MF_AUTH_KEY_A, 4, key, mfrc522.uid)

Authenticate the sector with the default key A (``0xFFFFFFFFFFFF``) before reading or writing a block.

.. code-block:: python

    status, data = mfrc522.MIFARE_Read(4)
    status = mfrc522.MIFARE_Write(4, data)

``MIFARE_Read()`` and ``MIFARE_Write()`` read and write one 16-byte block of the authenticated sector. In this lesson the first name is stored in block 4 and the family name in blocks 1 and 2.
