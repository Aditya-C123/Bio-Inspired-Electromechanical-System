from dynamixel_sdk import *
import time, csv

# === Control Table Addresses ===
ADDR_OPERATING_MODE = 11
ADDR_TORQUE_ENABLE = 64
ADDR_GOAL_CURRENT = 102
ADDR_PRESENT_CURRENT = 126
ADDR_PRESENT_POSITION = 132
ADDR_GOAL_POSITION = 116
ADDR_CURRENT_LIMIT = 38
ADDR_PROFILE_VELOCITY = 112

# === Constants ===S
PROTOCOL_VERSION = 2.0
DEVICENAME = '/dev/ttyUSB0'
BAUDRATE = 57600
DXL_ID_1 = 1  # Motor for position control
DXL_ID_2 = 2  # Motor for torque (tension) holding

SAFE_CURRENT = 100         # mA
TORQUE_ENABLE = 1
PROFILE_VELOCITY = 50
GOAL_CURRENT = 80          # mA (motor 2)
GOAL_POSITION = 2743       # encoder units
STOP_ANGLE_THRESHOLD = 10  # encoder units

# === Geometry for forearm angle conversion ===
ENCODER_RES = 4096
R_MOTOR = 11
R_JOINT = 23.5

def encoder_to_forearm_angle(enc_val):
    return round((enc_val * 360 / ENCODER_RES) * (R_MOTOR / R_JOINT), 2)

# === Initialize ===
portHandler = PortHandler(DEVICENAME)
packetHandler = PacketHandler(PROTOCOL_VERSION)

def set_operating_mode(dxl_id, mode):
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, 0)
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_OPERATING_MODE, mode)
    packetHandler.write2ByteTxRx(portHandler, dxl_id, ADDR_CURRENT_LIMIT, SAFE_CURRENT)
    packetHandler.write4ByteTxRx(portHandler, dxl_id, ADDR_PROFILE_VELOCITY, PROFILE_VELOCITY)
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

def get_current(dxl_id):
    curr, _, _ = packetHandler.read2ByteTxRx(portHandler, dxl_id, ADDR_PRESENT_CURRENT)
    return curr if curr < 32768 else curr - 65536

def get_position(dxl_id):
    pos, _, _ = packetHandler.read4ByteTxRx(portHandler, dxl_id, ADDR_PRESENT_POSITION)
    return pos

# === Start ===
if not portHandler.openPort() or not portHandler.setBaudRate(BAUDRATE):
    print("❌ Port/baudrate error")
    quit()

# Set modes
set_operating_mode(DXL_ID_1, 3)  # Position mode
set_operating_mode(DXL_ID_2, 0)  # Current (torque) mode

# Set goal position for motor 1
packetHandler.write4ByteTxRx(portHandler, DXL_ID_1, ADDR_GOAL_POSITION, GOAL_POSITION)

# Set constant torque (current) for motor 2
packetHandler.write2ByteTxRx(portHandler, DXL_ID_2, ADDR_GOAL_CURRENT, GOAL_CURRENT)

# Logging
with open("torque_control_forearm_log.csv", mode="w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Time", "Motor1_Enc", "Motor2_Enc", "Forearm_Angle(deg)", "Current1", "Current2", "Torque1(Nm)", "Torque2(Nm)"])
    
    start_time = time.time()
    while True:
        curr_time = round(time.time() - start_time, 2)
        pos1 = get_position(DXL_ID_1)
        pos2 = get_position(DXL_ID_2)
        curr1 = get_current(DXL_ID_1)
        curr2 = get_current(DXL_ID_2)

        torque1 = round(curr1 * 0.00269, 3)
        torque2 = round(curr2 * 0.00269, 3)
        angle = encoder_to_forearm_angle(pos1)

        writer.writerow([curr_time, pos1, pos2, angle, curr1, curr2, torque1, torque2])

        if abs(pos1 - GOAL_POSITION) < STOP_ANGLE_THRESHOLD:
            print("✅ Reached goal position.")
            break
        time.sleep(0.05)

portHandler.closePort()
