import logging
import logging.handlers
import os
from app.config import Config

class Logger:
    """Centralized logging configuration"""

    @staticmethod
    def setup_logging(app):
        """Configure logging for the application"""
        os.makedirs(Config.LOG_DIR, exist_ok=True)

        # Remove default Flask logger
        if app.logger.hasHandlers():
            app.logger.handlers.clear()

        # Create loggers
        loggers = {
            'api_calls': 'api_calls.log',
            'queue_status': 'queue_status.log',
            'execution': 'execution.log',
            'errors': 'errors.log'
        }

        for logger_name, filename in loggers.items():
            logger = logging.getLogger(f'robotic_arm.{logger_name}')
            logger.setLevel(logging.DEBUG)
            logger.handlers.clear()

            # Create rotating file handler
            if logger_name == 'api_calls':
                max_bytes, backup_count = 200 * 1024 * 1024, 5
            elif logger_name == 'queue_status':
                max_bytes, backup_count = 100 * 1024 * 1024, 3
            elif logger_name == 'execution':
                max_bytes, backup_count = 200 * 1024 * 1024, 5
            else:  # errors
                max_bytes, backup_count = 150 * 1024 * 1024, 10

            log_file = os.path.join(Config.LOG_DIR, filename)
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count
            )

            # Create formatter
            formatter = logging.Formatter(
                fmt=Config.LOG_FORMAT,
                datefmt=Config.LOG_DATE_FORMAT
            )
            file_handler.setFormatter(formatter)
            file_handler.setLevel(logging.DEBUG)
            logger.addHandler(file_handler)

            # Console handler for development
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            console_handler.setLevel(getattr(logging, Config.LOG_LEVEL))
            logger.addHandler(console_handler)

        return loggers

# Create logger instances
api_logger = logging.getLogger('robotic_arm.api_calls')
queue_logger = logging.getLogger('robotic_arm.queue_status')
exec_logger = logging.getLogger('robotic_arm.execution')
error_logger = logging.getLogger('robotic_arm.errors')

def log_api_call(method, endpoint, ip_address, params, status_code, request_id=None):
    """Log API call"""
    message = f"API_CALL | method={method} | endpoint={endpoint} | ip={ip_address} | status={status_code} | request_id={request_id}"
    if params:
        params_str = ' | '.join([f"{k}={v}" for k, v in params.items()])
        message += f" | {params_str}"
    api_logger.info(message)

def log_validation_passed(request_id, execution_time_ms):
    """Log validation passed"""
    api_logger.info(f"VALIDATION_PASSED | request_id={request_id} | execution_time_ms={execution_time_ms}")

def log_validation_failed(error_code, details):
    """Log validation failure"""
    error_logger.error(f"VALIDATION_FAILED | error_code={error_code} | details={details}")

def log_request_queued(request_id, queue_length, priority):
    """Log request queued"""
    queue_logger.info(f"REQUEST_QUEUED | request_id={request_id} | queue_length={queue_length} | priority={priority}")

def log_queue_status_update(total_queued, executing_id, avg_wait_time):
    """Log queue status update"""
    queue_logger.info(f"QUEUE_UPDATE | total_queued={total_queued} | executing={executing_id} | avg_wait_time={avg_wait_time:.1f}s")

def log_queue_buildup(queued_count, oldest_age_sec):
    """Log queue buildup warning"""
    queue_logger.warning(f"QUEUE_BUILDUP | queued_requests={queued_count} | oldest_age={oldest_age_sec:.1f}s")

def log_execution_start(request_id, card, action, store, deviceType, env, wait_time_sec):
    """Log execution start"""
    exec_logger.info(f"EXECUTION_START | request_id={request_id} | card={card} | action={action} | deviceType={deviceType} | store={store} | env={env} | wait_time={wait_time_sec:.1f}s")

def log_execution_progress(request_id, progress_percent, elapsed_time_sec):
    """Log execution progress"""
    exec_logger.debug(f"EXECUTION_PROGRESS | request_id={request_id} | progress={progress_percent}% | elapsed_time={elapsed_time_sec:.1f}s")

def log_execution_success(request_id, total_time_sec, result):
    """Log execution success"""
    exec_logger.info(f"EXECUTION_SUCCESS | request_id={request_id} | total_time={total_time_sec:.1f}s | result={result}")

def log_execution_failure(request_id, error_msg, total_time_sec):
    """Log execution failure"""
    error_logger.error(f"EXECUTION_FAILED | request_id={request_id} | error={error_msg} | total_time={total_time_sec:.1f}s")

def log_timeout_error(request_id, timeout_seconds):
    """Log timeout error"""
    error_logger.error(f"EXECUTION_TIMEOUT | request_id={request_id} | timeout_seconds={timeout_seconds}")

def log_duplicate_request(card, action, store, deviceType, env, original_request_id):
    """Log duplicate request detection"""
    queue_logger.info(f"DUPLICATE_DETECTED | card={card} | action={action} | deviceType={deviceType} | store={store} | env={env} | original_request_id={original_request_id}")

def log_arm_connection_error(error_msg):
    """Log arm connection error"""
    error_logger.error(f"ARM_CONNECTION_ERROR | error={error_msg}")

def log_request_receivedToRobot(card, action, store, deviceType, env,):
    """Log arm connection error"""
    queue_logger.info(f"REQUEST_RECEIVED_BY_ROBOT | card={card} | action={action} | deviceType={deviceType} | store={store} | env={env}")

def log_general_info(methodName, data):
    """Log arm connection error"""
    queue_logger.info(f"GENERAL_INFO | MethodName={methodName} | Info={data}")
