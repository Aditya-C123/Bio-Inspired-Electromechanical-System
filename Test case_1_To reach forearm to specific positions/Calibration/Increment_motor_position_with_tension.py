from dynamixel_sdk import *

# Control Table Addresses
ADDR_TORQUE_ENABLE = 64
ADDR_GOAL_POSITION = 116
ADDR_PRESENT_POSITION = 132
ADDR_CURRENT_LIMIT = 38
ADDR_GOAL_CURRENT = 102

# Protocol and Port Settings
PROTOCOL_VERSION = 2.0
DEVICENAME = '/dev/ttyUSB0'
BAUDRATE = 57600

# Motor IDs
DXL_ID_1 = 1  # Active motor
DXL_ID_2 = 2  # Tension-holding motor

# Motion Parameters
NEUTRAL_POS = 2048
TENSION_OFFSET = 10
STEP_INCREMENT = 100  # Change this per run

# Safe Torque Limit
SAFE_CURRENT = 100
TORQUE_ENABLE = 1

# Initialize Port and Packet Handlers
portHandler = PortHandler(DEVICENAME)
packetHandler = PacketHandler(PROTOCOL_VERSION)
portHandler.openPort()
portHandler.setBaudRate(BAUDRATE)

# Enable torque and set safe current on both motors
for dxl_id in [DXL_ID_1, DXL_ID_2]:
    packetHandler.write2ByteTxRx(portHandler, dxl_id, ADDR_CURRENT_LIMIT, SAFE_CURRENT)
    packetHandler.write2ByteTxRx(portHandler, dxl_id, ADDR_GOAL_CURRENT, SAFE_CURRENT)
    packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

# Move Motor 2 to tension-holding offset
packetHandler.write4ByteTxRx(portHandler, DXL_ID_2, ADDR_GOAL_POSITION, NEUTRAL_POS + TENSION_OFFSET)

# Move Motor 1 to new position
new_position = NEUTRAL_POS + STEP_INCREMENT
packetHandler.write4ByteTxRx(portHandler, DXL_ID_1, ADDR_GOAL_POSITION, new_position)

# Read current position of Motor 1
present_position, _, _ = packetHandler.read4ByteTxRx(portHandler, DXL_ID_1, ADDR_PRESENT_POSITION)
print(f"Motor 1 moved to: {new_position}, Present position: {present_position}")

# Optionally disable torque
# for dxl_id in [DXL_ID_1, DXL_ID_2]:
#     packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, 0)

portHandler.closePort()
