# CAN Bus ID Map — ICSim Virtual Lab

## ID 0x244 — Speed
- DLC: 5 bytes
- Changing field: last 2 bytes (big-endian hex value)
- Behavior: increments as accelerator is held, plateaus at simulator's max speed
- Example: 244#00000001AA (low speed) -> 244#0000003894 (max speed)

## ID 0x188 — Turn Signals
- Changing field: data byte(s), observed values:
  - 01 = Left signal (flickers on/off while active)
  - 02 = Right signal (flickers on/off while active)

## Doors / Locks — NOT MAPPED
- Reason: ICSim's door controls are mapped to gamepad buttons (X/Y/A/B) per
  the CANBus Control Panel help screen; no keyboard equivalent found.
- Left Shift / Right Shift keys tested via isolate+diff method (idle.log vs
  leftshift.log/rightshift.log) - no reliably isolable ID found (183 was a
  false lead, turned out to be an incrementing heartbeat counter unrelated
  to door state).
- To be revisited during Day 5 fuzzing as an alternative discovery method.
