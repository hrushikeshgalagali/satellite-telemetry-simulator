# Interview guide

## One-minute overview
Simulated spacecraft housekeeping packets protected by CRC-16, sequence continuity and a fault sentinel with hysteretic recovery. The system is organized around packet encoder → crc and version validation → sequence tracking → safe/nominal policy. Testing is focused on observable behavior and boundary conditions. Custom educational packet format, not CCSDS compliant; no flight software or GalaxEye material used.

## Discussion questions
- CRC detects corruption but is not authentication.
- Sequence numbers detect gaps and repeats.
- Why multiple good packets? Avoid oscillating modes on transient errors.
