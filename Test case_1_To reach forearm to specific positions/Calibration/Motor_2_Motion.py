from dynamixel_sdk import *

ADDR_TORQUE_ENABLE     = 64
ADDR_GOAL_POSITION     = 116
ADDR_PRESENT_POSITION  = 132
ADDR_CURRENT_LIMIT     = 38
ADDR_OPERATING_MODE    = 11

PROTOCOL_VERSION = 2.0
DEVICENAME       = '/dev/ttyUSB0'
BAUDRATE         = 57600

DXL_ID_2         = 2
TORQUE_ENABLE    = 1
POSITION_CONTROL_MODE = 3
CURRENT_LIMIT    = 60     # mA
DXL_POSITION_2   = 2078

portHandler = PortHandler(DEVICENAME)
packetHandler = PacketHandler(PROTOCOL_VERSION)

portHandler.openPort()
portHandler.setBaudRate(BAUDRATE)

# Set Operating Mode to Position Control
packetHandler.write1ByteTxRx(portHandler, DXL_ID_2, ADDR_OPERATING_MODE, POSITION_CONTROL_MODE)

# Set Current Limit
packetHandler.write2ByteTxRx(portHandler, DXL_ID_2, ADDR_CURRENT_LIMIT, CURRENT_LIMIT)

# Enable Torque
packetHandler.write1ByteTxRx(portHandler, DXL_ID_2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

# Send Goal Position
packetHandler.write4ByteTxRx(portHandler, DXL_ID_2, ADDR_GOAL_POSITION, DXL_POSITION_2)
print("🎯 Motor 2 moving to:", DXL_POSITION_2)

portHandler.closePort()
