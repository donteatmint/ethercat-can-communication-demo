"""An ORIGINAL, hypothetical process-data layout. NOT a vendor-specific PDO.

Each of four 24-byte slots:
    bytes 0..3  CAN identifier, unsigned big endian
    byte 4      classical CAN data length (0..8)
    byte 5      bit 0: extended ID, bit 1: slot valid
    bytes 6..13 payload, zero-padded to eight bytes
    bytes 14..15 monotonically incremented sequence, unsigned big endian
    bytes 16..23 reserved, zero

This layout is intentionally NOT compatible with any known gateway firmware.
"""
from __future__ import annotations
from dataclasses import dataclass

CHANNELS = 4
SLOT_SIZE = 24
PDO_SIZE = CHANNELS * SLOT_SIZE
VALID_FLAG = 0x02
EXT_FLAG = 0x01

class ProtocolError(ValueError):
    pass

@dataclass(frozen=True)
class CANFrame:
    arbitration_id: int
    data: bytes
    extended: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.arbitration_id, int):
            raise ProtocolError("CAN identifier must be an integer")
        max_id = 0x1FFFFFFF if self.extended else 0x7FF
        if not 0 <= self.arbitration_id <= max_id:
            raise ProtocolError("Invalid CAN arbitration identifier")
        if not isinstance(self.data, bytes) or len(self.data) > 8:
            raise ProtocolError("Only classic CAN payloads (0..8 bytes) are supported")

@dataclass(frozen=True)
class DecodedFrame:
    channel: int
    frame: CANFrame
    sequence: int

class SlotCodec:
    """Serialize generic CAN messages into an illustrative EtherCAT process image."""

    def encode(self, frames: dict[int, CANFrame], *, sequence: int = 0) -> bytes:
        if not 0 <= sequence <= 0xFFFF:
            raise ProtocolError("Sequence must be a 16-bit unsigned integer")
        buf = bytearray(PDO_SIZE)
        for channel, frame in frames.items():
            if not isinstance(channel, int) or not 0 <= channel < CHANNELS:
                raise ProtocolError("Channel must be 0..3")
            if not isinstance(frame, CANFrame):
                raise ProtocolError("Value must be a CANFrame")
            pos = channel * SLOT_SIZE
            buf[pos:pos+4] = frame.arbitration_id.to_bytes(4, 'big')
            buf[pos+4] = len(frame.data)
            buf[pos+5] = VALID_FLAG | (EXT_FLAG if frame.extended else 0)
            buf[pos+6:pos+6+len(frame.data)] = frame.data
            buf[pos+14:pos+16] = sequence.to_bytes(2, 'big')
        return bytes(buf)

    def decode(self, pdo: bytes) -> list[DecodedFrame]:
        if not isinstance(pdo, bytes) or len(pdo) != PDO_SIZE:
            raise ProtocolError(f"PDO must be exactly {PDO_SIZE} bytes")
        decoded: list[DecodedFrame] = []
        for channel in range(CHANNELS):
            pos = channel * SLOT_SIZE
            flags = pdo[pos+5]
            if flags & ~(VALID_FLAG | EXT_FLAG):
                raise ProtocolError("Unknown flags in PDO slot")
            if not flags & VALID_FLAG:
                if any(pdo[pos:pos+SLOT_SIZE]):
                    raise ProtocolError("Invalid inactive slot contains data")
                continue
            dlc = pdo[pos+4]
            if dlc > 8:
                raise ProtocolError("Classic CAN DLC must not exceed 8")
            extended = bool(flags & EXT_FLAG)
            msg = CANFrame(int.from_bytes(pdo[pos:pos+4], 'big'),
                           pdo[pos+6:pos+6+dlc], extended)
            if any(pdo[pos+6+dlc:pos+14]) or any(pdo[pos+16:pos+SLOT_SIZE]):
                raise ProtocolError("Nonzero padding or reserved field")
            sequence = int.from_bytes(pdo[pos+14:pos+16], 'big')
            decoded.append(DecodedFrame(channel, msg, sequence))
        return decoded

class SequenceMonitor:
    """Detect repeated or older per-channel frames, including 16-bit wraparound."""
    def __init__(self) -> None:
        self._last: dict[int, int] = {}

    def is_new(self, item: DecodedFrame) -> bool:
        previous = self._last.get(item.channel)
        if previous is None:
            self._last[item.channel] = item.sequence
            return True
        delta = (item.sequence - previous) & 0xFFFF
        if 0 < delta < 0x8000:
            self._last[item.channel] = item.sequence
            return True
        return False
