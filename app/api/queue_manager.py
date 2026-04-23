import queue
import threading
import time
import hashlib
import uuid
import os
import app.xarm6.main
from datetime import datetime, timedelta
from app.config import Config
from app.api.request import QueuedRequest
from app.utils.logger import (
    log_request_queued, log_queue_status_update, log_queue_buildup,
    log_execution_start, log_execution_success, log_execution_failure,
    log_duplicate_request, log_timeout_error
)
from app.api.arm_controller import ArmController

class QueueManager:
    """Manages request queuing with thread-safe operations"""

    def __init__(self, max_queue_size=None):
        if max_queue_size is None:
            max_queue_size = Config.QUEUE_MAX_SIZE
        self.max_queue_size = max_queue_size
        self.request_queue = queue.PriorityQueue(maxsize=max_queue_size)
        self.request_registry = {}  # request_id -> QueuedRequest
        self.duplicate_cache = {}   # fingerprint -> request_id
        self.lock = threading.Lock()
        self.executing_request = None
        self.worker_thread = None
        self.is_running = False
        self.arm_controller = ArmController()
        self.arm_controller.connect()
        self.requests_processed = 0
        self.total_execution_time = 0
        self.start_time = time.time()
        self.last_queue_status_update = time.time()

    def start(self):
        """Start the queue worker thread"""
        if not self.is_running:
            self.is_running = True
            self.worker_thread = threading.Thread(target=self._process_queue_worker, daemon=True)
            self.worker_thread.start()

    def stop(self):
        """Stop the queue worker thread"""
        self.is_running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5)

    def _generate_request_id(self):
        """Generate unique request ID"""
        timestamp = int(time.time())
        random_suffix = str(uuid.uuid4())[:8]
        return f"req_{timestamp}_{random_suffix}"

    def _create_fingerprint(self, card: str, action: str, store: str = None, deviceType: str = None, env: str = None):
        """Create fingerprint for duplicate detection"""
        data = f"{card}:{action}:{store}:{deviceType}:{env}"
        fingerprint = hashlib.md5(data.encode()).hexdigest()
        time_bucket = (int(time.time()) // 5) * 5
        return f"{fingerprint}:{time_bucket}"

    def _check_duplicate(self, card: str, action: str, store: str = None, deviceType: str = None, env: str = None):
        """Check if request is duplicate within time window"""
        fingerprint = self._create_fingerprint(card, action, store, deviceType, env)

        with self.lock:
            if fingerprint in self.duplicate_cache:
                cached_entry = self.duplicate_cache[fingerprint]
                age = time.time() - cached_entry['timestamp']
                if age < Config.DUPLICATE_CHECK_WINDOW * 2:  # 10 second window
                    log_duplicate_request(card, action, deviceType, cached_entry['request_id'])
                    return True, cached_entry['request_id']

            # Store new request
            self.duplicate_cache[fingerprint] = {
                'request_id': None,  # Will be set after enqueue
                'timestamp': time.time()
            }
            return False, None

    def _cleanup_duplicate_cache(self):
        """Remove old entries from duplicate cache"""
        current_time = time.time()
        expired = [k for k, v in self.duplicate_cache.items()
                   if current_time - v['timestamp'] > 60]
        for k in expired:
            del self.duplicate_cache[k]

    def _cleanup_registry(self):
        """Remove old completed requests from registry"""
        current_time = time.time()
        expired_ids = []
        with self.lock:
            for req_id, req in self.request_registry.items():
                if req.status in ['completed', 'failed', 'cancelled']:
                    age = current_time - (req.completed_at or req.created_at)
                    if age > Config.REQUEST_TTL:
                        expired_ids.append(req_id)

        for req_id in expired_ids:
            with self.lock:
                del self.request_registry[req_id]

    def enqueue_request(self, card: str, action: str, deviceType: str = None, store: str = None, env: str = None, priority: str = "normal", timeout: int = 30):
        """Enqueue a new request"""
        # Check for duplicates
        is_dup, dup_request_id = self._check_duplicate(card, action, store, deviceType, env)
        if is_dup:
            return dup_request_id, True  # Return existing request_id with duplicate flag

        # Create request
        request_id = self._generate_request_id()
        request = QueuedRequest(
            request_id=request_id,
            card=card,
            action=action,
            store=store,
            env=env,
            deviceType=deviceType,
            priority=priority,
            timeout=timeout,
        )
        request.add_lifecycle_event("REQUEST_CREATED", {"ip": "localhost"})

        # Store in registry
        with self.lock:
            self.request_registry[request_id] = request
            self.duplicate_cache[self._create_fingerprint(card, action, store, deviceType, env)]['request_id'] = request_id

        # Add to queue with priority
        priority_value = {'high': 0, 'normal': 1, 'low': 2}.get(priority, 1)
        try:
            self.request_queue.put((priority_value, request_id), block=False)
            request.add_lifecycle_event("REQUEST_QUEUED")
            queue_length = self.request_queue.qsize()
            
            # Update queue position for all queued requests
            with self.lock:
                position = 1
                for _, req_id in list(self.request_queue.queue):
                    if req_id in self.request_registry:
                        self.request_registry[req_id].queue_position = position
                        position += 1
            
            log_request_queued(request_id, queue_length, priority)

            # Check for queue buildup
            if queue_length > 5:
                oldest_request = self._get_oldest_request()
                if oldest_request:
                    age = time.time() - oldest_request.created_at
                    log_queue_buildup(queue_length, age)

            return request_id, False  # Return request_id with no duplicate flag
        except queue.Full:
            with self.lock:
                del self.request_registry[request_id]
            raise Exception("Queue is full")

    def get_queue_status(self):
        """Get current queue status"""
        with self.lock:
            queue_items = []
            try:
                # Peek at queue items (this is a workaround - queue.Queue doesn't allow direct iteration)
                items_copy = list(self.request_queue.queue)[:5]
                for _, req_id in items_copy:
                    if req_id in self.request_registry:
                        queue_items.append(self.request_registry[req_id])
            except:
                pass

            executing = None
            if self.executing_request and self.executing_request in self.request_registry:
                exec_req = self.request_registry[self.executing_request]
                executing = {
                    'request_id': exec_req.request_id,
                    'card': exec_req.card,
                    'action': exec_req.action,
                    'env' : exec_req.env,
                    'store' : exec_req.store, 
                    'deviceType' : exec_req.deviceType,
                    'status': exec_req.status,
                    'started_at': exec_req.started_at,
                    'elapsed_time': time.time() - exec_req.started_at if exec_req.started_at else 0
                }

            total_queued = self.request_queue.qsize()
            avg_wait_time = 0
            if self.requests_processed > 0 and total_queued > 0:
                avg_wait_time = self.total_execution_time / self.requests_processed

            return {
                'total_queued': total_queued,
                'currently_executing': executing,
                'next_queued': [self._request_to_dict(r) for r in queue_items],
                'stats': {
                    'requests_processed': self.requests_processed,
                    'average_execution_time': avg_wait_time,
                    'uptime_seconds': time.time() - self.start_time
                }
            }

    def get_request_status(self, request_id: str):
        """Get status of specific request"""
        with self.lock:
            if request_id not in self.request_registry:
                return None
            return self.request_registry[request_id]

    def cancel_request(self, request_id: str):
        """Cancel a queued request"""
        with self.lock:
            if request_id not in self.request_registry:
                return False, "Request not found"

            request = self.request_registry[request_id]
            if request.status == "executing":
                return False, "Cannot cancel executing request"
            if request.status in ["completed", "failed", "cancelled"]:
                return False, f"Request already {request.status}"

            request.status = "cancelled"
            request.add_lifecycle_event("REQUEST_CANCELLED")
            return True, "Request cancelled"

    def _get_oldest_request(self):
        """Get oldest request in registry"""
        if not self.request_registry:
            return None
        return min(self.request_registry.values(), key=lambda r: r.created_at)

    def _request_to_dict(self, request: QueuedRequest):
        """Convert request to dict for API response"""
        return {
            'request_id': request.request_id,
            'card': request.card,
            'action': request.action,
            'store': request.store,
            'deviceType': request.deviceType,
            'env': request.env,
            'priority': request.priority,
            'status': request.status,
            'created_at': request.created_at,
            'queue_position': request.queue_position
        }

    def _process_queue_worker(self):
        """Background worker that processes queue sequentially"""
        while self.is_running:
            try:
                # Periodic cleanup
                if time.time() - self.last_queue_status_update > 30:  # Every 30 seconds
                    self._cleanup_duplicate_cache()
                    self._cleanup_registry()
                    self.last_queue_status_update = time.time()

                # Get next request from queue (with timeout to allow cleanup)
                try:
                    priority, request_id = self.request_queue.get(timeout=1)
                except queue.Empty:
                    continue

                # Skip if request doesn't exist or already cancelled
                with self.lock:
                    if request_id not in self.request_registry:
                        continue
                    request = self.request_registry[request_id]
                    if request.status == "cancelled":
                        continue
                    # Update queue positions for remaining requests
                    position = 1
                    for _, req_id in list(self.request_queue.queue):
                        if req_id in self.request_registry and req_id != request_id:
                            self.request_registry[req_id].queue_position = position
                            position += 1

                # Execute request
                self._execute_request(request)

            except Exception as e:
                print(f"Queue worker error: {str(e)}")
                time.sleep(0.1)

    def _execute_request(self, request: QueuedRequest):
        """Execute a single request"""
        request_id = request.request_id
        self.executing_request = request_id

        with self.lock:
            request.status = "executing"
            request.started_at = time.time()

        request.add_lifecycle_event("EXECUTION_START")
        wait_time = request.started_at - request.created_at
        log_execution_start(request_id, request.card, request.action, request.store, request.deviceType, request.env, wait_time)

        try:
            # Execute on arm controller
            # app.xarm6.main.PerfromAction.performAction(request.card,request.action,request.deviceType,request.store,request.env)
            success, result = self.arm_controller.execute_command(
                card=request.card,
                action=request.action,
                store=request.store,
                env=request.env,
                deviceType=request.deviceType,
                timeout=request.timeout,
                request_id=request_id
            )
            # Add configurable delay for testing
            if Config.EXECUTION_DELAY_SECONDS > 0:
                time.sleep(Config.EXECUTION_DELAY_SECONDS)
            with self.lock:
                request.completed_at = time.time()
                execution_time = request.completed_at - request.started_at
                self.total_execution_time += execution_time
                self.requests_processed += 1
                

                if success:
                    request.status = "completed"
                    request.result = result
                    request.add_lifecycle_event("EXECUTION_SUCCESS", {"result": result})
                    log_execution_success(request_id, execution_time, result)
                else:
                    request.status = "failed"
                    request.error = result
                    request.add_lifecycle_event("EXECUTION_FAILED", {"error": result})
                    log_execution_failure(request_id, result, execution_time)

        except Exception as e:
            with self.lock:
                request.completed_at = time.time()
                request.status = "failed"
                request.error = str(e)
                request.add_lifecycle_event("EXECUTION_ERROR", {"error": str(e)})

            execution_time = request.completed_at - request.started_at
            log_execution_failure(request_id, str(e), execution_time)

        finally:
            self.executing_request = None

    def get_health_status(self):
        """Get system health status"""
        return {
            'api_status': 'healthy',
            'arm_status': 'ready' if self.arm_controller.is_connected() else 'disconnected',
            'queue_status': 'active',
            'queue_length': self.request_queue.qsize(),
            'requests_processed': self.requests_processed,
            'uptime_seconds': int(time.time() - self.start_time),
            'average_execution_time': self.total_execution_time / self.requests_processed if self.requests_processed > 0 else 0
        }
