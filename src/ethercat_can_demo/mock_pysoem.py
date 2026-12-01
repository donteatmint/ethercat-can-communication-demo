"""Offline-only PySOEM-shaped stand-in. Never opens a NIC or communicates with hardware."""
from __future__ import annotations
from .pdo import SlotCodec, CANFrame, PDO_SIZE

INIT_STATE, PREOP_STATE, SAFEOP_STATE, OP_STATE = 1, 2, 4, 8

class MockSlave:
    name = "SIMULATED_GATEWAY"
    man = 0xABCD0001  # fictitious identifiers
    id = 0x00000042
    rev = 1
    def __init__(self) -> None:
        self.output = bytes(PDO_SIZE)
        self.input = bytes(PDO_SIZE)

class MockMaster:
    """Minimal API facsimile for showing state machine and WKC checks."""
    def __init__(self, *, bad_wkc: bool = False, refuse_op: bool = False) -> None:
        self.slaves = [MockSlave()]
        self.state = INIT_STATE
        self.expected_wkc = 3  # an arbitrary example, NOT a hardware measurement
        self.bad_wkc = bad_wkc
        self.refuse_op = refuse_op
        self.is_open = False
        self.configured = False
        self._sent = False
        self._counter = 0
        self._codec = SlotCodec()

    def open(self, iface: str) -> None:
        if iface != 'mock0':
            raise ValueError("This demo only supports the synthetic 'mock0' interface")
        self.is_open = True

    def config_init(self) -> int:
        if not self.is_open: raise RuntimeError("Not opened")
        self.state = PREOP_STATE
        return len(self.slaves)

    def config_map(self) -> int:
        if self.state != PREOP_STATE: raise RuntimeError("Wrong state")
        self.configured = True
        self.state = SAFEOP_STATE
        return PDO_SIZE * 2

    def state_check(self, state: int, timeout: int = 50_000) -> int:
        if not self.configured: return self.state
        if self.refuse_op and state == OP_STATE: return SAFEOP_STATE
        return self.state

    def write_state(self) -> int:
        if self.refuse_op and self.state == OP_STATE:
            self.state = SAFEOP_STATE
        return 1

    def send_processdata(self) -> int:
        if not self.configured: raise RuntimeError("PDO is not configured")
        self._sent = True
        return 1

    def receive_processdata(self, timeout: int = 50_000) -> int:
        if not self._sent: return 0
        self._sent = False
        self._counter = (self._counter + 1) & 0xFFFF
        received = self._codec.decode(self.slaves[0].output)
        replies = {item.channel: CANFrame(item.frame.arbitration_id,
                                         b'\xAC' + item.frame.data[:7], item.frame.extended)
                   for item in received}
        self.slaves[0].input = self._codec.encode(replies, sequence=self._counter)
        return self.expected_wkc - 1 if self.bad_wkc else self.expected_wkc

    def close(self) -> None:
        self.is_open = False
        self.configured = False
        self.state = INIT_STATE
