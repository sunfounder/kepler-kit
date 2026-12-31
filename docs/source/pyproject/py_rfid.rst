.. note::

    こんにちは、SunFounderのRaspberry Pi & Arduino & ESP32愛好家コミュニティへようこそ！Facebook上でRaspberry Pi、Arduino、ESP32についてもっと深く掘り下げ、他の愛好家と交流しましょう。

    **参加する理由は？**

    - **エキスパートサポート**：コミュニティやチームの助けを借りて、販売後の問題や技術的な課題を解決します。
    - **学び＆共有**：ヒントやチュートリアルを交換してスキルを向上させましょう。
    - **独占的なプレビュー**：新製品の発表や先行プレビューに早期アクセスしましょう。
    - **特別割引**：最新製品の独占割引をお楽しみください。
    - **祭りのプロモーションとギフト**：ギフトや祝日のプロモーションに参加しましょう。

    👉 私たちと一緒に探索し、創造する準備はできていますか？[|link_sf_facebook|]をクリックして今すぐ参加しましょう！

.. _py_rfid:


6.5 無線周波識別（RFID）
================================================

無線周波識別（RFID）は、オブジェクト（またはタグ）と問い合わせ装置（またはリーダー）との間で無線通信を使用して、それを追跡および識別する技術です。タグの送信範囲は数メートルに限られています。リーダーとタグは、必ずしも視界を必要としません。

ほとんどのタグには、通常、集積回路（IC）とアンテナが搭載されています。
このマイクロチップは、無線周波（RF）を介してリーダーとの通信を管理するだけでなく、情報も保存します。
パッシブタグには独立したエネルギー源がなく、リーダーからの外部電磁信号に電力供給を依存しています。
アクティブタグは、バッテリーなどの独立したエネルギー源で動作し、その結果、処理、送信、範囲の面でより高性能かもしれません。


* :ref:`cpn_mfrc522`

**必要なコンポーネント**

このプロジェクトでは、以下のコンポーネントが必要です。

全体のキットを購入すると非常に便利です、リンクはこちら：

.. list-table::
    :widths: 20 20 20
    :header-rows: 1

    *   - 名前
        - このキットに含まれるアイテム
        - リンク
    *   - ケプラーキット	
        - 450以上
        - |link_kepler_kit|

以下のリンクから個別にも購入できます。

.. list-table::
    :widths: 5 20 5 20
    :header-rows: 1

    *   - SN
        - コンポーネント	
        - 数量
        - リンク

    *   - 1
        - :ref:`cpn_pico_w`
        - 1
        - |link_picow_buy|
    *   - 2
        - マイクロUSBケーブル
        - 1
        - 
    *   - 3
        - :ref:`cpn_breadboard`
        - 1
        - |link_breadboard_buy|
    *   - 4
        - :ref:`cpn_wire`
        - 数本
        - |link_wires_buy|
    *   - 5
        - :ref:`cpn_mfrc522`
        - 1
        - |link_rfid_buy|

**回路図**

|sch_rfid|

**配線**

|wiring_rfid|


**コード**

ここでは、 ``mfrc522.py`` ライブラリを使用する必要があります。Pico Wにアップロードされているかどうか確認してください。詳細なチュートリアルは :ref:`add_libraries_py` を参照してください。

主要な関数は二つに分かれています：

* ``6.5_rfid_write.py`` ：カード（またはキー）に個人データ（姓と名）を書き込むために使用されます。
* ``6.5_rfid_read.py`` ：カード（またはキー）に格納されている個人データを読み取るために使用されます。

``kepler-kit-main/micropython`` のパスの下で ``6.5_rfid_write.py`` ファイルを開くか、このコードをThonnyにコピーしてから、「現在のスクリプトを実行」をクリックするか、単にF5を押して実行します。

実行後、カード（またはキー）をMFRC522モジュールに近づけると、カードの UID と PICC タイプが表示されます。続いてシェルで姓と名を入力します。姓は block 1 と block 2 に、名は block 4 に書き込まれ、その後 block を読み返して確認用に表示されます。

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

``kepler-kit-main/micropython`` のパスの下で ``6.5_rfid_read.py`` ファイルを開くか、このコードをThonnyにコピーしてから、「現在のスクリプトを実行」をクリックするか、単にF5を押して実行します。

実行後、カード（またはキー）をMFRC522モジュールに近づけると、カードの詳細と保存された名前が表示されます。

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

**どのように動作するか？**

.. code-block:: python

    from machine import Pin, SPI
    from mfrc522 import MFRC522

    spi = SPI(0, baudrate=1000000, polarity=0, phase=0,
              sck=Pin(18), mosi=Pin(19), miso=Pin(16))
    mfrc522 = MFRC522(spi, Pin(17, Pin.OUT, value=1), Pin(9, Pin.OUT, value=1))
    mfrc522.PCD_Init()

SPI バスと MFRC522 チップを初期化します。

.. code-block:: python

    if not mfrc522.PICC_IsNewCardPresent():
        continue
    if not mfrc522.PICC_ReadCardSerial():
        continue

``PICC_IsNewCardPresent()``（REQA）でカードを待ち、``PICC_ReadCardSerial()``（アンチコリジョン）でカードを選択します。成功すると、カードの UID が ``mfrc522.uid`` に保存されます。

.. code-block:: python

    status = mfrc522.PCD_Authenticate(mfrc522.PICC_CMD_MF_AUTH_KEY_A, 4, key, mfrc522.uid)

ブロックを読み書きする前に、デフォルトのキー A（``0xFFFFFFFFFFFF``）でセクターを認証します。

.. code-block:: python

    status, data = mfrc522.MIFARE_Read(4)
    status = mfrc522.MIFARE_Write(4, data)

``MIFARE_Read()`` と ``MIFARE_Write()`` は、認証されたセクターの 16 バイトブロックを読み書きします。このレッスンでは、名を block 4 に、姓を block 1 と block 2 に保存します。
