from dynamixel_sdk import *

# Constants
ADDR_TORQUE_ENABLE = 64
ADDR_GOAL_POSITION = 116
ADDR_PRESENT_POSITION = 132
ADDR_CURRENT_LIMIT = 38
ADDR_GOAL_CURRENT = 102

PROTOCOL_VERSION = 2.0
DXL_ID = 1
BAUDRATE = 57600
DEVICENAME = '/dev/ttyUSB0'
TORQUE_ENABLE = 1
NEUTRAL_POSITION = 2048
SAFE_CURRENT = 100  # mA

portHandler = PortHandler(DEVICENAME)
packetHandler = PacketHandler(PROTOCOL_VERSION)

portHandler.openPort()
portHandler.setBaudRate(BAUDRATE)

# Set torque control
packetHandler.write2ByteTxRx(portHandler, DXL_ID, ADDR_CURRENT_LIMIT, SAFE_CURRENT)
packetHandler.write2ByteTxRx(portHandler, DXL_ID, ADDR_GOAL_CURRENT, SAFE_CURRENT)

packetHandler.write1ByteTxRx(portHandler, DXL_ID, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
packetHandler.write4ByteTxRx(portHandler, DXL_ID, ADDR_GOAL_POSITION, NEUTRAL_POSITION)

portHandler.closePort()