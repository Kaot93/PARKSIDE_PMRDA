# Collision recovery research — draft
This additive change set is intended for a separate research branch of the public
PARKSIDE_PMRA fork. It does not modify or reproduce the original binary images.
- [Initial reverse engineering](docs/reverse-engineering.md): evidence, limits, and next investigation steps
- [Motion reverse engineering](docs/motion-reverse-engineering.md): odometry, retry-dependent distance targets and turn angles
- [Firmware update and backup guide (DE)](docs/firmware-update-and-backup.md): official update, device identification and read-only backup
- tools/inspect_motion.py: read-only literal/call verification (`python3 tools/inspect_motion.py firmware.bin`)
- simulation/: offline abstract policy and unit tests
Run offline unit tests: python3 -m unittest discover -s simulation
No hardware connection, production parameters or firmware patches are included.
