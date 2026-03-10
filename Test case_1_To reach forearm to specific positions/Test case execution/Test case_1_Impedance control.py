from dynamixel_sdk import *
import time, csv

# === Control Table Addresses ===
ADDR_OPERATING_MODE = 11
ADDR_TORQUE_ENABLE = 64
ADDR_GOAL_POSITION = 116
ADDR_PRESENT_POSITION = 132
ADDR_PRESENT_CURRENT = 126
ADDR_CURRENT_LIMIT = 38
ADDR_PROFILE_VELOCITY = 112

# === Constants ===
PROTOCOL_VERSION = 2.0
DEVICENAME = '/dev/ttyUSB0'
BAUDRATE = 57600
DXL_ID_1 = 1
DXL_ID_2 = 2

TORQUE_ENABLE = 1
SAFE_CURRENT = 150
PROFILE_VELOCITY = 50

GOAL_POSITION = 3036  # Motor 1 target
OFFSET = 600          # Desired offset (Motor1 - Motor2)
STOP_THRESHOLD = 10   # Encoder tolerance

# Impedance gains
KP = 0.8   # Spring constant
KD = 0.02  # Damping constant

# Geometry for forearm angle conversion
ENCODER_RES = 4096
R_MOTOR = 11
R_JOINT = 23.5

def encoder_to_forearm_angle(enc_val):
    return round((enc_val * 360 / ENCODER_RES) * (R_MOTOR / R_JOINT), 2)

# === Setup ===
portHandler = PortHandler(DEVICENAME)
packetHandler = PacketHandler(PROTOCOL_VERSION)

def set_position_mode(dxl_id):
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, 0)
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_OPERATING_MODE, 3)  # 3 = position mode
    packetHandler.write2ByteTxRx(portHandler, dxl_id, ADDR_CURRENT_LIMIT, SAFE_CURRENT)
    packetHandler.write4ByteTxRx(portHandler, dxl_id, ADDR_PROFILE_VELOCITY, PROFILE_VELOCITY)
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

def get_position(dxl_id):
    pos, _, _ = packetHandler.read4ByteTxRx(portHandler, dxl_id, ADDR_PRESENT_POSITION)
    return pos

def get_current(dxl_id):
    curr, _, _ = packetHandler.read2ByteTxRx(portHandler, dxl_id, ADDR_PRESENT_CURRENT)
    return curr if curr < 32768 else curr - 65536

# === Init Motors ===
if not portHandler.openPort() or not portHandler.setBaudRate(BAUDRATE):
    print("Port/baudrate error")
    quit()

set_position_mode(DXL_ID_1)
set_position_mode(DXL_ID_2)

# Move motor 1 to target position
packetHandler.write4ByteTxRx(portHandler, DXL_ID_1, ADDR_GOAL_POSITION, GOAL_POSITION)

# Start impedance control for motor 2
prev_error = 0

filename = "impedance_control_log.csv"
with open(filename, mode="w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Time", "Motor1_Enc", "Motor2_Enc", "Forearm_Angle(deg)", "Current1", "Current2", "Torque1(Nm)", "Torque2(Nm)"])

    start_time = time.time()
    while True:
        now = round(time.time() - start_time, 2)
        pos1 = get_position(DXL_ID_1)
        pos2 = get_position(DXL_ID_2)

        error = (pos1 - pos2) - OFFSET
        derivative = -prev_error + error
        correction = int(KP * error + KD * derivative)
        prev_error = error

        goal2 = pos2 + correction
        goal2 = max(0, min(goal2, 4095))
        packetHandler.write4ByteTxRx(portHandler, DXL_ID_2, ADDR_GOAL_POSITION, goal2)

        curr1 = get_current(DXL_ID_1)
        curr2 = get_current(DXL_ID_2)
        torque1 = round(curr1 * 0.00269, 3)
        torque2 = round(curr2 * 0.00269, 3)
        angle = encoder_to_forearm_angle(pos1)

        writer.writerow([now, pos1, pos2, angle, curr1, curr2, torque1, torque2])

        if abs(pos1 - GOAL_POSITION) < STOP_THRESHOLD:
            print("Reached goal — control complete.")
            break
        time.sleep(0.05)

portHandler.closePort()
