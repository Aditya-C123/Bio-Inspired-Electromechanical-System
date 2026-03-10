from dynamixel_sdk import *
import time, csv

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

# PID Gains
KP = 0.8
KI = 0.001
KD = 0.05
OFFSET = 1000  # initial tension offset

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

def get_position(dxl_id):
    pos, _, _ = packetHandler.read4ByteTxRx(portHandler, dxl_id, ADDR_PRESENT_POSITION)
    return pos

def get_current(dxl_id):
    curr, _, _ = packetHandler.read2ByteTxRx(portHandler, dxl_id, ADDR_PRESENT_CURRENT)
    return curr if curr < 32768 else curr - 65536

# === Start ===
if not portHandler.openPort() or not portHandler.setBaudRate(BAUDRATE):
    print(" Port/baudrate error")
    quit()

enable_motor(DXL_ID_1)
enable_motor(DXL_ID_2)

goal_motor1 = 2693
goal_motor2 = goal_motor1 - OFFSET
packetHandler.write4ByteTxRx(portHandler, DXL_ID_1, ADDR_GOAL_POSITION, goal_motor1)

# PID Control Loop for Motor 2
prev_error = 0
integral = 0

with open("pid_forearm_log.csv", mode="w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Time", "Motor1_Enc", "Motor2_Enc", "Forearm_Angle(deg)", "Current1", "Current2", "Torque1(Nm)", "Torque2(Nm)"])

    start_time = time.time()
    while True:
        pos1 = get_position(DXL_ID_1)
        pos2 = get_position(DXL_ID_2)
        curr1 = get_current(DXL_ID_1)
        curr2 = get_current(DXL_ID_2)

        error = (pos1 - pos2) - OFFSET
        integral += error
        derivative = error - prev_error
        correction = KP * error + KI * integral + KD * derivative
        prev_error = error

        goal_motor2 += int(correction)
        goal_motor2 = max(0, min(goal_motor2, 4095))
        packetHandler.write4ByteTxRx(portHandler, DXL_ID_2, ADDR_GOAL_POSITION, goal_motor2)

        torque1 = round(curr1 * 0.00269, 3)
        torque2 = round(curr2 * 0.00269, 3)
        angle = encoder_to_forearm_angle(pos1)
        now = round(time.time() - start_time, 2)

        writer.writerow([now, pos1, pos2, angle, curr1, curr2, torque1, torque2])

        if abs(pos1 - goal_motor1) < 10:
            print("✅ PID Position Control Complete")
            break
        time.sleep(0.05)

portHandler.closePort()
