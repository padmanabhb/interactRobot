class CardPickDrop:
    def __init__(self, arm) -> None:
        self.arm = arm

    def pickCard(self,initialPosition,pickupPosition):
        self.arm.set_position(x=215, y=-170, z=394, roll=-87.3, pitch=0,yaw=-118.8, speed=120, wait=True)
        self.arm.set_position(x=285, y=-199.5, z=394, roll=-87.3, pitch=0,yaw=-118.8, speed=120, wait=True) # Slot1
        self.arm.set_gripper_position(60, wait=True)        
        self.arm.set_position(x=215, y=-170, z=394, roll=-87.3, pitch=0,yaw=-118.8, speed=120, wait=True)        
        self.arm.set_gripper_position(0, wait=True)        
        self.arm.set_position(x=240.6, y=76.4, z=70.2, roll=-90, pitch=0,yaw=-93, speed=120, wait=True)        
        self.arm.set_position(x=220, y=-177, z=394, roll=-87.3, pitch=0,yaw=-118.8, speed=120, wait=True)

    def dropCard(self,initialPosition,pickupPosition):
        self.arm.set_position(x=215, y=-170, z=394, roll=-87.3, pitch=0,yaw=-118.8, speed=120, wait=True)
        self.arm.set_position(x=285, y=-199.5, z=394, roll=-87.3, pitch=0,yaw=-118.8, speed=120, wait=True) # Slot1
        self.arm.set_gripper_position(60, wait=True)        
        self.arm.set_position(x=215, y=-170, z=394, roll=-87.3, pitch=0,yaw=-118.8, speed=120, wait=True)        
        self.arm.set_gripper_position(0, wait=True)        
        self.arm.set_position(x=240.6, y=76.4, z=70.2, roll=-90, pitch=0,yaw=-93, speed=120, wait=True)        
        self.arm.set_position(x=220, y=-177, z=394, roll=-87.3, pitch=0,yaw=-118.8, speed=120, wait=True)