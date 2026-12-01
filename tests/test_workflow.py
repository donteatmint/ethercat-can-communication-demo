import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from ethercat_can_demo import CANFrame
from ethercat_can_demo.mock_pysoem import MockMaster, INIT_STATE, OP_STATE
from ethercat_can_demo.workflow import MockPysoemWorkflow, DemoExchangeError

class TestMockWorkflow(unittest.TestCase):
    def test_successful_exchange(self):
        with MockPysoemWorkflow() as gateway:
            output,wkc = gateway.exchange({0:CANFrame(0x100,b'\x20')})
            self.assertEqual(wkc,3)
            self.assertEqual(output[0].frame.data, b'\xac\x20')
            self.assertEqual(gateway.master.state,OP_STATE)
        self.assertFalse(gateway.master.is_open)
        self.assertEqual(gateway.master.state,INIT_STATE)
    def test_empty_cycle(self):
        with MockPysoemWorkflow() as gateway:
            output,wkc = gateway.exchange({})
            self.assertEqual(output, [])
            self.assertEqual(wkc,3)
    def test_exchange_without_open(self):
        with self.assertRaises(DemoExchangeError):MockPysoemWorkflow().exchange({})
    def test_bad_wkc_closes(self):
        gateway=MockPysoemWorkflow(MockMaster(bad_wkc=True))
        gateway.start()
        with self.assertRaisesRegex(DemoExchangeError,'WKC'):
            gateway.exchange({0:CANFrame(1,b'')})
        self.assertFalse(gateway.master.is_open)
    def test_op_refused(self):
        gateway=MockPysoemWorkflow(MockMaster(refuse_op=True))
        with self.assertRaisesRegex(DemoExchangeError,'OP not reached'):gateway.start()
        self.assertFalse(gateway.master.is_open)
    def test_refuses_real_master(self):
        with self.assertRaises(TypeError):MockPysoemWorkflow(master=object())
    def test_mock_open_restricts_interface(self):
        with self.assertRaises(ValueError):MockMaster().open('eth0')
    def test_op_lost_after_start(self):
        gateway=MockPysoemWorkflow()
        gateway.start()
        gateway.master.state=INIT_STATE
        with self.assertRaises(DemoExchangeError):gateway.exchange({})
        self.assertFalse(gateway.master.is_open)
    def test_sequence_increases(self):
        with MockPysoemWorkflow() as gateway:
            r1,_=gateway.exchange({1:CANFrame(1,b'')})
            r2,_=gateway.exchange({1:CANFrame(1,b'')})
            self.assertEqual((r2[0].sequence-r1[0].sequence),1)
    def test_input_malformed_cleanup(self):
        with MockPysoemWorkflow() as gateway:
            with self.assertRaises(ValueError):gateway.exchange({9:CANFrame(1,b'')})
            self.assertFalse(gateway.master.is_open)

if __name__=='__main__':unittest.main()
