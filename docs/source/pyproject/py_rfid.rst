.. note::

    ¡Hola! Bienvenido a la Comunidad de Entusiastas de SunFounder para Raspberry Pi, Arduino y ESP32 en Facebook. Sumérgete en el apasionante mundo de Raspberry Pi, Arduino y ESP32 junto a otros entusiastas.

    **¿Por qué unirse?**

    - **Soporte Experto**: Resuelve problemas posventa y desafíos técnicos con la ayuda de nuestra comunidad y equipo.
    - **Aprende y Comparte**: Intercambia consejos y tutoriales para mejorar tus habilidades.
    - **Previsualizaciones Exclusivas**: Obtén acceso anticipado a anuncios de nuevos productos y adelantos exclusivos.
    - **Descuentos Especiales**: Disfruta de descuentos exclusivos en nuestros productos más recientes.
    - **Promociones y Sorteos Festivos**: Participa en sorteos y promociones en temporadas festivas.

    👉 ¿Listo para explorar y crear con nosotros? Haz clic en [|link_sf_facebook|] y únete hoy.

.. _py_rfid:

6.5 Identificación por Radiofrecuencia
==========================================

La Identificación por Radiofrecuencia (RFID) es una tecnología que utiliza 
comunicación inalámbrica entre un objeto (o etiqueta) y un dispositivo lector 
para rastrear e identificar el objeto. El rango de transmisión de la etiqueta 
es limitado a varios metros y no requiere necesariamente estar en la línea de 
visión del lector.

La mayoría de las etiquetas contienen un circuito integrado (IC) y una antena. 
Además de almacenar información, el microchip gestiona la comunicación con el 
lector mediante frecuencia de radio (RF). Las etiquetas pasivas no tienen fuente 
de energía independiente y dependen de una señal electromagnética externa del 
lector para funcionar. En cambio, una etiqueta activa cuenta con una fuente de 
energía independiente, como una batería, lo cual puede mejorar su capacidad de 
procesamiento, transmisión y alcance.

* :ref:`cpn_mfrc522`

**Componentes Necesarios**

En este proyecto, necesitaremos los siguientes componentes.

Es muy conveniente adquirir un kit completo; aquí tienes el enlace:

.. list-table::
    :widths: 20 20 20
    :header-rows: 1

    *   - Nombre	
        - ELEMENTOS EN ESTE KIT
        - ENLACE
    *   - Kit Kepler	
        - 450+
        - |link_kepler_kit|

También puedes comprarlos por separado en los enlaces a continuación.

.. list-table::
    :widths: 5 20 5 20
    :header-rows: 1

    *   - SN
        - COMPONENTE	
        - CANTIDAD
        - ENLACE

    *   - 1
        - :ref:`cpn_pico_w`
        - 1
        - |link_picow_buy|
    *   - 2
        - Cable Micro USB
        - 1
        - 
    *   - 3
        - :ref:`cpn_breadboard`
        - 1
        - |link_breadboard_buy|
    *   - 4
        - :ref:`cpn_wire`
        - Varios
        - |link_wires_buy|
    *   - 5
        - :ref:`cpn_mfrc522`
        - 1
        - |link_rfid_buy|

**Esquemático**

|sch_rfid|

**Conexiones**

|wiring_rfid|

**Código**

Aquí necesitas utilizar la biblioteca ``mfrc522.py``; asegúrate de que está cargada en el Pico W. Consulta :ref:`add_libraries_py` para un tutorial detallado.

La función principal se divide en dos partes:

* ``6.5_rfid_write.py``: Utilizado para escribir datos personales (apellido y nombre) en la tarjeta (o llave).
* ``6.5_rfid_read.py``: Utilizado para leer los datos personales almacenados en la tarjeta (o llave).

Abre el archivo ``6.5_rfid_write.py`` en la ruta de ``kepler-kit-main/micropython`` o copia este código en Thonny, luego haz clic en "Run Current Script" o simplemente presiona F5 para ejecutarlo.

Después de ejecutar, acerca la tarjeta (o llave) al módulo MFRC522; se mostrarán el UID y el tipo PICC de la tarjeta. Luego escribe el apellido y el nombre en la consola. El apellido se escribe en los bloques 1 y 2 y el nombre en el bloque 4; después se leen los bloques y se muestran para confirmar.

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

Abre el archivo ``6.5_rfid_read.py`` en la ruta de ``kepler-kit-main/micropython`` o copia este código en Thonny, luego haz clic en "Run Current Script" o simplemente presiona F5 para ejecutarlo.

Después de ejecutar, acerca la tarjeta (o llave) al módulo MFRC522; se mostrarán los datos de la tarjeta y los nombres almacenados.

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

**¿Cómo funciona?**

.. code-block:: python

    from machine import Pin, SPI
    from mfrc522 import MFRC522

    spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
              sck=Pin(18), mosi=Pin(19), miso=Pin(16))
    mfrc522 = MFRC522(spi, Pin(17, Pin.OUT, value=1), Pin(9, Pin.OUT, value=1))
    mfrc522.PCD_Init()

Inicializa el bus SPI y el chip MFRC522.

.. code-block:: python

    if not mfrc522.PICC_IsNewCardPresent():
        continue
    if not mfrc522.PICC_ReadCardSerial():
        continue

Espera una tarjeta con ``PICC_IsNewCardPresent()`` (REQA) y selecciónala con ``PICC_ReadCardSerial()`` (anticolisión). Si tiene éxito, el UID de la tarjeta se guarda en ``mfrc522.uid``.

.. code-block:: python

    status = mfrc522.PCD_Authenticate(mfrc522.PICC_CMD_MF_AUTH_KEY_A, 4, key, mfrc522.uid)

Autentica el sector con la clave A predeterminada (``0xFFFFFFFFFFFF``) antes de leer o escribir un bloque.

.. code-block:: python

    status, data = mfrc522.MIFARE_Read(4)
    status = mfrc522.MIFARE_Write(4, data)

``MIFARE_Read()`` y ``MIFARE_Write()`` leen y escriben un bloque de 16 bytes del sector autenticado. En esta lección el nombre se guarda en el bloque 4 y el apellido en los bloques 1 y 2.
