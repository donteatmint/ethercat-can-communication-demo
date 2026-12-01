import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from ethercat_can_demo import CANFrame, SlotCodec, SequenceMonitor, DecodedFrame, ProtocolError
from ethercat_can_demo.pdo import PDO_SIZE, SLOT_SIZE

class TestCanFrames(unittest.TestCase):
    def test_standard(self):
        self.assertEqual(CANFrame(0x7ff, b'12345678').data, b'12345678')
    def test_standard_id_too_large(self):
        with self.assertRaises(ProtocolError): CANFrame(0x800, b'')
    def test_extended_id_max(self):
        self.assertTrue(CANFrame(0x1fffffff, b'', True).extended)
    def test_extended_id_invalid(self):
        with self.assertRaises(ProtocolError): CANFrame(0x20000000, b'', True)
    def test_negative_id_invalid(self):
        with self.assertRaises(ProtocolError): CANFrame(-1, b'')
    def test_payload_too_long(self):
        with self.assertRaises(ProtocolError): CANFrame(0x123, b'123456789')
    def test_no_canfd(self):
        with self.assertRaises(ProtocolError): CANFrame(0x123, bytearray(b'abc'))

class TestPdoCodec(unittest.TestCase):
    def setUp(self): self.codec = SlotCodec()
    def test_empty(self):
        raw=self.codec.encode({})
        self.assertEqual(raw,bytes(PDO_SIZE))
        self.assertEqual(self.codec.decode(raw), [])
    def test_standard_roundtrip(self):
        frame=CANFrame(0x123,b'12345678')
        items=self.codec.decode(self.codec.encode({0:frame}, sequence=100))
        self.assertEqual((items[0].channel, items[0].frame, items[0].sequence),(0,frame,100))
    def test_extended_roundtrip(self):
        frame=CANFrame(0x100,b'\x00',extended=True)
        self.assertEqual(self.codec.decode(self.codec.encode({3:frame}))[0].frame,frame)
    def test_zero_can_id_valid(self):
        frame=CANFrame(0,b'')
        self.assertEqual(self.codec.decode(self.codec.encode({0:frame}))[0].frame, frame)
    def test_mixed(self):
        frames={0:CANFrame(0x121,b'A'), 2:CANFrame(0x132,b'B')}
        got=self.codec.decode(self.codec.encode(frames))
        self.assertEqual([x.channel for x in got],[0,2])
    def test_size(self): self.assertEqual(len(self.codec.encode({2:CANFrame(1,b'')})), 4*SLOT_SIZE)
    def test_invalid_channel(self):
        with self.assertRaises(ProtocolError): self.codec.encode({4:CANFrame(1,b'')})
    def test_invalid_sequence(self):
        with self.assertRaises(ProtocolError): self.codec.encode({},sequence=65536)
    def test_invalid_frame_value(self):
        with self.assertRaises(ProtocolError): self.codec.encode({0:'frame'})
    def test_length_corrupt(self):
        buf=bytearray(self.codec.encode({0:CANFrame(1,b'')}))
        buf[4]=9
        with self.assertRaises(ProtocolError):self.codec.decode(bytes(buf))
    def test_reserved_bits(self):
        buf=bytearray(self.codec.encode({0:CANFrame(1,b'')}))
        buf[5]=0x80
        with self.assertRaises(ProtocolError):self.codec.decode(bytes(buf))
    def test_nonzero_inactive_slot(self):
        buf=bytearray(self.codec.encode({}))
        buf[0]=1
        with self.assertRaises(ProtocolError):self.codec.decode(bytes(buf))
    def test_nonzero_payload_padding(self):
        buf=bytearray(self.codec.encode({0:CANFrame(1,b'')}))
        buf[6]=1
        with self.assertRaises(ProtocolError):self.codec.decode(bytes(buf))
    def test_nonzero_reserved_padding(self):
        buf=bytearray(self.codec.encode({0:CANFrame(1,b'')}))
        buf[17]=1
        with self.assertRaises(ProtocolError):self.codec.decode(bytes(buf))
    def test_wrong_length(self):
        with self.assertRaises(ProtocolError):self.codec.decode(b'hello')
    def test_wrong_type(self):
        with self.assertRaises(ProtocolError):self.codec.decode(bytearray(PDO_SIZE))

class TestSequenceMonitor(unittest.TestCase):
    def make(self,channel,seq):return DecodedFrame(channel,CANFrame(1,b''),seq)
    def test_first_is_new(self):self.assertTrue(SequenceMonitor().is_new(self.make(0,3)))
    def test_repeat_is_old(self):
        mon=SequenceMonitor(); self.assertTrue(mon.is_new(self.make(0,3)))
        self.assertFalse(mon.is_new(self.make(0,3)))
    def test_forward(self):
        mon=SequenceMonitor(); mon.is_new(self.make(0,3))
        self.assertTrue(mon.is_new(self.make(0,4)))
    def test_reverse(self):
        mon=SequenceMonitor(); mon.is_new(self.make(0,4))
        self.assertFalse(mon.is_new(self.make(0,3)))
    def test_wrap(self):
        mon=SequenceMonitor(); mon.is_new(self.make(0,65535))
        self.assertTrue(mon.is_new(self.make(0,0)))
    def test_separate_channels(self):
        mon=SequenceMonitor(); self.assertTrue(mon.is_new(self.make(0,3)))
        self.assertTrue(mon.is_new(self.make(2,3)))

if __name__=='__main__':unittest.main()
