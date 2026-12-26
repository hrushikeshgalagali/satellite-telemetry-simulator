# Satellite Telemetry & Fault Supervisor

[![Verification](https://github.com/hrushikeshgalagali/satellite-telemetry-simulator/actions/workflows/ci.yml/badge.svg)](https://github.com/hrushikeshgalagali/satellite-telemetry-simulator/actions/workflows/ci.yml)

Simulated spacecraft housekeeping packets protected by CRC-16, sequence continuity and a fault sentinel with hysteretic recovery.

**Provenance:** New AI-assisted portfolio project prepared for Hrushikesh Galagali to study, extend and demonstrate.

## Architecture
Packet encoder → CRC and version validation → sequence tracking → SAFE/NOMINAL policy.

## Run and test
```sh
python telemetry.py
python -m unittest -v
```

## Scope and limitations
Custom educational packet format, not CCSDS compliant; no flight software or GalaxEye material used.

See [interview guide](docs/INTERVIEW.md). No claim of hardware deployment or personal authorship of AI-generated implementation.

## License
MIT for this new implementation. See LICENSE.

## Verification
See TEST_RESULTS.txt for local run. The GitHub Actions verification workflow passed on the initial published implementation.
