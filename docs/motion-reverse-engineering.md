# Motion primitives, odometry and retry-dependent targets

2026-12-24 — static research, **not an installable modification**. Follow-up to [initial evidence](reverse-engineering.md). Source: Nekraus/PARKSIDE_PMRA revision 91d5af8d5d6e5ef6c975560a4cb9ae7e3611e72f, PMRA A1 dump (V1.4.0 string), 524288 bytes, SHA-256 `a9a05f6da12675d4c06d24d49a98fd8a5f067ae2e603a3542d7457baeb77b967`. Thumb disassembly using LLVM 17; literal values and direct BL targets independently decoded. All flash addresses are virtual (subtract 0x08000000 for file offsets). Names below are analyst labels, not original symbols. No PMRDA hardware or execution trace was inspected.

## 1. Distance measurement and command

The six-way dispatcher at 0x08035F0C reads selector 0x20000A8C. Selector 2 calls 0x08033630 with the command structure at 0x20000A9C. Setter 0x08035CC8 stores r1 at +0 and r0 at +4, then sets selector 2. At 0x0803366A the handler snapshots a float from getter 0x0802D9B8, which reads 0x20000618. At 0x080336A2 and 0x08033704 it reads the same variable, subtracts the snapshot (float subtract at 0x0800AC6A), takes the absolute value, and compares with the float at command +4. The comparison and completion paths at 0x080336E0–0x080336FC and 0x0803374A–0x08033766 clear the active flag and snapshot and invoke 0x08025494 before returning 1. Command-type values 1 and 3 take separate paths; the physical direction of each is unverified.

### Odometry evidence

0x08033E04 is called from 0x08036594. It reads two adjacent float fields (+8, +12) from an input structure. The first calculation adds these, multiplies by pi and 0.1, divides by 768, clamps to ±0.2, and adds the result to 0x20000618 (write at 0x08033E52). The second subtracts the two input fields, multiplies by 2, pi and 0.1, divides by 768 and 0.338014, adds to 0x2000061C, and wraps using ±pi and 2pi.

In analyst pseudocode (input units not yet confirmed):
```
delta_s = clamp((a+b)*pi*0.1/768, -0.2, 0.2)
s += delta_s
heading = wrap_pi(heading + (a-b)*2*pi*0.1/(768*0.338014))
```
This is consistent with differential-drive odometry: 0.1 m wheel radius, 768 counts/rev and 0.338014 m track width are strong interpretations, not measurements. In this interpretation the scalar distance target is in metres. The clamp limits an individual odometry increment; it is **not** the commanded travel distance and must not be changed to tune recovery.

| Literal address | Float | Role (inferred from math) |
| --- | ---: | --- |
| 0x08033ED0 | 3.14159274 | pi |
| 0x08033ED4 | 0.1 | wheel radius |
| 0x08033ED8 | 768 | counts/rev |
| 0x08033EDC / 0x08033EE0 | +0.2 / -0.2 | per-increment clamp |
| 0x08033EE8 | 0.338014 | track width |

## 2. Retry-dependent short travel

Procedure 0x0803BF94 increments an unsigned byte at 0x20005DCC+6. It is called by a higher-level dispatch path at 0x0803DE80 after a getter returns value 5 and additional conditions are checked. Meaning of that event code remains unknown.

| Counter after increment | Direct call to setter | r0 float target | r1 |
| --- | --- | ---: | ---: |
| 1–3 | 0x0803BFB6 | 0.2 (literal 0x0803BFE0) | 1 |
| 4–6 | 0x0803BFC0 | 0.1 (literal 0x0803BFE4) | 1 |
| >6 | no setter in this procedure | — | — |

For >6 the routine writes 2 to 0x20000868 and returns 1 (rather than 2). The meaning of those status values is unverified, not necessarily a stop. A nearby procedure, 0x0803BFF0, also branches on the same counter. These findings establish that at least one path reduces the nominal travel from about 20 cm to 10 cm with repeated invocations. **It is not yet proven that this is obstacle-triggered reverse, rather than boundary/docking/other recovery.** Do not patch these constants on this evidence alone. A separate path at 0x0803AC5C passes 0.82000005 and type 1, demonstrating the setter is shared by other behaviors.

## 3. Relative angle helper

0x08021B10 accepts two output pointers, an angle (r2), and a direction code (r3). It derives a signed angle from another vector, multiplies by 57.295776 (180/pi; literal at 0x08021C34), subtracts the supplied angle for code 1 (call 0x0800AC6A at 0x08021BA4), adds for code 2/default (0x0800ABC6), corrects by 360 at ±180, divides by 57.295776 and writes two computed components to the output pointers. Strongly consistent with rotating a heading vector by a relative angle in degrees. Direction codes are mathematical signs, not yet physical left/right.

| Call to angle helper | Angle literal | Direction code | Context |
| --- | --- | --- | --- |
| 0x0803AC94 | 60° at 0x0803AD18 | 1 | first invocation after increment of 0x20005DBC+12 |
| 0x0803ACC0 | same 60° | 2 | second invocation; later branch resets counter and writes 22 |
| 0x0803AD64 | 90° at 0x0803AEEC | 2 | another path increments counter at structure +4 |
| 0x0803AD90 | same 90° | 1 | alternate condition |
| 0x0803B300 | 60° at 0x0803B3D0 | 1 | conditional angle selection |
| 0x0803B314 | 45° at 0x0803B3CC | 1 | alternate condition |
| 0x0803B34E | 135° at 0x0803B3DC | 2 | state-like value 12 |
| 0x0803B384 | 120° at 0x0803B3E4 | variable | state-like value 11 |

The output vector in several branches is passed to 0x08035D74 (motion selector 3), e.g. 0x0803ACA0 and 0x0803AD70. The observed constants are verified, but none is yet proven to be the default physical post-impact rotation.

## 4. Dispatcher reference

| Selector | Branch address | Handler |
|---|---|---|
| 0 | 0x08035FC2 | returns zero |
| 1 | 0x08035F3C | 0x08033EF8 |
| 2 | 0x08035F28 | 0x08033630 (distance-like primitive) |
| 3 | 0x08035F46 | multi-stage path including 0x08033810 |
| 4 | 0x08035F32 | 0x080337D8 |
| 5 | 0x08035FBA | 0x08033B4C |

This is a low-level motion selector, not a fully mapped collision state machine.

## 5. Next investigation and safety gate

- Identify event code 5 and the callers that set/reset the counter at 0x20005DCC+6; connect them to the known impact input snapshot (0x08045324), distinguishing boundary, physical impact, lift, tilt and other changes.
- Resolve motion type 1 versus 3 and physical direction; verify odometry units against stock behavior and wheel geometry.
- Obtain IAN, PCB revision and stock firmware hash of the PMRDA; re-find functions by behavior rather than transplanting addresses.
- Compare stock measurements against an **offline** model with increased clearance on repeated physical impacts, varying escape orientation, bounded retries and safe termination on persistent blockage. No definite target distances or angles are recommended for hardware yet.
- Preserve independent stop, lift, tilt, perimeter detection, blade control, motor-current limits, watchdog, integrity checks and any fault latching. Validation must cover all these functions and verify no new exposure during reverse/turn. Use simulation first; no live patch or flash image is provided.

Reproduce the literal and call-target checks with `python3 tools/inspect_motion.py firmware.bin`. It rejects mismatched hashes and never writes to the image.
