from dynamixel_sdk import *

# Control Table Addresses
ADDR_TORQUE_ENABLE = 64
ADDR_GOAL_POSITION = 116

# Constants
PROTOCOL_VERSION = 2.0
DEVICENAME = '/dev/ttyUSB0'
BAUDRATE = 57600

DXL_ID_1 = 1  # Motor 1
DXL_ID_2 = 2  # Motor 2

TORQUE_ENABLE = 1

# Offset from neutral positions (Motor 1 - Motor 2)
OFFSET = 600

# Set target position for Motor 1
motor1_target_position = 2300
motor2_target_position = motor1_target_position - OFFSET

# Initialize PortHandler & PacketHandler
portHandler = PortHandler(DEVICENAME)
packetHandler = PacketHandler(PROTOCOL_VERSION)

# Open port
if portHandler.openPort():
    print("✅ Port opened successfully")
else:
    print("❌ Failed to open port")
    quit()

# Set baudrate
if portHandler.setBaudRate(BAUDRATE):
    print("✅ Baudrate set to", BAUDRATE)
else:
    print("❌ Failed to set baudrate")
    quit()

# Enable torque for both motors
for dxl_id in [DXL_ID_1, DXL_ID_2]:
    dxl_comm_result, dxl_error = packetHandler.write1ByteTxRx(portHandler, dxl_id, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    if dxl_comm_result != COMM_SUCCESS:
        print(f"❌ Communication failed for ID {dxl_id}: {packetHandler.getTxRxResult(dxl_comm_result)}")
    elif dxl_error != 0:
        print(f"⚠️ Error on ID {dxl_id}: {packetHandler.getRxPacketError(dxl_error)}")
    else:
        print(f"✅ Torque enabled for ID {dxl_id}")

# Command motor positions
packetHandler.write4ByteTxRx(portHandler, DXL_ID_1, ADDR_GOAL_POSITION, motor1_target_position)
packetHandler.write4ByteTxRx(portHandler, DXL_ID_2, ADDR_GOAL_POSITION, motor2_target_position)

print(f"🎯 Motor 1 → {motor1_target_position}, Motor 2 → {motor2_target_position} (Offset maintained: {OFFSET})")

# Close port
portHandler.closePort()
