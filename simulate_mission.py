"""Deterministic fault injection scenario; no flight data."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from telemetry import HousekeepingV2,Supervisor

def main(outdir="evidence"):
    out=Path(outdir);out.mkdir(parents=True,exist_ok=True)
    s=Supervisor();rows=[];seq=0
    def packet(ms,mv=7900,ma=450,temp=250,flags=0,corrupt=False,skip=0,duplicate=False):
        nonlocal seq
        seq+=skip
        pkt_seq=(seq-1)%65536 if duplicate else seq%65536
        data=HousekeepingV2(pkt_seq,mv,ma,temp,flags).encode()
        if corrupt:data=data[:-1]+bytes([data[-1]^1])
        mode=s.ingest(data,ms)
        rows.append([ms,pkt_seq,mv,ma,temp,flags,"packet_crc_error" if corrupt else "packet",mode])
        if not duplicate:seq+=1
    for ms in (0,500,1000):packet(ms)
    packet(1500,corrupt=True);packet(2000,skip=0)
    for ms in (2500,3000,3500):packet(ms)
    packet(4000,skip=2);packet(4500,duplicate=True)
    for ms in (5000,5500,6000):packet(ms)
    packet(6500,mv=6500)
    for ms in (7000,7500,8000):packet(ms)
    s.command("hold_safe",8500);rows.append([8500,"","","","","","hold_safe",s.state])
    packet(9000);packet(9500)
    s.command("release",10000);rows.append([10000,"","","","","","release",s.state])
    for ms in (10000,10500,11000):packet(ms)
    s.poll(13500);rows.append([13500,"","","","","","poll_timeout",s.state])
    for ms in (14000,14500,15000):packet(ms)
    with (out/"simulated_mission.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["time_ms","sequence","voltage_mv","current_ma","temp_tenths_c","flags","event","mode"]);w.writerows(rows)
    (out/"mission_events.json").write_text(json.dumps({"provenance":"synthetic fault-injection scenario","counters":dict(s.counters),"events":list(s.events),"final_state":s.state},indent=2)+"\n")
    times=[r[0]/1000 for r in rows]
    fig,axes=plt.subplots(2,1,figsize=(9,5),sharex=True,layout="constrained")
    axes[0].step(times,[int(r[-1]=="NOMINAL") for r in rows],where="post",color="#2563eb")
    axes[0].set_yticks([0,1],["SAFE","NOMINAL"]);axes[0].set_ylabel("Supervisor")
    samples=[r for r in rows if r[2]!=""]
    axes[1].scatter([r[0]/1000 for r in samples],[r[2]/1000 for r in samples],color="#0f766e",s=20)
    axes[1].axhline(7,ls="--",color="#dc2626",lw=1,label="Illustrative low-voltage threshold")
    axes[1].set_ylabel("Injected voltage (V)");axes[1].set_xlabel("Simulated time (s)");axes[1].legend(fontsize=8)
    for a in axes:a.grid(alpha=.25)
    fig.suptitle("Synthetic spacecraft supervisor fault/recovery scenario")
    fig.savefig(out/"mission.png",dpi=130);plt.close(fig)
    print(f"Generated {len(rows)} scenario records; final state {s.state}; counters {dict(s.counters)}")
if __name__=="__main__":main()
