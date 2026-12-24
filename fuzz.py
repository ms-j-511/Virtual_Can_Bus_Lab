import can
import time

bus = can.interface.Bus(channel='vcan0', interface='socketcan')

def sweep(can_id, byte_position=0, num_bytes=8, delay=0.15):
    """Sweep one byte position through 0x00-0xFF, rest zeros."""
    for val in range(0, 256, 15):  # step by 15 to go faster, still covers range
        data = bytearray(num_bytes)
        data[byte_position] = val
        msg = can.Message(arbitration_id=can_id, data=bytes(data), is_extended_id=False)
        bus.send(msg)
        print(f"ID {hex(can_id)} byte{byte_position}={hex(val)}")
        time.sleep(delay)

if __name__ == "__main__":
    candidate_ids = [0x161, 0x17C, 0x1AA, 0x1B0, 0x1CF, 0x1DC]
    for cid in candidate_ids:
        print(f"\n--- Sweeping ID {hex(cid)} ---")
        sweep(cid, byte_position=0)
