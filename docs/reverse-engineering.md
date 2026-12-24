# PMRA / PMRDA reverse engineering notes

Research checkpoint: 2026-12-24. Not a verified firmware modification.
Upstream: https://github.com/Nekraus/PARKSIDE_PMRA
Inspected upstream revision: 91d5af8d5d6e5ef6c975560a4cb9ae7e3611e72f.

## Evidence from the PMRA A1 dump
The original 524288-byte flash file has SHA-256
`a9a05f6da12675d4c06d24d49a98fd8a5f067ae2e603a3542d7457baeb77b967`.
The 65536-byte RAM file has SHA-256
`a93cadbb82b633af67fc4bf9bb783c9ea0615600a281d5940027cb33e628bb4b`.
Static ARM Thumb disassembly with Capstone 5.0.9, base 0x08000000.
String at file offset 0x1C413: V1.4.0 build Nov 14 2022.
Vector tables at file offsets 0x0000 and 0xA000. The second is probably the main application.

| Finding | Address | Confidence |
| --- | --- | --- |
| motion thread entry | 0x08036100 | verified by thread creation |
| navigation thread entry | 0x08036340 | verified by thread creation |
| business thread entry | 0x08035404 | verified by thread creation |
| SystemStatus thread entry | 0x0801178C | verified by thread creation |
| motion dispatcher (six cases) | 0x08035F0C | verified TBB dispatch |
| selector | 0x20000A8C | verified read; semantics unknown |
| impact diagnostic | 0x08027D14 | verified string xrefs |
| input snapshot | 0x08045324 | verified call chain from diagnostic |

No specific reverse distance, turn angle, or collision state ID is verified.
The RAM snapshot is about 97% zero and does not document live collision behavior.
Do not assume the dump matches any PMRDA variant or another firmware build.

## Related projects
- https://github.com/Nekraus/PARKSIDE_PMRA/issues/3: experimental motor control reported, odometry calibration unresolved.
- https://github.com/Nekraus/OpenFirmwareMower/tree/test_PMRA
- https://github.com/Nekraus/OpenFirmwareMower/tree/feature_threadX
- https://github.com/christian-nils/PMRA_B2_firmware_playground
- https://www.elektroda.pl/rtvforum/topic4180419.html

The ThreadX experiment and the stock sensor snapshot use different logic for paired impact signals; electrical polarity and fault behavior remain unverified. Do not copy the prototype sensor logic into production.

## Target
Users report insufficient clearance after a collision, followed by repeated impact events.
Use a blade-free, offline simulation to compare broader clearance, variations in turning direction, and a bounded retry policy. Keep navigation suggestions separate from the safety system. Do not disable CRC, watchdog, stop, lift, tilt, perimeter or motor protection.

## Next evidence needed
- Exact model, IAN, PCB revision and stock firmware version.
- Read-only observation of distinct left/right impact events and resulting paths.
- Units and calibration of motor ticks and IMU feedback.
- Establish a mapping from motion dispatcher cases to actual maneuvers.
- Verify that any future change leaves safety behavior and integrity checks intact.
- No flashing, hardware commands or operational deployment at this stage.
