# Virtual CAN Bus Lab — ICSim Reverse Engineering Project

## Objective
Set up a virtual CAN bus (SocketCAN + vcan0), run ICSim as a simulated
vehicle dashboard, sniff and reverse engineer which CAN IDs control the
speedometer, turn signals, and doors, then build replay and fuzzing
scripts to demonstrate injection against the discovered IDs.

## Environment
- Kali Linux (VirtualBox VM)
- SocketCAN virtual interface: `vcan0`
- ICSim (zombieCraig/ICSim) — IC Simulator + Controls panel
- can-utils (candump, cansniffer, cangen, cansend)
- python-can (for scripted replay/fuzzing)

## Methodology
1. Brought up `vcan0`, built and launched ICSim + controls.
2. Used `cansniffer` to get a live overview of bus traffic.
3. Used `candump -l` to log traffic while performing one isolated action
   at a time (idle baseline vs. single action), then diffed the logs
   with a small Python script to find which CAN ID(s) changed only
   during that action — avoiding false positives from IDs that update
   continuously regardless of input (heartbeats/counters).
4. Narrowed down the exact byte offset within each ID's data field by
   inspecting the raw hex values across a sequence of actions.
5. Verified each mapped ID/byte by replaying it with `cansend`/scripted
   injection and observing the dashboard.
6. Fuzzed remaining unmapped IDs with both random data (`cangen`) and a
   structured byte-sweep script to search for undiscovered functions.

## Findings — CAN ID Map

| ID | Function | Details |
|---|---|---|
| `0x244` | Speed | Last 2 bytes of a 5-byte frame; increments in hex as accelerator is held, plateaus at simulator's max speed (e.g. `00000001AA` -> `0000003894`) |
| `0x188` | Turn signals | `01` = Left (flickers while active), `02` = Right (flickers while active), `00` = off |
| Doors / locks | Not mapped | ICSim's door controls are bound to gamepad buttons (X/Y/A/B per the on-screen control panel); no keyboard equivalent exists. Left/Right Shift keys were tested via isolate-and-diff but produced no reliably isolable signal. |

## Key Technical Observation
A single injected frame on `0x244` (speed) was immediately overwritten
by ICSim's own internal simulation loop, which re-broadcasts its
calculated value many times per second. Reliable injection required
**flooding** — repeatedly sending the spoofed frame faster than the
legitimate sender — to visibly override the displayed value. This
mirrors a real-world constraint on CAN bus injection attacks: a
legitimate high-frequency ECU will usually drown out a single spoofed
frame, so sustained injection is generally necessary to have a lasting
effect.

## Replay Script (`replay.py`)
Automates the full discovered behavior without any manual controls:
- Floods speed to max, then resets to zero
- Flashes left turn signal, then right turn signal
Run with:
```
python3 replay.py
```

## Fuzzing (`fuzz.py`)
- Random fuzzing via `cangen -D r` tested on IDs: `1A4`, `161`, `17C`,
  `1AA`, `1B0`, `1CF`, `1DC`
- Structured byte-sweep (byte 0, 0x00-0xFF) via custom Python script
  tested on the same candidate IDs
- Result: no observable dashboard reaction from any candidate ID.
  Combined with the gamepad-only nature of the door controls, this
  suggests either these IDs control non-visualized internal state, or
  the controlling byte/position differs from what was swept.
Run with:
```
python3 fuzz.py
```

## What I'd Check Next
- Sweep additional byte positions (not just byte 0) on the untested IDs
- Set up a virtual joystick (via `uinput`) to trigger ICSim's
  gamepad-mapped door controls directly, then repeat the isolate/diff
  process used for speed and signals
- Extend fuzzing with value ranges informed by DBC-style guesses
  (e.g. testing bit-level toggles rather than only byte-level sweeps)
- If hardware is added later (e.g. a Raspberry Pi + CAN HAT), repeat
  this methodology against a real automotive CAN bus (with appropriate
  authorization) to compare real-world ECU behavior against this
  simulated environment

## Tools Used
`vcan`, `can-utils` (`candump`, `cansniffer`, `cangen`, `cansend`),
`python-can`, ICSim (zombieCraig/ICSim)
