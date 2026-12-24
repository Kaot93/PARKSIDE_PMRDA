#!/usr/bin/env python3
"""Read-only spot checks of PMRA A1 motion firmware. No patching."""
import argparse
import hashlib
import struct
from pathlib import Path

BASE = 0x08000000
EXPECTED = "a9a05f6da12675d4c06d24d49a98fd8a5f067ae2e603a3542d7457baeb77b967"
LITERALS = {
    0x08033ED0: 0x40490FDB,  # pi
    0x08033ED4: 0x3DCCCCCD,  # 0.1
    0x08033ED8: 0x44400000,  # 768
    0x08033EDC: 0x3E4CCCCD,  # 0.2
    0x08033EE0: 0xBE4CCCCD,  # -0.2
    0x08033EE8: 0x3EAD102C,  # 0.338014
    0x0803BFE0: 0x3E4CCCCD,
    0x0803BFE4: 0x3DCCCCCD,
    0x08021C34: 0x42652EE0,
    0x08021C38: 0x43340000,
    0x08021C3C: 0x43B40000,
    0x08021C40: 0xC3340000,
    0x0803AD18: 0x42700000,
    0x0803AEEC: 0x42B40000,
    0x0803B3D0: 0x42700000,
    0x0803B3CC: 0x42340000,
    0x0803B3DC: 0x43070000,
    0x0803B3E4: 0x42F00000,
}
CALLS = {
    0x08035F2A: 0x08033630,
    0x08036594: 0x08033E04,
    0x0803366A: 0x0802D9B8,
    0x080336B0: 0x0800AC6A,
    0x0803BFB6: 0x08035CC8,
    0x0803BFC0: 0x08035CC8,
    0x0803DE80: 0x0803BF94,
    0x08021BA4: 0x0800AC6A,
    0x08021BB4: 0x0800ABC6,
    0x0803AC94: 0x08021B10,
    0x0803ACC0: 0x08021B10,
    0x0803AD64: 0x08021B10,
    0x0803AD90: 0x08021B10,
    0x0803B300: 0x08021B10,
    0x0803B314: 0x08021B10,
    0x0803B34E: 0x08021B10,
    0x0803B384: 0x08021B10,
}


def bl_target(data, addr):
    h1, h2 = struct.unpack_from("<HH", data, addr - BASE)
    if h1 & 0xF800 != 0xF000 or h2 & 0xD000 != 0xD000:
        raise ValueError(f"Not Thumb BL at {addr:#010x}")
    s, j1, j2 = (h1 >> 10) & 1, (h2 >> 13) & 1, (h2 >> 11) & 1
    i1, i2 = 1 ^ (j1 ^ s), 1 ^ (j2 ^ s)
    imm = (s << 24) | (i1 << 23) | (i2 << 22)
    imm |= ((h1 & 0x3FF) << 12) | ((h2 & 0x7FF) << 1)
    if s:
        imm -= 1 << 25
    return addr + 4 + imm


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("firmware", type=Path)
    args = parser.parse_args()
    data = args.firmware.read_bytes()
    if len(data) != 524288 or hashlib.sha256(data).hexdigest() != EXPECTED:
        parser.exit(1, "Unsupported input: size or SHA-256 mismatch; no analysis performed.\n")
    for addr, expected in LITERALS.items():
        raw, = struct.unpack_from("<I", data, addr - BASE)
        if raw != expected:
            raise ValueError(f"Literal mismatch at {addr:#010x}")
        value, = struct.unpack_from("<f", data, addr - BASE)
        print(f"{addr:#010x}  {raw:#010x}  {value:.9g}")
    for addr, expected in CALLS.items():
        target = bl_target(data, addr)
        if target != expected:
            raise ValueError(f"Call mismatch at {addr:#010x}")
        print(f"{addr:#010x}  BL {target:#010x}")
    print(f"PASS: {len(LITERALS)} literals, {len(CALLS)} call targets.")
    print("Physical behavior and safety are NOT validated by this script.")


if __name__ == "__main__":
    main()
