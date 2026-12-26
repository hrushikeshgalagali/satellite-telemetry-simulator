import unittest
from telemetry import Packet,Supervisor
class Test(unittest.TestCase):
    def test_crc(self):
        b=Packet(1,7900,-10,0).encode()
        self.assertEqual(Packet.decode(b).temp_tenths,-10)
        with self.assertRaises(ValueError): Packet.decode(bytes([b[0]^1])+b[1:])
    def test_recovery(self):
        s=Supervisor()
        for i in range(3): s.ingest(Packet(i,7900,250,0).encode(),i)
        self.assertEqual(s.state,"NOMINAL")
        self.assertEqual(s.ingest(Packet(3,6000,250,0).encode(),3),"SAFE")
        for i in range(4,7): s.ingest(Packet(i,7900,250,0).encode(),i)
        self.assertEqual(s.state,"NOMINAL")
        self.assertEqual(s.poll(3000),"SAFE")
    def test_gap_wrap(self):
        s=Supervisor()
        for i in (65534,65535,0): s.ingest(Packet(i,7900,250,0).encode(),i if i else 65536)
        self.assertEqual(s.state,"NOMINAL")
        self.assertEqual(s.ingest(Packet(2,7900,250,0).encode(),65537),"SAFE")
if __name__=="__main__":unittest.main()
