import os
from datetime import datetime

class Config:
    """Base configuration"""
    FLASK_ENV = 'development'
    QUEUE_MAX_SIZE = 10
    REQUEST_TIMEOUT = 30
    EXECUTION_DELAY_SECONDS = 0  # delay between requests for testing (0 = no delay)
    LOG_LEVEL = 'INFO'
    LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')

    # Arm configuration
    ARM_SERIAL_PORT = 'COM3'  # Change to '/dev/ttyUSB0' on Linux/Mac
    ARM_BAUD_RATE = 115200
    ARM_TIMEOUT = 5

    # Queue settings
    DUPLICATE_CHECK_WINDOW = 5  # seconds
    REQUEST_TTL = 3600  # 1 hour
    QUEUE_CLEANUP_INTERVAL = 300  # 5 minutes

    # API settings
    API_VERSION = 'v1'
    MAX_REQUEST_SIZE = 10240  # 10KB

    # Logging format
    LOG_FORMAT = '%(asctime)s.%(msecs)03d | %(levelname)-8s | %(name)s | %(message)s'
    LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = 'WARNING'
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'
    TESTING = True
    QUEUE_MAX_SIZE = 3
    EXECUTION_DELAY_SECONDS = 0 # 2 second delay for testing

# Default config
config = DevelopmentConfig()
