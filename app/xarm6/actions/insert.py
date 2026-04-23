import time
import app.utils.dataFrame
import pandas as pd
from app.utils.logger import (
    log_general_info
)

class Insert:

    # def __init__(self, arm) -> None:
    #     self.arm = arm

    # def insertAction( self, arm, cardSlot, ped):
    def insertAction( cardSlot, ped):
        #get slot position details
        getCardSlotPositions: pd.DataFrame = app.utils.dataFrame.GetDataFromCSV.getCardSlotPositions(cardSlot)
        log_general_info(f"insertAction",f"Found slot positions for cardSlot: " + cardSlot + "\n" + str(getCardSlotPositions) )
        #get PED position details
        getPEDPositions: pd.DataFrame = app.utils.dataFrame.GetDataFromCSV.getPEDPosition(ped)
        log_general_info(f"insertAction",f"Found PED positions for PED: " + ped + "\n" + str(getPEDPositions)) 
        
        # #1 approach slot position using target angle
        # # target_angles=[100.069256, 2.553616, -4.397165, -174.286599, 88.076677, -89.501508]
        # target_angles=[getCardSlotPositions["approachSlotAngle"]]
        # arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
        # time.sleep(1)

        # #2 open Gripper
        # arm.set_gripper_position(120, wait=True)

        # #3 reach to the slot
        # # arm.set_position(x=-32.6, y=309.6, z=134.3, roll=-91.4, pitch=0, yaw=6.6, speed=150, wait=True)
        # arm.set_position(getCardSlotPositions["reachForCardInSlot"])
        # time.sleep(1)

        # #4 hold the card
        # arm.set_gripper_position(0, wait=True)
        # time.sleep(1)

        # #5 pull the card from slot
        # # arm.set_position(x=-36.4, y=240, z=134.8, roll=-91, pitch=0.5, yaw=4.8, speed=150, wait=True)
        # arm.set_position(getCardSlotPositions["pullCardFromSlot"])
        # time.sleep(1)

        # #6 move to PED level
        # # target_angles=[100.100024, -15.599979, 5.400013, -177.699995, 81.49998, -88.900017]
        # target_angles=[getPEDPositions["movetoPEDLevelAngle"]]
        # arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
        # time.sleep(1)

        # #7 approach PED
        # # target_angles=[30.808123, -15.599979, 5.400013, -177.699995, 81.49998, -88.900017]
        # target_angles=[getPEDPositions["approachPEDAngle"]]
        # arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
        # time.sleep(1)

        # #8 insert card
        # #arm.set_position(x=267.3, y=152.1, z=156.3, roll=-88.1, pitch=0.9, yaw=-62,speed=150, wait=True)
        # arm.set_position(getPEDPositions["insertCardinPED"])
        # time.sleep(1)

        # #9 withdraw card from PED
        # #arm.set_position(x=183.5, y=102.1, z=156.3, roll=-88.1, pitch=0.9, yaw=-62,speed=150, wait=True)
        # arm.set_position(getPEDPositions["withdrawCardFromPED"])
        # time.sleep(1)

        # #10 move to slot on device level 
        # # target_angles=[100.100024, -15.599979, 5.400013, -177.699995, 81.49998, -88.900017]
        # target_angles=[getCardSlotPositions["apporachSlotOnDeviceLevelAngle"]]
        # arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
        # time.sleep(1)

        # #10 approach slot position using target angle
        # # target_angles=[100.069256, 2.553616, -4.397165, -174.286599, 88.076677, -89.501508]
        # target_angles=[getCardSlotPositions["approachSlotAngle"]]
        # arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
        # time.sleep(1)

        # #11 Keep the card back
        # # arm.set_position(x=-32.6, y=309.6, z=134.3, roll=-91.4, pitch=0, yaw=6.6, speed=120, wait=True)
        # arm.set_position(getCardSlotPositions["KeepCardInSlot"])
        # arm.set_gripper_position(60, wait=True)
        # time.sleep(1)

        # #12 Open gripper
        # arm.set_gripper_position(60, wait=True)

        # #13 move away from slot
        # # arm.set_position(x=-36.4, y=240, z=134.8, roll=-91, pitch=0.5, yaw=4.8, speed=150, wait=True)
        # arm.set_position(getCardSlotPositions["moveAwayfromSlot"])
        # time.sleep(2)

        # #14 close gripper
        # arm.set_gripper_position(0, wait=True)

        # #15 come to reset position using target angle
        # # target_angles=[1.899985,2.553616, -4.397165, -174.286599, 88.076677, -89.501508]
        # target_angles=[getCardSlotPositions["resetToHomePosition"]]
        # arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
       


#14 bring to reset position
# arm.set_position(x=-36.4, y=240, z=134.8, roll=-91, pitch=0.5, yaw=4.8, speed=150, wait=True)
# arm.set_gripper_position(0, wait=True)
# time.sleep(2)
# target_angles=[1.899985,2.553616, -4.397165, -174.286599, 88.076677, -89.501508]
# arm.set_servo_angle(angle=target_angles, speed=50, wait=True)






######################################################

        # #Slot1 approach position
# target_angles=[100.069256, 2.553616, -4.397165, -174.286599, 88.076677, -89.501508]
# arm.set_servo_angle(angle=target_angles, speed=45, wait=True)
# time.sleep(1)
# arm.set_gripper_position(120, wait=True)
# #Slot1 pick position
# arm.set_position(x=-32.6, y=309.6, z=134.3, roll=-91.4, pitch=0, yaw=6.6, speed=150, wait=True)
# print("#1 insert - ", arm.get_servo_angle())
# arm.set_gripper_position(0, wait=True)
# time.sleep(1)
# #Slot1 pull out position
# arm.set_position(x=-36.4, y=240, z=134.8, roll=-91, pitch=0.5, yaw=4.8, speed=150, wait=True)
# print("#1 extract - ", arm.get_servo_angle())
# time.sleep(2)
 
# #moving on device circle near to Slot1
# target_angles=[100.100024, -15.599979, 5.400013, -177.699995, 81.49998, -88.900017]
# arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
 
# # #PED4 Approach position
# target_angles=[30.808123, -15.599979, 5.400013, -177.699995, 81.49998, -88.900017]
# arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
 
 
# # #PED4 insert position
# ## arm.set_position(x=267.3, y=152.1, z=156.3, roll=-88.1, pitch=0.9, yaw=-62,speed=150, wait=True)
# ## time.sleep(2)
 
# # ## PED4 withdraw position
# ## arm.set_position(x=183.5, y=102.1, z=156.3, roll=-88.1, pitch=0.9, yaw=-62,speed=150, wait=True)
# ## time.sleep(2)
 
# # PED4 approach position
# arm.set_position(x=182, y=104.3, z=173, roll=-88.2, pitch=0.9, yaw=-61.2,speed=150, wait=True)
# # ## PED4 tap position
# arm.set_position(x=242, y=230.7, z=173, roll=-88.2, pitch=0.9, yaw=-61.2,speed=150, wait=True)
# time.sleep(2)
# # PED4 approach position
# arm.set_position(x=182, y=104.3, z=173, roll=-88.2, pitch=0.9, yaw=-61.2,speed=150, wait=True)
 
# target_angles=[30.808123, -15.599979, 5.400013, -177.699995, 81.49998, -88.900017]
# arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
 
# #moving on device circle near to Slot1
# target_angles=[100.100024, -15.599979, 5.400013, -177.699995, 81.49998, -88.900017]
# arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
 
# time.sleep(2)
# #Slot1 approach position
# target_angles = [100.069256, 2.553616, -4.397165, -174.286599, 88.076677, -89.501508]
# arm.set_servo_angle(angle=target_angles, speed=50, wait=True)
# time.sleep(2)
# arm.set_position(x=-32.6, y=309.6, z=134.3, roll=-91.4, pitch=0, yaw=6.6, speed=120, wait=True)
# arm.set_gripper_position(60, wait=True)
# arm.set_position(x=-36.4, y=240, z=134.8, roll=-91, pitch=0.5, yaw=4.8, speed=150, wait=True)
# arm.set_gripper_position(0, wait=True)
# time.sleep(2)
# target_angles=[1.899985,2.553616, -4.397165, -174.286599, 88.076677, -89.501508]
# arm.set_servo_angle(angle=target_angles, speed=50, wait=True)