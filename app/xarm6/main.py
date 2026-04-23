#!/usr/bin/env python3
 
import os
import sys
import time
import math
import time
import app.xarm6.actions.tap
import app.xarm6.actions.insert
import app.core.xarm.wrapper.xarm_api
import app.utils.dataFrame
import pandas as pd
from app.core.xarm.wrapper import XArmAPI
from app.utils.logger import (
    log_request_receivedToRobot, log_general_info
)
 
# Instantiation API
# arm = XArmAPI('192.168.1.232')
# time.sleep(0.2)
 
# #Clean error and warn
# if arm.warn_code != 0:
#     arm.clean_warn()
# if arm.error_code != 0:
#     arm.clean_error()
 
# #Enable the robot
# arm.motion_enable(enable=True)
 
# #Set mode and state
# arm.set_mode(0)
# arm.set_state(0)
# arm.set_gripper_enable(True)
# arm.set_gripper_mode(0)
# arm.set_gripper_position(0, wait=True)
# arm.set_gripper_position(50, wait=True)

# #PED1 Home
# arm.set_position(x=240.6, y=76.4, z=70.2, roll=-90, pitch=0,yaw=-93, speed=120, wait=True)
# time.sleep(2)

class PerfromAction:

    def performAction(card, action, deviceType, store, env):
        card = card.lower()
        action = action.lower()
        deviceType = deviceType.lower()
        store = store
        env = env.lower()

        log_request_receivedToRobot(card,action,store,deviceType,env)
        
        cardSlot: str = app.utils.dataFrame.GetDataFromCSV.getSlotForCard(card)
        log_general_info(f"getSlotForCard","Found cardSlot position for: "+ cardSlot + " for card: "+ card)
        ped: str = app.utils.dataFrame.GetDataFromCSV.getPED(store, env)
        log_general_info(f"getSlotForCard","Found positions for PED: "+ ped + " for store: " + store + " and env: " + env)
        
        if action.lower() == "tap":
            """"""
            # app.xarm6.actions.tap.Tap.tapAction(arm, cardSlot, pedPosition)
        elif action.lower() == "insert":
            # app.xarm6.actions.insert.Insert.insertAction(arm, cardSlot, ped)
            app.xarm6.actions.insert.Insert.insertAction( cardSlot, ped)







        
    
    
    




if __name__ == "__main__":
    perfromAction = PerfromAction()


