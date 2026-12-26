# Satellite Telemetry & Fault Supervisor

[![Verification](https://github.com/hrushikeshgalagali/satellite-telemetry-simulator/actions/workflows/ci.yml/badge.svg)](https://github.com/hrushikeshgalagali/satellite-telemetry-simulator/actions/workflows/ci.yml)

Simulated spacecraft housekeeping packets protected by CRC-16, sequence continuity and a SAFE/NOMINAL supervisor with three-good-packet recovery, bounded event history and explicit local simulator commands. Version 2 adds signed current; version 1 is retained.

**Provenance:** New AI-assisted portfolio project prepared for Hrushikesh Galagali to study, extend and demonstrate.

## Architecture
Packet encoder → CRC and version validation → modulo-16-bit sequence tracking → health and heartbeat gates → SAFE/NOMINAL policy → bounded event history. CRC failures and duplicate/reordered packets cannot refresh heartbeat.

## Run and test
```sh
python telemetry.py
python -m unittest -v
python -m pip install -r requirements-dev.txt
python simulate_mission.py
```

## Scope and limitations
Custom educational packet format, not CCSDS compliant; no flight software or GalaxEye material used. The local operator hold/release methods cannot transmit commands. Call poll periodically to detect packet silence. Thresholds and records are synthetic, not spacecraft qualification.

See [interview guide](docs/INTERVIEW.md). No claim of hardware deployment or personal authorship of AI-generated implementation.

## License
MIT for this new implementation. See LICENSE.

## Verification
See TEST_RESULTS.txt for local run. The GitHub Actions verification workflow passed on the initial published implementation.

## Simulated mission evidence
28 scenario records; 25 packets received, including one injected invalid packet, two sequence gaps, three missing packets, one duplicate/reordered packet, one health-limit violation, an operator hold and heartbeat timeout. Final simulated state recovered to NOMINAL. [Expanded GitHub Actions run](https://github.com/hrushikeshgalagali/satellite-telemetry-simulator/actions/runs/51911428735) passed all 11 tests and regenerated this fault-injection scenario with downloadable evidence.

![Synthetic mission supervisor](evidence/mission.png)

[Scenario CSV](evidence/simulated_mission.csv) · [Events JSON](evidence/mission_events.json)
