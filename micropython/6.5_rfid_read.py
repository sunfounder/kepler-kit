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
