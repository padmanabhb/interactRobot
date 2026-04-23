from flask import Blueprint, request, jsonify
import time
from app.api.request import ResponseModel, QueuedRequest
from app.api.validators import RequestValidator
from app.utils.logger import log_api_call, log_validation_failed, log_validation_passed
from datetime import datetime

bp = Blueprint('api', __name__, url_prefix='/api/v1')

def get_client_ip():
    """Get client IP address"""
    if request.headers.getlist("X-Forwarded-For"):
        return request.headers.getlist("X-Forwarded-For")[0]
    return request.remote_addr or "unknown"

def create_response(status, message, code, data=None, request_id=None, error_code=None):
    """Create standardized response"""
    response_data = ResponseModel(
        status=status,
        message=message,
        code=code,
        request_id=request_id,
        data=data or {},
        error_code=error_code,
        timestamp=datetime.utcnow().isoformat() + 'Z'
    )
    return jsonify(response_data.to_dict()), code

@bp.route('/arm/control', methods=['POST'])
def control_arm():
    """Queue a new robotic arm control command"""
    start_time = time.time()
    client_ip = get_client_ip()

    try:
        # Validate request content
        if not request.is_json:
            log_validation_failed("INVALID_CONTENT_ACTION", "Content-Type is not application/json")
            return create_response("error", "Request must be JSON", 400, error_code="INVALID_CONTENT_ACTION")

        data = request.get_json()

        # Validate request data
        is_valid, validation_msg = RequestValidator.validate_request(data)
        if not is_valid:
            log_validation_failed("INVALID_PARAMETER", validation_msg)
            return create_response("error", validation_msg, 400, error_code="INVALID_PARAMETER")

        # Extract parameters
        card = RequestValidator.sanitize_string(data['card'])
        action = RequestValidator.sanitize_string(data['action'])
        deviceType = RequestValidator.sanitize_string(data['deviceType'])
        store = data.get('store', None)
        env = data.get('env', None)
        priority = data.get('priority', 'normal')
        timeout = data.get('timeout', 30)
        

        # Log validation success
        execution_time_ms = int((time.time() - start_time) * 1000)
        log_validation_passed("pending", execution_time_ms)

        # Enqueue request
        from app import queue_manager
        try:
            request_id, is_duplicate = queue_manager.enqueue_request(
                card=card,
                action=action,
                store=store,
                env=env,
                deviceType=deviceType,
                priority=priority,
                timeout=timeout,
            )
        except Exception as e:
            return create_response("error", str(e), 503, error_code="QUEUE_FULL")
        print("before queue position")
        # Get queue position "TEMP COMMENTED OUT FOR TESTING"
        queued_request = queue_manager.get_request_status(request_id)
        queue_pos = queued_request.queue_position if queued_request else 0
        print("after queue position")
        # Log API call
        params = {'card': card, 'action': action, 'deviceType': deviceType, 'store': store, 'env': env}
        log_api_call('POST', '/api/v1/arm/control', client_ip, params, 201, request_id)

        # Return response
        response_data = {
            'request_id': request_id,
            'status': 'queued',
            'queue_position': queue_pos,
            'estimated_wait_time': max(1, queue_pos * 5),
            'message': 'Duplicate request detected - reusing existing request_id' if is_duplicate else 'Request queued successfully'
        }

        if is_duplicate:
            return create_response("duplicate", response_data['message'], 201, data=response_data, request_id=request_id)
        else:
            return create_response("queued", response_data['message'], 201, data=response_data, request_id=request_id)
        
    except Exception as e:
        log_api_call('POST', '/api/v1/arm/control', client_ip, None, 500, None)
        return create_response("error", f"Internal server error: {str(e)}", 500, error_code="INTERNAL_ERROR")

@bp.route('/queue/status', methods=['GET'])
def get_queue_status():
    """Get current queue status"""
    client_ip = get_client_ip()

    try:
        from app import queue_manager
        status = queue_manager.get_queue_status()

        log_api_call('GET', '/api/v1/queue/status', client_ip, None, 200, None)

        response_data = {
            'queue_stats': {
                'total_queued': status['total_queued'],
                'requests_processed_total': status['stats']['requests_processed'],
                'average_execution_time': round(status['stats']['average_execution_time'], 2),
                'uptime_seconds': status['stats']['uptime_seconds']
            },
            'currently_executing': status['currently_executing'],
            'next_queued': status['next_queued']
        }

        return create_response("success", "Queue status retrieved", 200, data=response_data)

    except Exception as e:
        return create_response("error", str(e), 500, error_code="INTERNAL_ERROR")

@bp.route('/health', methods=['GET'])
def health_check():
    """Get system health status"""
    client_ip = get_client_ip()

    try:
        from app import queue_manager
        health = queue_manager.get_health_status()

        log_api_call('GET', '/api/v1/health', client_ip, None, 200, None)

        response_data = {
            'api_status': health['api_status'],
            'arm_status': health['arm_status'],
            'queue_status': health['queue_status'],
            'queue_length': health['queue_length'],
            'requests_processed': health['requests_processed'],
            'average_execution_time': round(health['average_execution_time'], 2),
            'uptime_seconds': health['uptime_seconds'],
            'version': '1.0.0'
        }

        return create_response("success", "System healthy", 200, data=response_data)

    except Exception as e:
        return create_response("error", str(e), 500, error_code="INTERNAL_ERROR")

@bp.route('/request/<request_id>', methods=['GET'])
def get_request_status(request_id):
    """Get status of a specific request"""
    client_ip = get_client_ip()

    try:
        from app import queue_manager
        queued_request = queue_manager.get_request_status(request_id)

        if not queued_request:
            log_api_call('GET', f'/api/v1/request/{request_id}', client_ip, None, 404, request_id)
            return create_response("error", "Request not found", 404, request_id=request_id, error_code="REQUEST_NOT_FOUND")

        log_api_call('GET', f'/api/v1/request/{request_id}', client_ip, None, 200, request_id)

        response_data = {
            'request_id': request_id,
            'status': queued_request.status,
            'card': queued_request.card,
            'action': queued_request.action,
            'deviceType': queued_request.deviceType,
            'store': queued_request.store,
            'env': queued_request.env,
            'priority': queued_request.priority,            
            'created_at': datetime.fromtimestamp(queued_request.created_at).isoformat() + 'Z',
            'started_at': datetime.fromtimestamp(queued_request.started_at).isoformat() + 'Z' if queued_request.started_at else None,
            'completed_at': datetime.fromtimestamp(queued_request.completed_at).isoformat() + 'Z' if queued_request.completed_at else None,
            'result': queued_request.result,
            'error': queued_request.error
        }

        return create_response("success", "Request status retrieved", 200, data=response_data, request_id=request_id)

    except Exception as e:
        return create_response("error", str(e), 500, request_id=request_id, error_code="INTERNAL_ERROR")

@bp.route('/request/<request_id>/cancel', methods=['POST'])
def cancel_request(request_id):
    """Cancel a queued request"""
    client_ip = get_client_ip()

    try:
        from app import queue_manager
        success, message = queue_manager.cancel_request(request_id)

        if not success:
            log_api_call('POST', f'/api/v1/request/{request_id}/cancel', client_ip, None, 400, request_id)
            return create_response("error", message, 400, request_id=request_id, error_code="CANCEL_FAILED")

        log_api_call('POST', f'/api/v1/request/{request_id}/cancel', client_ip, None, 200, request_id)

        response_data = {
            'request_id': request_id,
            'status': 'cancelled',
            'message': 'Request cancelled successfully'
        }

        return create_response("success", "Request cancelled", 200, data=response_data, request_id=request_id)

    except Exception as e:
        return create_response("error", str(e), 500, request_id=request_id, error_code="INTERNAL_ERROR")

@bp.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return create_response("error", "Endpoint not found", 404, error_code="NOT_FOUND")

@bp.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return create_response("error", "Internal server error", 500, error_code="INTERNAL_ERROR")
