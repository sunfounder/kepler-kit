# MicroPython port of the Arduino MFRC522 library (miguelbalboa/rfid).
# Source: https://github.com/miguelbalboa/rfid (license: UNLICENSE)
# Ported for Raspberry Pi Pico / Pico W / Pico 2 W with MicroPython.
#
# The API follows the Arduino library: PCD_Init, PICC_IsNewCardPresent,
# PICC_ReadCardSerial, PCD_Authenticate, MIFARE_Read, MIFARE_Write,
# PICC_HaltA, PCD_StopCrypto1, ...
#
# Wiring (SPI0) used by the kit examples:
#   RC522 SDA(CS) -> GP17
#   RC522 SCK     -> GP18
#   RC522 MOSI    -> GP19
#   RC522 MISO    -> GP16
#   RC522 RST     -> GP9
#   RC522 3.3V    -> 3V3 (pin 36)
#   RC522 GND     -> GND (pin 38)

from machine import Pin, SPI

try:
    from time import sleep_ms, sleep_us, ticks_ms, ticks_diff, ticks_add
except ImportError:  # fallback for CPython test environments
    import time

    def sleep_ms(ms):
        time.sleep(ms / 1000)

    def sleep_us(us):
        time.sleep(us / 1000000)

    def ticks_ms():
        return int(time.time() * 1000)

    def ticks_diff(a, b):
        return a - b

    def ticks_add(a, b):
        return a + b


class Uid:
    """Card UID, same fields as the Arduino Uid struct."""

    def __init__(self):
        self.size = 0
        self.uid_byte = [0] * 10
        self.sak = 0

    def to_string(self):
        s = ""
        for i in range(self.size):
            if i:
                s += " "
            s += "%02X" % self.uid_byte[i]
        return s


class MFRC522:
    FIFO_SIZE = 64

    # ------------------------------------------------------------------
    # Registers (datasheet addresses; the SPI address byte is shifted left by 1)
    # ------------------------------------------------------------------
    CommandReg = 0x01
    ComIEnReg = 0x02
    DivIEnReg = 0x03
    ComIrqReg = 0x04
    DivIrqReg = 0x05
    ErrorReg = 0x06
    Status1Reg = 0x07
    Status2Reg = 0x08
    FIFODataReg = 0x09
    FIFOLevelReg = 0x0A
    WaterLevelReg = 0x0B
    ControlReg = 0x0C
    BitFramingReg = 0x0D
    CollReg = 0x0E
    ModeReg = 0x11
    TxModeReg = 0x12
    RxModeReg = 0x13
    TxControlReg = 0x14
    TxASKReg = 0x15
    TxSelReg = 0x16
    RxSelReg = 0x17
    RxThresholdReg = 0x18
    DemodReg = 0x19
    MfTxReg = 0x1C
    MfRxReg = 0x1D
    SerialSpeedReg = 0x1F
    CRCResultRegH = 0x21
    CRCResultRegL = 0x22
    ModWidthReg = 0x24
    RFCfgReg = 0x26
    GsNReg = 0x27
    CWGsPReg = 0x28
    ModGsPReg = 0x29
    TModeReg = 0x2A
    TPrescalerReg = 0x2B
    TReloadRegH = 0x2C
    TReloadRegL = 0x2D
    TCounterValueRegH = 0x2E
    TCounterValueRegL = 0x2F
    TestSel1Reg = 0x31
    TestSel2Reg = 0x32
    TestPinEnReg = 0x33
    TestPinValueReg = 0x34
    TestBusReg = 0x35
    AutoTestReg = 0x36
    VersionReg = 0x37
    AnalogTestReg = 0x38
    TestDAC1Reg = 0x39
    TestDAC2Reg = 0x3A
    TestADCReg = 0x3B

    # ------------------------------------------------------------------
    # PCD commands
    # ------------------------------------------------------------------
    PCD_Idle = 0x00
    PCD_Mem = 0x01
    PCD_GenerateRandomID = 0x02
    PCD_CalcCRC = 0x03
    PCD_Transmit = 0x04
    PCD_NoCmdChange = 0x07
    PCD_Receive = 0x08
    PCD_Transceive = 0x0C
    PCD_MFAuthent = 0x0E
    PCD_SoftReset = 0x0F

    # ------------------------------------------------------------------
    # PICC commands
    # ------------------------------------------------------------------
    PICC_CMD_REQA = 0x26
    PICC_CMD_WUPA = 0x52
    PICC_CMD_CT = 0x88
    PICC_CMD_SEL_CL1 = 0x93
    PICC_CMD_SEL_CL2 = 0x95
    PICC_CMD_SEL_CL3 = 0x97
    PICC_CMD_HLTA = 0x50
    PICC_CMD_RATS = 0xE0
    PICC_CMD_MF_AUTH_KEY_A = 0x60
    PICC_CMD_MF_AUTH_KEY_B = 0x61
    PICC_CMD_MF_READ = 0x30
    PICC_CMD_MF_WRITE = 0xA0
    PICC_CMD_MF_DECREMENT = 0xC0
    PICC_CMD_MF_INCREMENT = 0xC1
    PICC_CMD_MF_RESTORE = 0xC2
    PICC_CMD_MF_TRANSFER = 0xB0
    PICC_CMD_UL_WRITE = 0xA2
    MF_ACK = 0xA
    MF_KEY_SIZE = 6

    # ------------------------------------------------------------------
    # Status codes (same as the Arduino StatusCode enum)
    # ------------------------------------------------------------------
    STATUS_OK = 0
    STATUS_ERROR = 1
    STATUS_COLLISION = 2
    STATUS_TIMEOUT = 3
    STATUS_NO_ROOM = 4
    STATUS_INTERNAL_ERROR = 5
    STATUS_INVALID = 6
    STATUS_CRC_WRONG = 7
    STATUS_MIFARE_NACK = 0xFF

    # ------------------------------------------------------------------
    # PICC types (same as the Arduino PICC_Type enum)
    # ------------------------------------------------------------------
    PICC_TYPE_UNKNOWN = 0
    PICC_TYPE_ISO_14443_4 = 1
    PICC_TYPE_ISO_18092 = 2
    PICC_TYPE_MIFARE_MINI = 3
    PICC_TYPE_MIFARE_1K = 4
    PICC_TYPE_MIFARE_4K = 5
    PICC_TYPE_MIFARE_UL = 6
    PICC_TYPE_MIFARE_PLUS = 7
    PICC_TYPE_MIFARE_DESFIRE = 8
    PICC_TYPE_TNP3XXX = 9
    PICC_TYPE_NOT_COMPLETE = 0xFF

    def __init__(self, spi, cs, rst=None):
        self.spi = spi
        if isinstance(cs, Pin):
            self.cs = cs
        else:
            self.cs = Pin(cs, Pin.OUT, value=1)
        if rst is None:
            self.rst = None
        elif isinstance(rst, Pin):
            self.rst = rst
        else:
            self.rst = Pin(rst, Pin.OUT, value=1)
        self.cs.value(1)
        if self.rst is not None:
            self.rst.value(1)
        self.uid = Uid()

    # ------------------------------------------------------------------
    # Basic SPI register access
    # ------------------------------------------------------------------
    def _write_reg(self, reg, value):
        self.cs.value(0)
        self.spi.write(bytes([(reg << 1) & 0x7E, value & 0xFF]))
        self.cs.value(1)

    def _write_reg_multi(self, reg, values):
        buf = bytearray(len(values) + 1)
        buf[0] = (reg << 1) & 0x7E
        for i in range(len(values)):
            buf[i + 1] = values[i] & 0xFF
        self.cs.value(0)
        self.spi.write(buf)
        self.cs.value(1)

    def _read_reg(self, reg):
        self.cs.value(0)
        self.spi.write(bytes([((reg << 1) & 0x7E) | 0x80]))
        value = self.spi.read(1)[0]
        self.cs.value(1)
        return value

    def _read_reg_multi(self, reg, count, rx_align=0):
        # MFRC522 requires the address byte to be sent again for every data
        # byte when reading more than one byte (same as Arduino PCD_ReadRegister).
        # A single spi.read(count) would return 0x00 from the second byte on.
        values = []
        for _ in range(count):
            values.append(self._read_reg(reg))
        if rx_align and values:
            mask = (0xFF << rx_align) & 0xFF
            values[0] &= mask
        return values

    def _set_reg_bit_mask(self, reg, mask):
        self._write_reg(reg, self._read_reg(reg) | mask)

    def _clear_reg_bit_mask(self, reg, mask):
        self._write_reg(reg, self._read_reg(reg) & (~mask))

    # ------------------------------------------------------------------
    # CRC_A (ISO/IEC 14443-3), same result as the on-chip CalcCRC command.
    # Returns [low byte, high byte].
    # ------------------------------------------------------------------
    @staticmethod
    def _calculate_crc_sw(data):
        crc = 0x6363
        for b in data:
            b = b ^ (crc & 0xFF)
            b = (b ^ ((b << 4) & 0xFF)) & 0xFF
            crc = ((crc >> 8) ^ (b << 8) ^ (b << 3) ^ (b >> 4)) & 0xFFFF
        return [crc & 0xFF, (crc >> 8) & 0xFF]

    # ------------------------------------------------------------------
    # Chip control
    # ------------------------------------------------------------------
    def PCD_Init(self):
        self.cs.value(1)
        if self.rst is not None:
            # Hard reset: hold RST low for 10 ms, then wait 50 ms for the
            # oscillator to stabilize (same sequence as the Arduino library).
            self.rst.value(0)
            sleep_ms(10)
            self.rst.value(1)
            sleep_ms(50)
        self.PCD_Reset()

        # Register values identical to the Arduino PCD_Init().
        self._write_reg(self.TxModeReg, 0x00)
        self._write_reg(self.RxModeReg, 0x00)
        self._write_reg(self.ModWidthReg, 0x26)
        self._write_reg(self.TModeReg, 0x80)
        self._write_reg(self.TPrescalerReg, 0xA9)
        self._write_reg(self.TReloadRegH, 0x03)
        self._write_reg(self.TReloadRegL, 0xE8)
        self._write_reg(self.TxASKReg, 0x40)
        self._write_reg(self.ModeReg, 0x3D)
        self.PCD_AntennaOn()

    def PCD_Reset(self):
        self._write_reg(self.CommandReg, self.PCD_SoftReset)
        count = 0
        while True:
            sleep_ms(50)
            if not (self._read_reg(self.CommandReg) & 0x10):
                break
            count += 1
            if count >= 3:
                break

    def PCD_AntennaOn(self):
        value = self._read_reg(self.TxControlReg)
        if (value & 0x03) != 0x03:
            self._write_reg(self.TxControlReg, value | 0x03)

    def PCD_AntennaOff(self):
        self._clear_reg_bit_mask(self.TxControlReg, 0x03)

    def PCD_GetAntennaGain(self):
        return self._read_reg(self.RFCfgReg) & (0x07 << 4)

    def PCD_SetAntennaGain(self, mask):
        if self.PCD_GetAntennaGain() != mask:
            self._clear_reg_bit_mask(self.RFCfgReg, 0x07 << 4)
            self._set_reg_bit_mask(self.RFCfgReg, mask & (0x07 << 4))

    def PCD_GetVersion(self):
        return self._read_reg(self.VersionReg)

    def PCD_DumpVersionToSerial(self):
        v = self._read_reg(self.VersionReg)
        names = {
            0x88: "= clone (FM17522)",
            0x90: "= v0.0",
            0x91: "= v1.0",
            0x92: "= v2.0",
            0x12: "= clone chip (usable)",
        }
        print("Firmware Version: 0x%02X %s" % (v, names.get(v, "= (unknown)")))
        if v == 0x00 or v == 0xFF:
            print("WARNING: Communication failure, is the MFRC522 properly connected?")

    # ------------------------------------------------------------------
    # Communication with PICCs
    # ------------------------------------------------------------------
    def _communicate_with_picc(self, command, wait_irq, send_data,
                               tx_last_bits=0, rx_align=0, check_crc=False):
        """Returns (status, back_data, valid_bits)."""
        bit_framing = (rx_align << 4) + tx_last_bits
        self._write_reg(self.CommandReg, self.PCD_Idle)
        self._write_reg(self.ComIrqReg, 0x7F)
        self._write_reg(self.FIFOLevelReg, 0x80)
        if send_data:
            self._write_reg_multi(self.FIFODataReg, send_data)
        self._write_reg(self.BitFramingReg, bit_framing)
        self._write_reg(self.CommandReg, command)
        if command == self.PCD_Transceive:
            self._set_reg_bit_mask(self.BitFramingReg, 0x80)

        deadline = ticks_add(ticks_ms(), 36)
        completed = False
        while True:
            n = self._read_reg(self.ComIrqReg)
            if n & wait_irq:
                completed = True
                break
            if n & 0x01:  # TimerIRq: no response
                return self.STATUS_TIMEOUT, [], 0
            if ticks_diff(ticks_ms(), deadline) >= 0:
                break
        if not completed:
            return self.STATUS_TIMEOUT, [], 0

        error_reg = self._read_reg(self.ErrorReg)
        if error_reg & 0x13:  # BufferOvfl | ParityErr | ProtocolErr
            return self.STATUS_ERROR, [], 0

        fifo_level = self._read_reg(self.FIFOLevelReg)
        back = self._read_reg_multi(self.FIFODataReg, fifo_level, rx_align)
        valid_bits = self._read_reg(self.ControlReg) & 0x07

        if error_reg & 0x08:  # CollErr
            return self.STATUS_COLLISION, back, valid_bits

        if check_crc:
            if len(back) == 1 and valid_bits == 4:
                return self.STATUS_MIFARE_NACK, back, valid_bits
            if len(back) < 2 or valid_bits != 0:
                return self.STATUS_CRC_WRONG, back, valid_bits
            crc = self._calculate_crc_sw(back[:-2])
            if back[-2] != crc[0] or back[-1] != crc[1]:
                return self.STATUS_CRC_WRONG, back, valid_bits

        return self.STATUS_OK, back, valid_bits

    def PCD_TransceiveData(self, send_data, tx_last_bits=0, rx_align=0, check_crc=False):
        return self._communicate_with_picc(self.PCD_Transceive, 0x30, send_data,
                                           tx_last_bits=tx_last_bits,
                                           rx_align=rx_align,
                                           check_crc=check_crc)

    def _picc_reqa_or_wupa(self, command):
        self._clear_reg_bit_mask(self.CollReg, 0x80)
        status, back, valid_bits = self.PCD_TransceiveData([command], tx_last_bits=7)
        if status != self.STATUS_OK:
            return status, []
        if len(back) != 2 or valid_bits != 0:
            return self.STATUS_ERROR, back
        return self.STATUS_OK, back

    def PICC_RequestA(self):
        return self._picc_reqa_or_wupa(self.PICC_CMD_REQA)

    def PICC_WakeupA(self):
        return self._picc_reqa_or_wupa(self.PICC_CMD_WUPA)

    def PICC_Select(self, uid=None, valid_bits=0):
        if uid is None:
            uid = self.uid
        if valid_bits > 80:
            return self.STATUS_INVALID
        self._clear_reg_bit_mask(self.CollReg, 0x80)

        uid_complete = False
        cascade_level = 1
        buffer = [0] * 9
        response = []
        tx_last_bits = 0
        while not uid_complete:
            if cascade_level == 1:
                buffer[0] = self.PICC_CMD_SEL_CL1
                uid_index = 0
                use_cascade_tag = valid_bits and uid.size > 4
            elif cascade_level == 2:
                buffer[0] = self.PICC_CMD_SEL_CL2
                uid_index = 3
                use_cascade_tag = valid_bits and uid.size > 7
            else:
                buffer[0] = self.PICC_CMD_SEL_CL3
                uid_index = 6
                use_cascade_tag = False

            current_level_known_bits = valid_bits - (8 * uid_index)
            if current_level_known_bits < 0:
                current_level_known_bits = 0

            index = 2
            if use_cascade_tag:
                buffer[index] = self.PICC_CMD_CT
                index += 1
            bytes_to_copy = current_level_known_bits // 8
            if current_level_known_bits % 8:
                bytes_to_copy += 1
            if bytes_to_copy:
                max_bytes = 3 if use_cascade_tag else 4
                if bytes_to_copy > max_bytes:
                    bytes_to_copy = max_bytes
                for count in range(bytes_to_copy):
                    buffer[index] = uid.uid_byte[uid_index + count]
                    index += 1
            if use_cascade_tag:
                current_level_known_bits += 8

            select_done = False
            while not select_done:
                if current_level_known_bits >= 32:
                    # SELECT
                    buffer[1] = 0x70
                    buffer[6] = buffer[2] ^ buffer[3] ^ buffer[4] ^ buffer[5]
                    crc = self._calculate_crc_sw(buffer[:7])
                    buffer[7] = crc[0]
                    buffer[8] = crc[1]
                    tx_last_bits = 0
                    buffer_used = 9
                    resp_start = 6
                    resp_capacity = 3
                else:
                    # ANTICOLLISION
                    tx_last_bits = current_level_known_bits % 8
                    count = current_level_known_bits // 8
                    index = 2 + count
                    buffer[1] = (index << 4) + tx_last_bits
                    buffer_used = index + (1 if tx_last_bits else 0)
                    resp_start = index
                    resp_capacity = 9 - index

                rx_align = tx_last_bits
                self._write_reg(self.BitFramingReg, (rx_align << 4) + tx_last_bits)
                status, back, valid_bits_now = self.PCD_TransceiveData(
                    buffer[:buffer_used], tx_last_bits=tx_last_bits, rx_align=rx_align)
                tx_last_bits = valid_bits_now

                if status == self.STATUS_COLLISION:
                    coll = self._read_reg(self.CollReg)
                    if coll & 0x20:
                        return self.STATUS_COLLISION
                    collision_pos = coll & 0x1F
                    if collision_pos == 0:
                        collision_pos = 32
                    if collision_pos <= current_level_known_bits:
                        return self.STATUS_INTERNAL_ERROR
                    current_level_known_bits = collision_pos
                    bit_in_byte = current_level_known_bits % 8
                    check_bit = (current_level_known_bits - 1) % 8
                    idx = 1 + (current_level_known_bits // 8) + (1 if bit_in_byte else 0)
                    buffer[idx] |= (1 << check_bit)
                elif status != self.STATUS_OK:
                    return status
                else:
                    if len(back) > resp_capacity:
                        return self.STATUS_NO_ROOM
                    if current_level_known_bits >= 32:
                        response = list(back)
                        select_done = True
                    else:
                        for i in range(len(back)):
                            buffer[resp_start + i] = back[i]
                        current_level_known_bits = 32

            # Copy the UID bytes of this cascade level from buffer to uid.
            if buffer[2] == self.PICC_CMD_CT:
                src = 3
                ncopy = 3
            else:
                src = 2
                ncopy = 4
            for count in range(ncopy):
                uid.uid_byte[uid_index + count] = buffer[src + count]

            if len(response) != 3 or tx_last_bits != 0:
                return self.STATUS_ERROR
            crc = self._calculate_crc_sw([response[0]])
            if crc[0] != response[1] or crc[1] != response[2]:
                return self.STATUS_CRC_WRONG
            if response[0] & 0x04:  # cascade bit
                cascade_level += 1
            else:
                uid_complete = True
                uid.sak = response[0]

        uid.size = 3 * cascade_level + 1
        return self.STATUS_OK

    def PICC_HaltA(self):
        buf = [self.PICC_CMD_HLTA, 0x00]
        buf += self._calculate_crc_sw(buf)
        status, back, valid_bits = self.PCD_TransceiveData(buf)
        if status == self.STATUS_TIMEOUT:
            return self.STATUS_OK
        if status == self.STATUS_OK:
            return self.STATUS_ERROR
        return status

    # ------------------------------------------------------------------
    # MIFARE Classic
    # ------------------------------------------------------------------
    def PCD_Authenticate(self, command, block_addr, key, uid=None):
        if uid is None:
            uid = self.uid
        send = [command & 0xFF, block_addr & 0xFF]
        for i in range(6):
            send.append(key[i] & 0xFF)
        base = uid.size - 4
        for i in range(4):
            send.append(uid.uid_byte[base + i] & 0xFF)
        status, back, valid_bits = self._communicate_with_picc(
            self.PCD_MFAuthent, 0x10, send)
        return status

    def PCD_StopCrypto1(self):
        self._clear_reg_bit_mask(self.Status2Reg, 0x08)

    def MIFARE_Read(self, block_addr):
        buf = [self.PICC_CMD_MF_READ, block_addr & 0xFF]
        buf += self._calculate_crc_sw(buf)
        status, back, valid_bits = self.PCD_TransceiveData(buf, check_crc=True)
        return status, back

    def MIFARE_Write(self, block_addr, data):
        if data is None or len(data) < 16:
            return self.STATUS_INVALID
        status = self._mifare_transceive([self.PICC_CMD_MF_WRITE, block_addr & 0xFF])
        if status != self.STATUS_OK:
            return status
        return self._mifare_transceive(list(data[:16]))

    def _mifare_transceive(self, send_data, accept_timeout=False):
        if send_data is None or len(send_data) > 16:
            return self.STATUS_INVALID
        cmd = list(send_data)
        cmd += self._calculate_crc_sw(cmd)
        status, back, valid_bits = self._communicate_with_picc(
            self.PCD_Transceive, 0x30, cmd)
        if accept_timeout and status == self.STATUS_TIMEOUT:
            return self.STATUS_OK
        if status != self.STATUS_OK:
            return status
        if len(back) != 1 or valid_bits != 4:
            return self.STATUS_ERROR
        if back[0] != self.MF_ACK:
            return self.STATUS_MIFARE_NACK
        return self.STATUS_OK

    # ------------------------------------------------------------------
    # Convenience functions
    # ------------------------------------------------------------------
    def PICC_IsNewCardPresent(self):
        self._write_reg(self.TxModeReg, 0x00)
        self._write_reg(self.RxModeReg, 0x00)
        self._write_reg(self.ModWidthReg, 0x26)
        status, atqa = self.PICC_RequestA()
        return status == self.STATUS_OK or status == self.STATUS_COLLISION

    def PICC_ReadCardSerial(self):
        return self.PICC_Select(self.uid) == self.STATUS_OK

    def GetStatusCodeName(self, code):
        names = {
            self.STATUS_OK: "Success.",
            self.STATUS_ERROR: "Error in communication.",
            self.STATUS_COLLISION: "Collision detected.",
            self.STATUS_TIMEOUT: "Timeout in communication.",
            self.STATUS_NO_ROOM: "A buffer is not big enough.",
            self.STATUS_INTERNAL_ERROR: "Internal error in the code. Should not happen.",
            self.STATUS_INVALID: "Invalid argument.",
            self.STATUS_CRC_WRONG: "The CRC_A does not match.",
            self.STATUS_MIFARE_NACK: "A MIFARE PICC responded with NAK.",
        }
        return names.get(code, "Unknown error")

    def PICC_GetType(self, sak):
        sak = sak & 0x7F
        if sak == 0x04:
            return self.PICC_TYPE_NOT_COMPLETE
        if sak == 0x09:
            return self.PICC_TYPE_MIFARE_MINI
        if sak == 0x08:
            return self.PICC_TYPE_MIFARE_1K
        if sak == 0x18:
            return self.PICC_TYPE_MIFARE_4K
        if sak == 0x00:
            return self.PICC_TYPE_MIFARE_UL
        if sak == 0x10 or sak == 0x11:
            return self.PICC_TYPE_MIFARE_PLUS
        if sak == 0x01:
            return self.PICC_TYPE_TNP3XXX
        if sak == 0x20:
            return self.PICC_TYPE_ISO_14443_4
        if sak == 0x40:
            return self.PICC_TYPE_ISO_18092
        return self.PICC_TYPE_UNKNOWN

    def PICC_GetTypeName(self, picc_type):
        names = {
            self.PICC_TYPE_ISO_14443_4: "PICC compliant with ISO/IEC 14443-4",
            self.PICC_TYPE_ISO_18092: "PICC compliant with ISO/IEC 18092 (NFC)",
            self.PICC_TYPE_MIFARE_MINI: "MIFARE Mini, 320 bytes",
            self.PICC_TYPE_MIFARE_1K: "MIFARE 1KB",
            self.PICC_TYPE_MIFARE_4K: "MIFARE 4KB",
            self.PICC_TYPE_MIFARE_UL: "MIFARE Ultralight or Ultralight C",
            self.PICC_TYPE_MIFARE_PLUS: "MIFARE Plus",
            self.PICC_TYPE_MIFARE_DESFIRE: "MIFARE DESFire",
            self.PICC_TYPE_TNP3XXX: "MIFARE TNP3XXX",
            self.PICC_TYPE_NOT_COMPLETE: "SAK indicates UID is not complete.",
        }
        return names.get(picc_type, "Unknown type")

    def PICC_DumpDetailsToSerial(self, uid=None):
        if uid is None:
            uid = self.uid
        s = "Card UID:"
        for i in range(uid.size):
            s += " %02X" % uid.uid_byte[i]
        print(s)
        print("Card SAK: %02X" % uid.sak)
        print("PICC type: " + self.PICC_GetTypeName(self.PICC_GetType(uid.sak)))


# ----------------------------------------------------------------------
# Simple high level interface used by the kit lessons.
# read() / write() use blocks 8, 9 and 10 of the card.
# ----------------------------------------------------------------------
class SimpleMFRC522:
    KEY = [0xFF] * 6
    BLOCK_ADDRS = [8, 9, 10]

    def __init__(self, spi_id=0, sck=18, mosi=19, miso=16, cs=17, rst=9,
                 baudrate=1000000):
        spi = SPI(spi_id, baudrate=baudrate, polarity=0, phase=0,
                  sck=Pin(sck), mosi=Pin(mosi), miso=Pin(miso))
        cs_pin = Pin(cs, Pin.OUT, value=1)
        rst_pin = Pin(rst, Pin.OUT, value=1) if rst is not None else None
        self.reader = MFRC522(spi, cs_pin, rst_pin)
        self.reader.PCD_Init()

    def _select(self):
        present = self.reader.PICC_IsNewCardPresent()
        if not present:
            # A card that was halted by a previous read/write does not answer
            # REQA; use WUPA to wake it up again.
            status, atqa = self.reader.PICC_WakeupA()
            present = (status == self.reader.STATUS_OK)
        if not present:
            return None
        if not self.reader.PICC_ReadCardSerial():
            return None
        return self.uid_to_string(self.reader.uid)

    def uid_to_string(self, uid):
        s = ""
        for i in range(uid.size):
            if i:
                s += " "
            s += "%02X" % uid.uid_byte[i]
        return s

    def uid_to_num(self, uid):
        n = 0
        count = uid.size if uid.size < 5 else 5
        for i in range(count):
            n = n * 256 + uid.uid_byte[i]
        return n

    def read_id(self):
        id_ = self.read_id_no_block()
        while not id_:
            id_ = self.read_id_no_block()
        return id_

    def read_id_no_block(self):
        id_ = self._select()
        if not id_:
            return None
        self.reader.PCD_StopCrypto1()
        return self.uid_to_num(self.reader.uid)

    def read(self):
        id_, text = self.read_no_block()
        while not id_:
            id_, text = self.read_no_block()
        return id_, text

    def read_no_block(self):
        id_ = self._select()
        if not id_:
            return None, None
        text_read = ""
        for block_addr in self.BLOCK_ADDRS:
            status = self.reader.PCD_Authenticate(
                self.reader.PICC_CMD_MF_AUTH_KEY_A, block_addr, self.KEY, self.reader.uid)
            if status != self.reader.STATUS_OK:
                print("Authentication error: " + self.reader.GetStatusCodeName(status))
                self.reader.PCD_StopCrypto1()
                return None, None
            status, block = self.reader.MIFARE_Read(block_addr)
            if status != self.reader.STATUS_OK:
                print("Error reading block %d: %s" %
                      (block_addr, self.reader.GetStatusCodeName(status)))
                break
            for value in block[:16]:
                text_read += chr(value)
        self.reader.PICC_HaltA()
        self.reader.PCD_StopCrypto1()
        return id_, text_read

    def write(self, text):
        id_, text_in = self.write_no_block(text)
        while not id_:
            id_, text_in = self.write_no_block(text)
        return id_, text_in

    def write_no_block(self, text):
        id_ = self._select()
        if not id_:
            return None, None
        print("Card detected %s" % id_)
        if len(text) > 48:
            text = text[:48]
        text = text + " " * (48 - len(text))
        data = text.encode("ascii")
        i = 0
        for block_addr in self.BLOCK_ADDRS:
            status = self.reader.PCD_Authenticate(
                self.reader.PICC_CMD_MF_AUTH_KEY_A, block_addr, self.KEY, self.reader.uid)
            if status != self.reader.STATUS_OK:
                print("Authentication error: " + self.reader.GetStatusCodeName(status))
                self.reader.PCD_StopCrypto1()
                return None, None
            status = self.reader.MIFARE_Write(block_addr, data[i * 16:(i + 1) * 16])
            if status != self.reader.STATUS_OK:
                print("Error writing block %d: %s" %
                      (block_addr, self.reader.GetStatusCodeName(status)))
                self.reader.PCD_StopCrypto1()
                return None, None
            i += 1
        self.reader.PICC_HaltA()
        self.reader.PCD_StopCrypto1()
        return id_, text
