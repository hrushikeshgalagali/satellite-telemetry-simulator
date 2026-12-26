import unittest
from telemetry import Packet,HousekeepingV2,Supervisor,decode,seal

class Extended(unittest.TestCase):
    def test_v2_signed_roundtrip(self):
        p=HousekeepingV2(65535,7900,-1234,-50,7)
        self.assertEqual(decode(p.encode()),p)
    def test_crc_corruption_and_unknown_version(self):
        s=Supervisor()
        for i in range(3):s.ingest(Packet(i,7900,250,0).encode(),i)
        self.assertEqual(s.state,"NOMINAL")
        corrupted=bytearray(Packet(3,7900,250,0).encode());corrupted[4]^=1
        self.assertEqual(s.ingest(bytes(corrupted),3),"SAFE")
        self.assertEqual(s.last_seq,2);self.assertEqual(s.last_time,2)
        self.assertEqual(s.ingest(seal(bytes([99,0,0,0,0,0,0,0])),4),"SAFE")
        self.assertEqual(s.counters["invalid_packet"],2)
    def test_duplicate_replay_heartbeat(self):
        s=Supervisor()
        for i in range(3):s.ingest(Packet(i,7900,250,0).encode(),i)
        s.ingest(Packet(2,7900,250,0).encode(),1000)
        s.ingest(Packet(1,7900,250,0).encode(),1500)
        self.assertEqual(s.last_time,2)
        self.assertEqual(s.poll(2003),"SAFE")
        self.assertEqual(s.counters["duplicate_or_reordered"],2)
    def test_forward_gap_wrap(self):
        s=Supervisor()
        s.ingest(Packet(65534,7900,0,0).encode(),0);s.ingest(Packet(1,7900,0,0).encode(),100)
        self.assertEqual(s.counters["missing_packets"],2)
        self.assertEqual(s.last_seq,1);self.assertEqual(s.state,"SAFE")
    def test_operator_hold_recovery(self):
        s=Supervisor()
        for i in range(3):s.ingest(Packet(i,7900,250,0).encode(),i*100)
        s.command("hold_safe",300)
        for i in range(3,7):self.assertEqual(s.ingest(Packet(i,7900,250,0).encode(),i*100),"SAFE")
        s.command("release",700)
        for i in range(7,10):s.ingest(Packet(i,7900,250,0).encode(),i*100)
        self.assertEqual(s.state,"NOMINAL")
        with self.assertRaises(ValueError):s.command("unknown",1000)
    def test_v2_current_limit(self):
        s=Supervisor()
        self.assertEqual(s.ingest(HousekeepingV2(0,7900,2501,250,0).encode(),0),"SAFE")
        self.assertEqual(s.counters["health_limit"],1)
    def test_timeout_boundary_and_clock_reversal(self):
        s=Supervisor()
        for i in range(3):s.ingest(Packet(i,7900,250,0).encode(),i)
        self.assertEqual(s.poll(2002),"NOMINAL");self.assertEqual(s.poll(2003),"SAFE")
        with self.assertRaises(ValueError):s.poll(2000)
        with self.assertRaises(ValueError):s.ingest(Packet(3,7900,250,0).encode(),2002)
    def test_bounded_event_history(self):
        s=Supervisor()
        for i in range(300):s.ingest(b"",i)
        self.assertEqual(len(s.events),256)
        self.assertEqual(s.counters["invalid_packet"],300)
