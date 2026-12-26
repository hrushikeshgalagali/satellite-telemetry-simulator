"""Illustrative spacecraft housekeeping protocol, not flight or employer software."""
import struct
import binascii
from collections import Counter,deque
from dataclasses import dataclass

def seal(body):
    return body+struct.pack(">H",binascii.crc_hqx(body,0xffff))
def checked_body(data,size):
    if not isinstance(data,bytes) or len(data)!=size or binascii.crc_hqx(data[:-2],0xffff)!=int.from_bytes(data[-2:],"big"):
        raise ValueError("bad size or CRC")
    return data[:-2]

@dataclass(frozen=True)
class Packet:
    seq:int
    mv:int
    temp_tenths:int
    flags:int
    def encode(self):
        return seal(struct.pack(">BHHhB",1,self.seq,self.mv,self.temp_tenths,self.flags))
    @classmethod
    def decode(cls,data):
        version,seq,mv,temp,flags=struct.unpack(">BHHhB",checked_body(data,10))
        if version!=1:raise ValueError("unsupported version")
        return cls(seq,mv,temp,flags)

@dataclass(frozen=True)
class HousekeepingV2:
    seq:int
    mv:int
    ma:int
    temp_tenths:int
    flags:int
    def encode(self):
        return seal(struct.pack(">BHHhhB",2,self.seq,self.mv,self.ma,self.temp_tenths,self.flags))
    @classmethod
    def decode(cls,data):
        version,seq,mv,ma,temp,flags=struct.unpack(">BHHhhB",checked_body(data,12))
        if version!=2:raise ValueError("unsupported version")
        return cls(seq,mv,ma,temp,flags)

def decode(data):
    if not data:raise ValueError("empty packet")
    if data[0]==1:return Packet.decode(data)
    if data[0]==2:return HousekeepingV2.decode(data)
    raise ValueError("unsupported version")

class Supervisor:
    def __init__(self):
        self.last_seq=None;self.last_time=None;self.clock=None
        self.good=0;self.state="SAFE";self.operator_hold=False
        self.counters=Counter();self.events=deque(maxlen=256)
    def _time(self,now):
        if not isinstance(now,int) or now<0 or (self.clock is not None and now<self.clock):
            raise ValueError("time reversal or invalid time")
        self.clock=now
    def _event(self,now,reason):
        self.events.append({"time_ms":now,"state":self.state,"reason":reason})
    def _safe(self,now,reason):
        self.good=0;self.state="SAFE";self.counters[reason]+=1
        self._event(now,reason)
    def ingest(self,data,now):
        self._time(now);self.counters["received"]+=1
        try:p=decode(data)
        except (ValueError,TypeError):
            self._safe(now,"invalid_packet")
            return self.state
        if self.last_seq is not None:
            delta=(p.seq-self.last_seq)%65536
            if delta==0 or delta>=32768:
                self._safe(now,"duplicate_or_reordered")
                return self.state # stale packet cannot refresh heartbeat
            if delta>1:
                self.counters["missing_packets"]+=delta-1
                self.last_seq=p.seq;self.last_time=now
                self._safe(now,"sequence_gap")
                return self.state
        self.last_seq=p.seq;self.last_time=now
        healthy=7000<=p.mv<=8500 and -100<=p.temp_tenths<=600 and p.flags==0
        if isinstance(p,HousekeepingV2):healthy=healthy and -2500<=p.ma<=2500
        if not healthy:self._safe(now,"health_limit")
        elif self.operator_hold:
            self.good=0;self.state="SAFE"
        else:
            self.good=min(3,self.good+1)
            if self.good>=3 and self.state!="NOMINAL":
                self.state="NOMINAL";self._event(now,"three_good_packets")
        return self.state
    def poll(self,now):
        self._time(now)
        if self.last_time is None or now-self.last_time>2000:
            if self.good or self.state!="SAFE" or not self.events or self.events[-1]["reason"]!="heartbeat_timeout":
                self._safe(now,"heartbeat_timeout")
        return self.state
    def command(self,command,now):
        """Local simulator operator command; never transmits to hardware."""
        self._time(now)
        if command=="hold_safe":
            self.operator_hold=True;self._safe(now,"operator_hold")
        elif command=="release":
            self.operator_hold=False;self.good=0;self.state="SAFE";self._event(now,"operator_release")
        else:raise ValueError("unknown local simulator command")
        return self.state

if __name__=="__main__":
    s=Supervisor()
    for i,v in enumerate([7900,7900,7900,6500,7900,7900,7900]):
        p=HousekeepingV2(i,v,450,250,0)
        print(i,p.encode().hex(),s.ingest(p.encode(),i*1000))
