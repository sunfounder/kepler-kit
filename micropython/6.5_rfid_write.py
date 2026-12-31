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
