import struct, binascii
from dataclasses import dataclass
@dataclass(frozen=True)
class Packet:
    seq:int
    mv:int
    temp_tenths:int
    flags:int
    def encode(self):
        body=struct.pack(">BHHhB",1,self.seq,self.mv,self.temp_tenths,self.flags)
        return body+struct.pack(">H",binascii.crc_hqx(body,0xffff))
    @classmethod
    def decode(cls,data):
        if len(data)!=10 or binascii.crc_hqx(data[:-2],0xffff)!=int.from_bytes(data[-2:],"big"):
            raise ValueError("bad size or CRC")
        version,seq,mv,temp,flags=struct.unpack(">BHHhB",data[:-2])
        if version!=1: raise ValueError("unsupported version")
        return cls(seq,mv,temp,flags)

class Supervisor:
    def __init__(self):
        self.last_seq=None; self.last_time=None; self.good=0; self.state="SAFE"
    def ingest(self,data,now):
        p=Packet.decode(data)
        if self.last_time is not None and now<self.last_time: raise ValueError("time reversal")
        contiguous=self.last_seq is None or p.seq==(self.last_seq+1)%65536
        self.last_seq=p.seq;self.last_time=now
        if not contiguous or not (7000<=p.mv<=8500 and -100<=p.temp_tenths<=600 and p.flags==0):
            self.good=0;self.state="SAFE"
        else:
            self.good+=1
            if self.good>=3:self.state="NOMINAL"
        return self.state
    def poll(self,now):
        if self.last_time is None or now-self.last_time>2000:
            self.good=0; self.state="SAFE"
        return self.state

if __name__=="__main__":
    s=Supervisor()
    for i,v in enumerate([7900,7900,7900,6500,7900,7900,7900]):
        p=Packet(i,v,250,0)
        print(i,p.encode().hex(),s.ingest(p.encode(),i*1000))
