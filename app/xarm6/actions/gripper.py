class Gripper:
 
 def __init__(self, arm) -> None:
        self.arm = arm
    
 def close(self):
        """close the gripper"""
        self.arm.set_gripper_position(0, wait=True)
        
 def open(self, arm):
        """open the gripper"""
        self.arm.set_gripper_position(60, wait=True)