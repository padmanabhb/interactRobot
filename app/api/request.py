from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, Dict, Any
import json

@dataclass
class RequestLifecycleEvent:
    """Track request lifecycle events"""
    event: str
    timestamp: float
    details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        return {
            'event': self.event,
            'timestamp': self.timestamp,
            'details': self.details
        }

@dataclass
class RequestModel:
    """API Request model"""
    card: str
    action: str
    store: str
    deviceType: str
    env: str
    priority: str = "normal"
    timeout: int = 30
    request_id: Optional[str] = None
    session_id: Optional[str] = None
    client_ip: Optional[str] = None
    created_at: float = field(default_factory=datetime.now().timestamp)

    def to_dict(self):
        return {
            'card': self.card,
            'action': self.action,
            'store': self.store,
            'deviceType': self.deviceType,
            'env': self.env,
            'priority': self.priority,
            'timeout': self.timeout,
            'request_id': self.request_id,
            'session_id': self.session_id,
            'client_ip': self.client_ip,
            'created_at': self.created_at
        }

@dataclass
class ResponseModel:
    """Standardized API response"""
    status: str
    message: str
    code: int = 200
    request_id: Optional[str] = None
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat() + 'Z')
    error_code: Optional[str] = None
    error_details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        response = {
            'status': self.status,
            'message': self.message,
            'timestamp': self.timestamp,
        }
        if self.request_id:
            response['request_id'] = self.request_id
        if self.error_code:
            response['error_code'] = self.error_code
        if self.error_details:
            response['error_details'] = self.error_details
        response.update(self.data)
        return response

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2)

@dataclass
class QueuedRequest:
    """Request queued for execution"""
    request_id: str
    card: str
    action: str
    store: Optional[str] = None
    deviceType: Optional[str] = None
    env: Optional[str] = None
    priority: Optional[str] = None
    timeout: Optional[int] = None
    status: str = "queued"  # queued, executing, completed, failed, cancelled
    created_at: float = field(default_factory=datetime.now().timestamp)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    result: Optional[str] = None
    error: Optional[str] = None
    queue_position: int = -1
    lifecycle_events: list = field(default_factory=list)

    def to_dict(self):
        return {
            'request_id': self.request_id,
            'card': self.card,
            'action': self.action,
            'store': self.store,
            'deviceType': self.deviceType,
            'env': self.env,
            'priority': self.priority,
            'timeout': self.timeout,
            'status': self.status,
            'created_at': self.created_at,
            'started_at': self.started_at,
            'completed_at': self.completed_at,
            'result': self.result,
            'error': self.error,
            'queue_position': self.queue_position,
            'lifecycle_events': [e.to_dict() if hasattr(e, 'to_dict') else e for e in self.lifecycle_events]
        }

    def add_lifecycle_event(self, event: str, details: Dict[str, Any] = None):
        """Add event to lifecycle"""
        self.lifecycle_events.append(RequestLifecycleEvent(
            event=event,
            timestamp=datetime.now().timestamp(),
            details=details or {}
        ))

@dataclass
class HealthStatus:
    """System health status"""
    api_status: str
    arm_status: str
    queue_status: str
    uptime_seconds: int
    requests_processed_total: int
    queue_length: int
    last_execution_time: float
    version: str
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat() + 'Z')

    def to_dict(self):
        return {
            'api_status': self.api_status,
            'arm_status': self.arm_status,
            'queue_status': self.queue_status,
            'uptime_seconds': self.uptime_seconds,
            'requests_processed_total': self.requests_processed_total,
            'queue_length': self.queue_length,
            'last_execution_time': self.last_execution_time,
            'version': self.version,
            'timestamp': self.timestamp
        }
