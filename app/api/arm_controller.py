import threading
import time
from app.config import Config
from app.utils.logger import log_execution_progress, log_arm_connection_error

class ArmController:
    """Interface for controlling the robotic arm"""

    def __init__(self):
        self.connected = True  # Assume connected for development
        self.last_command = None
        self.lock = threading.Lock()
        self.execution_simulated = True  # Simulate arm movement for testing

    def connect(self):
        """Connect to robotic arm via serial port"""
        try:
            if self.execution_simulated:
                self.connected = True
                return True

            # For real serial connection:
            # import serial
            # self.serial_port = serial.Serial(
            #     port=Config.ARM_SERIAL_PORT,
            #     baudrate=Config.ARM_BAUD_RATE,
            #     timeout=Config.ARM_TIMEOUT
            # )
            # self.connected = True
            # return True
        except Exception as e:
            log_arm_connection_error(str(e))
            self.connected = False
            return False

    def disconnect(self):
        """Disconnect from robotic arm"""
        try:
            if hasattr(self, 'serial_port') and self.serial_port:
                self.serial_port.close()
            self.connected = False
        except Exception as e:
            log_arm_connection_error(str(e))

    def execute_command(self, card: str, action: str, deviceType:str, env:str, store:str, timeout: int = 30, request_id: str = None):
        """Execute command on robotic arm"""
        if not self.connected:
            return False, "Arm not connected"

        with self.lock:
            try:
                # Simulate command execution with progress updates
                start_time = time.time()
                total_steps = 10
                execution_time = min(timeout, 5)  # Simulate execution time

                for step in range(total_steps):
                    if request_id:
                        progress_percent = ((step + 1) / total_steps) * 100
                        elapsed = time.time() - start_time
                        log_execution_progress(request_id, int(progress_percent), elapsed)

                    time.sleep(execution_time / total_steps)

                # Command execution successful
                result = f"OK: Executed action {action} using {card})"
                self.last_command = {
                    'card': card,
                    'action': action,
                    'env' : env,
                    'deviceType' : deviceType,
                    'store' : store,
                    'status': 'success',
                    'timestamp': time.time(),
                    'result': result
                }
                return True, result

            except Exception as e:
                error_msg = f"Failed to execute command: {str(e)}"
                self.last_command = {
                    'card': card,
                    'action': action,
                    'env' : env,
                    'deviceType' : deviceType,
                    'store' : store,
                    'status': 'failed',
                    'timestamp': time.time(),
                    'error': error_msg
                }
                log_arm_connection_error(error_msg)
                return False, error_msg

    def get_status(self):
        """Get current arm status"""
        if not self.connected:
            return "disconnected"
        return "ready"

    def is_connected(self):
        """Check if arm is connected"""
        return self.connected

    def get_last_command(self):
        """Get details of last executed command"""
        return self.last_command
