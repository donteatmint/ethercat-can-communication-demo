"""A PySOEM API walk-through, deliberately typed to require MockMaster.

This is a conceptual training demonstration rather than a driver. To build a
physical adapter, a qualified engineer must write a *separate* implementation
against the real slave's reviewed ESI, PDO schema, watchdogs, and safety needs.
"""
from __future__ import annotations
from .mock_pysoem import MockMaster, SAFEOP_STATE, OP_STATE, INIT_STATE
from .pdo import SlotCodec, CANFrame, DecodedFrame

class DemoExchangeError(RuntimeError):
    pass

class MockPysoemWorkflow:
    def __init__(self, master: MockMaster | None = None):
        if master is not None and type(master) is not MockMaster:
            raise TypeError('Only the offline MockMaster is supported')
        self.master = master or MockMaster()
        self.codec = SlotCodec()
        self._ready = False

    def start(self) -> None:
        try:
            self.master.open('mock0')
            if self.master.config_init() != 1:
                raise DemoExchangeError('Expected one simulated slave')
            self.master.config_map()
            if self.master.state_check(SAFEOP_STATE) != SAFEOP_STATE:
                raise DemoExchangeError('SAFEOP not reached')
            self.master.slaves[0].output = self.codec.encode({})
            self.master.send_processdata()
            self.master.receive_processdata()
            self.master.state = OP_STATE
            self.master.write_state()
            if self.master.state_check(OP_STATE) != OP_STATE:
                raise DemoExchangeError('OP not reached')
            self._ready = True
        except Exception:
            self.stop()
            raise

    def exchange(self, frames: dict[int, CANFrame], sequence: int = 0) -> tuple[list[DecodedFrame], int]:
        if not self._ready: raise DemoExchangeError('Offline session is not active')
        try:
            if self.master.state_check(OP_STATE) != OP_STATE:
                raise DemoExchangeError('OP state lost')
            self.master.slaves[0].output = self.codec.encode(frames, sequence=sequence)
            self.master.send_processdata()
            wkc = self.master.receive_processdata(timeout=50_000)
            if wkc < self.master.expected_wkc:
                raise DemoExchangeError('Mock WKC lower than expected')
            return self.codec.decode(self.master.slaves[0].input), wkc
        except Exception:
            self.stop()
            raise

    def stop(self) -> None:
        self._ready = False
        self.master.state = INIT_STATE
        self.master.write_state()
        self.master.close()

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *_):
        self.stop()
