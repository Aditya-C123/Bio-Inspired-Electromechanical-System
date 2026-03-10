from dynamixel_sdk import *
import time, csv

# === Control Table Addresses ===
ADDR_OPERATING_MODE = 11
ADDR_TORQUE_ENABLE = 64
ADDR_GOAL_VELOCITY = 104
ADDR_GOAL_POSITION = 116
ADDR_PRESENT_POSITION = 132
ADDR_PRESENT_VELOCITY = 128
ADDR_PRESENT_CURRENT = 126
ADDR_PROFILE_ACCELERATION = 108
ADDR_CURRENT_LIMIT = 38

# === Motor and System Constants ===
PROTOCOL_VERSION = 2.0
DEVICENAME = '/dev/ttyUSB0'
BAUDRATE = 57600
DXL_ID_1 = 1  # Motor 1: velocity mode
DXL_ID_2 = 2  # Motor 2: position tracking
TORQUE_ENABLE = 1
SAFE_CURRENT = 150
PROFILE_ACCEL = 30
OFFSET = 600                # encoder offset between motors
STOP_ENCODER_THRESHOLD = 10  # ±10 units tolerance
TARGET_ENCODER_POSITION = 3150  # <<< CHANGE AS NEEDED

# === Geometry ===
ENCODER_RES = 4096
R_MOTOR = 11
R_JOINT = 23.5
ENC_TO_DEG = 360 / ENCODER_RES * (R_MOTOR / R_JOINT)

def encoder_to_forearm_angle(enc_val):
    return round(enc_val * ENC_TO_DEG, 2)

# === Initialize Handlers ===
portHandler = PortHandler(DEVICENAME)
packetHandler = PacketHandler(PROTOCOL_VERSION)

def set_mode(dxl_id, mode):
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, 0)
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_OPERATING_MODE, mode)
    packetHandler.write2ByteTxRx(portHandler, dxl_id, ADDR_CURRENT_LIMIT, SAFE_CURRENT)
    packetHandler.write4ByteTxRx(portHandler, dxl_id, ADDR_PROFILE_ACCELERATION, PROFILE_ACCEL)
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

def get_data(dxl_id, addr, length=2):
    if length == 2:
        val, _, _ = packetHandler.read2ByteTxRx(portHandler, dxl_id, addr)
    else:
        val, _, _ = packetHandler.read4ByteTxRx(portHandler, dxl_id, addr)
    return val if val < 32768 else val - 65536

def get_position(dxl_id): return packetHandler.read4ByteTxRx(portHandler, dxl_id, ADDR_PRESENT_POSITION)[0]
def get_velocity(dxl_id): return get_data(dxl_id, ADDR_PRESENT_VELOCITY, 4)
def get_current(dxl_id):  return get_data(dxl_id, ADDR_PRESENT_CURRENT, 2)

# === Open Port ===
if not portHandler.openPort() or not portHandler.setBaudRate(BAUDRATE):
    print("❌ Port or baudrate setup failed.")
    quit()

# === Mode Setup ===
set_mode(DXL_ID_1, 1)  # Velocity mode
set_mode(DXL_ID_2, 3)  # Position mode

# === Set Desired Velocity ===
# For ~70°/s: ~90 RPM → velocity units = RPM / 0.229
motor1_rpm = (70 / 360) * 60 * (R_JOINT / R_MOTOR)
goal_velocity_units = int(motor1_rpm / 0.229)
packetHandler.write4ByteTxRx(portHandler, DXL_ID_1, ADDR_GOAL_VELOCITY, goal_velocity_units)

# === Logging Setup ===
with open("velocity_control_encoder_stop_log.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Time", "Motor1_Enc", "Motor2_Enc", "Forearm_Angle(deg)", 
                     "Velocity1", "Velocity2", "Current1", "Current2", "Torque1(Nm)", "Torque2(Nm)"])
    
    start_time = time.time()

    while True:
        now = round(time.time() - start_time, 2)
        pos1 = get_position(DXL_ID_1)
        pos2 = get_position(DXL_ID_2)
        vel1 = get_velocity(DXL_ID_1)
        vel2 = get_velocity(DXL_ID_2)
        curr1 = get_current(DXL_ID_1)
        curr2 = get_current(DXL_ID_2)

        torque1 = round(curr1 * 0.00269, 3)
        torque2 = round(curr2 * 0.00269, 3)
        forearm_angle = encoder_to_forearm_angle(pos1)

        # Motor 2 tracks Motor 1 with fixed offset
        packetHandler.write4ByteTxRx(portHandler, DXL_ID_2, ADDR_GOAL_POSITION, pos1 - OFFSET)

        writer.writerow([now, pos1, pos2, forearm_angle, vel1, vel2, curr1, curr2, torque1, torque2])

        # Stop condition: when Motor 1 reaches close to target encoder position
        if abs(pos1 - TARGET_ENCODER_POSITION) < STOP_ENCODER_THRESHOLD:
            packetHandler.write4ByteTxRx(portHandler, DXL_ID_1, ADDR_GOAL_VELOCITY, 0)
            print(f"✅ Target encoder {TARGET_ENCODER_POSITION} reached. Motor stopped.")
            break

        time.sleep(0.05)

# === Shutdown ===
portHandler.closePort()
