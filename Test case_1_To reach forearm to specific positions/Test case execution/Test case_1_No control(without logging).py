from dynamixel_sdk import *
import time
import csv

# === Constants ===
ADDR_TORQUE_ENABLE = 64
ADDR_GOAL_POSITION = 116
ADDR_PRESENT_POSITION = 132
ADDR_PRESENT_CURRENT = 126
ADDR_CURRENT_LIMIT = 38
ADDR_PROFILE_VELOCITY = 112

PROTOCOL_VERSION = 2.0
DEVICENAME = '/dev/ttyUSB0'
BAUDRATE = 57600

DXL_ID_1 = 1
DXL_ID_2 = 2
TORQUE_ENABLE = 1
SAFE_CURRENT = 100
PROFILE_VELOCITY = 50

# Geometry
ENCODER_RES = 4096
R_MOTOR = 11
R_JOINT = 23.5

def encoder_to_forearm_angle(encoder_val):
    return round((encoder_val * 360 / ENCODER_RES) * (R_MOTOR / R_JOINT), 2)

# === Setup ===
portHandler = PortHandler(DEVICENAME)
packetHandler = PacketHandler(PROTOCOL_VERSION)

def enable_motor(dxl_id):
    packetHandler.write2ByteTxRx(portHandler, dxl_id, ADDR_CURRENT_LIMIT, SAFE_CURRENT)
    packetHandler.write4ByteTxRx(portHandler, dxl_id, ADDR_PROFILE_VELOCITY, PROFILE_VELOCITY)
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

# === Start ===
if not portHandler.openPort() or not portHandler.setBaudRate(BAUDRATE):
    print("❌ Port/baudrate error")
    quit()

enable_motor(DXL_ID_1)
enable_motor(DXL_ID_2)

# --- Target positions ---
goal_motor1 = 2693  # Motor 1 moves to desired forearm position
offset = 1000        # Pre-calibrated offset to maintain tendon tension
goal_motor2 = goal_motor1 - offset

packetHandler.write4ByteTxRx(portHandler, DXL_ID_1, ADDR_GOAL_POSITION, goal_motor1)
packetHandler.write4ByteTxRx(portHandler, DXL_ID_2, ADDR_GOAL_POSITION, goal_motor2)

portHandler.closePort()
