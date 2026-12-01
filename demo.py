"""Usage: python demo.py (offline; no third-party dependencies)."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / 'src'))
from ethercat_can_demo import CANFrame, SequenceMonitor
from ethercat_can_demo.workflow import MockPysoemWorkflow

requests = {
    0: CANFrame(0x101, bytes.fromhex('01 02 03')),
    2: CANFrame(0x1ABCDE, bytes.fromhex('10 20'), extended=True),
}
with MockPysoemWorkflow() as session:
    replies, wkc = session.exchange(requests, sequence=42)
    monitor = SequenceMonitor()
    print('BACKEND: offline MockMaster (no NIC/hardware)')
    print('PROCESS IMAGE: 4 channels x 24 bytes = 96 bytes')
    print(f'WORKING COUNTER: mock {wkc}/{session.master.expected_wkc}')
    for item in replies:
        print(f'RX ch={item.channel} id=0x{item.frame.arbitration_id:X} '
              f'extended={item.frame.extended} '
              f'payload={item.frame.data.hex(" ").upper()} '
              f'seq={item.sequence} fresh={monitor.is_new(item)}')
