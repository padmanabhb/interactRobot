# System Architecture

Complete design and architecture of the Robotic Arm Control API system.

## Overview

The Robotic Arm Control API is a thread-safe, queued request processing system built with Flask. It receives API requests from clients, queues them sequentially, and processes them one at a time through a background worker thread.

```
┌─────────────────────────────────────────────────────────┐
│              Robotic Arm Control API                    │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │  Flask HTTP Server (0.0.0.0:5000)              │    │
│  │  - Handles incoming requests                   │    │
│  │  - Validates parameters                        │    │
│  │  - Logs API calls                              │    │
│  └────────────────────────────────────────────────┘    │
│               ▼                                         │
│  ┌────────────────────────────────────────────────┐    │
│  │  Queue Manager                                 │    │
│  │  - Thread-safe request queueing                │    │
│  │  - Duplicate detection                         │    │
│  │  - Request registry/tracking                   │    │
│  │  - Auto-cleanup                                │    │
│  └────────────────────────────────────────────────┘    │
│               ▼                                         │
│  ┌────────────────────────────────────────────────┐    │
│  │  Request Queue (Priority Queue)                │    │
│  │  - FIFO with priority support                  │    │
│  │  - Thread-safe (queue.Queue)                   │    │
│  │  - Max size: 100                               │    │
│  └────────────────────────────────────────────────┘    │
│               ▼                                         │
│  ┌────────────────────────────────────────────────┐    │
│  │  Queue Worker Thread                           │    │
│  │  - Continuously processes queue                │    │
│  │  - Executes requests sequentially              │    │
│  │  - Updates request status                      │    │
│  │  - Handles errors                              │    │
│  └────────────────────────────────────────────────┘    │
│               ▼                                         │
│  ┌────────────────────────────────────────────────┐    │
│  │  Arm Controller                                │    │
│  │  - Serial communication to physical arm        │    │
│  │  - Command execution                           │    │
│  │  - Progress reporting                          │    │
│  │  - Error handling                              │    │
│  └────────────────────────────────────────────────┘    │
│               ▼                                         │
│  ┌────────────────────────────────────────────────┐    │
│  │  Robotic Arm Hardware                          │    │
│  │  - Physical arm mechanism                      │    │
│  │  - Serial port communication                   │    │
│  └────────────────────────────────────────────────┘    │
│                                                         │
│  ┌────────────────────────────────────────────────┐    │
│  │  Logging System                                │    │
│  │  - 4 rotating log files                        │    │
│  │  - API calls                                   │    │
│  │  - Queue operations                            │    │
│  │  - Execution details                           │    │
│  │  - Error tracking                              │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## Request Lifecycle

```
┌────────────────────────────────────────────────────────────┐
│ 1. REQUEST RECEIVED                                        │
│    Client → HTTP POST /api/v1/arm/control                  │
│    Payload: {ped, card, type, priority, timeout}           │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│ 2. VALIDATION                                              │
│    - JSON format check                                     │
│    - Required fields check                                 │
│    - Type validation (all strings)                         │
│    - Field length validation                               │
│    - Value validation (type must be move/grip/etc)         │
│    - Parameter range validation                            │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│ 3. DUPLICATE DETECTION                                     │
│    - Create fingerprint: md5(ped:card:type)               │
│    - Round timestamp to 5-second bucket                    │
│    - Check if identical request in last 10 seconds         │
│    - Return existing request_id if duplicate               │
│    - Otherwise, continue as new request                    │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│ 4. REQUEST OBJECT CREATION                                 │
│    - Generate unique ID: req_{timestamp}_{random}          │
│    - Create QueuedRequest object                           │
│    - Store in request registry (in-memory dict)            │
│    - Event: REQUEST_CREATED                                │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│ 5. QUEUEING                                                │
│    - Add to priority queue                                 │
│    - Priority: high=0, normal=1, low=2                     │
│    - Queue size limits (max 100)                           │
│    - Event: REQUEST_QUEUED                                 │
│    - Log: Queue length, buildup warnings                   │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│ 6. IMMEDIATE RESPONSE TO CLIENT                            │
│    HTTP 201 Created:                                       │
│    {                                                       │
│      "status": "queued",                                   │
│      "request_id": "req_...",                              │
│      "queue_position": 2,                                  │
│      "estimated_wait_time": 10                             │
│    }                                                       │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│ 7. BACKGROUND PROCESSING (Worker Thread)                   │
│    - Continuously monitor request queue                    │
│    - Dequeue highest priority request                      │
│    - Update status: creating → queued → executing          │
│    - Event: EXECUTION_START                                │
│    - Log: Execution start, wait time                       │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│ 8. ARM COMMAND EXECUTION                                   │
│    - Lock arm controller (thread-safe)                     │
│    - Send command via serial port                          │
│    - Receive response                                      │
│    - Report progress (progress %,elapsed time)             │
│    - Event: EXECUTION_PROGRESS (every 10%)                 │
│    - Log: Execution progress                               │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│ 9. COMPLETION/FAILURE                                      │
│    ┌─────────────────────┐        ┌──────────────────┐     │
│    │ SUCCESS             │        │ FAILURE          │     │
│    │ - Status: completed │        │ - Status: failed │     │
│    │ - Store result      │        │ - Store error    │     │
│    │ - Event: ..SUCCESS  │        │ - Event: ..ERROR │     │
│    │ - Log: success      │        │ - Log: failure   │     │
│    └─────────────────────┘        └──────────────────┘     │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│ 10. CLIENT QUERIES STATUS                                  │
│     GET /api/v1/request/{request_id}                       │
│     Response includes:                                     │
│     - status (queued, executing, completed, failed)        │
│     - result or error message                              │
│     - timestamps                                           │
│     - execution time                                       │
└────────────────────────────────────────────────────────────┘
```

---

## Queue Mechanism

### Request Queue Implementation

**Data Structure:** `queue.PriorityQueue`

```python
# Thread-safe FIFO queue with priority support
request_queue = queue.PriorityQueue(maxsize=100)

# Items stored as tuples: (priority, request_id)
# Priority values: 0 (high), 1 (normal), 2 (low)
```

**Producer (API Endpoints):**
- Receives requests from clients
- Validates parameters
- Creates QueuedRequest objects
- Adds to queue: `queue.put((priority, request_id))`
- Returns immediately (non-blocking)

**Consumer (Worker Thread):**
- Continuously dequeues: `queue.get(timeout=1)`
- Executes request sequentially
- Updates request status
- Handles errors
- Loops forever while running

### Priority Ordering

```
High Priority Items (priority=0)
    ▼
    item_1 (high) ← Executes first
    item_2 (high) ← Executes second

Normal Priority Items (priority=1)
    ▼
    item_3 (normal) ← Executes third
    item_4 (normal) ← Executes fourth

Low Priority Items (priority=2)
    ▼
    item_5 (low) ← Executes last
    item_6 (low) ← Executes last
```

### Request Registry

**Data Structure:** `dict` with thread-safe lock

```python
request_registry = {}  # request_id → QueuedRequest object
lock = threading.Lock()

# Every request stored in registry for tracking
registry[request_id] = QueuedRequest(
    request_id="req_...",
    ped="pedestal1",
    card="card_A",
    type="move",
    status="queued",  # or executing, completed, failed
    created_at=time.time(),
    started_at=None,
    completed_at=None,
    result=None,
    lifecycle_events=[...]
)
```

**Uses:**
- Track all requests (past and present)
- Return queue position
- Generate status responses
- Monitor arm execution
- Cleanup old requests

---

## Duplicate Detection

### Mechanism

Prevents duplicate requests within a time window using request fingerprinting.

**Algorithm:**

```python
def is_duplicate(ped, card, type_cmd, current_time):
    # Step 1: Create fingerprint
    data = f"{ped}:{card}:{type_cmd}"
    fingerprint = md5(data.encode()).hexdigest()

    # Step 2: Round time to 5-second bucket
    time_bucket = (int(current_time) // 5) * 5

    # Step 3: Create unique key
    request_key = f"{fingerprint}:{time_bucket}"

    # Step 4: Check cache (last 10 seconds = 2 buckets)
    if request_key in duplicate_cache:
        age = current_time - duplicate_cache[request_key]['timestamp']
        if age < 10:
            return True  # Duplicate detected

    # Step 5: Store as new request
    duplicate_cache[request_key] = {
        'request_id': new_id,
        'timestamp': current_time
    }

    return False  # Not a duplicate
```

**Example:**

```
Request 1: ped=p1, card=c1, type=move at time 100.5s
  → Fingerprint: abc123
  → Time bucket: 100 (100/5*5)
  → Key: abc123:100

Request 2: ped=p1, card=c1, type=move at time 101.2s (0.7 seconds later)
  → Fingerprint: abc123
  → Time bucket: 100 (same bucket)
  → Key: abc123:100 (DUPLICATE!)
  → Returns existing request_id

Request 3: ped=p1, card=c1, type=move at time 106.0s (6 seconds later)
  → Fingerprint: abc123
  → Time bucket: 105 (different bucket)
  → Key: abc123:105 (NEW request)
  → Accepted as new request
```

### Duplicate Cache Cleanup

- Automatic cleanup every 5 minutes
- Removes entries older than 60 seconds
- Prevents memory bloat

---

## Threading & Thread Safety

### Thread Model

```
Main Thread
    ↓
    ├─ Flask HTTP Server (handles requests)
    │   - Validates input
    │   - Interacts with queue_manager
    │   - Returns responses
    │
    └─ Queue Manager
        ├─ Main thread interface
        │   - API endpoint calls: enqueue_request(), cancel_request()
        │
        └─ Worker Thread (daemon, auto-starts)
            - Continuous loop: get from queue → execute → update status
            - Sleeps between items
            - Catches and logs exceptions
```

### Thread Safety Mechanisms

**1. Queue.Queue is thread-safe:**
```python
# Automatically handles locking
request_queue = queue.PriorityQueue()
request_queue.put(item)      # Thread-safe put
item = request_queue.get()   # Thread-safe get
```

**2. Lock for shared resources:**
```python
lock = threading.Lock()

# API thread
with lock:
    request_registry[id] = request  # Protected write

# Worker thread
with lock:
    request = request_registry[id]  # Protected read
    request.status = "executing"    # Protected update
```

**3. Atomic operations:**
```python
# Single dict access/update (atomic in Python)
self.executing_request = None     # Track which request is executing
```

### Race Condition Examples & Solutions

**Example 1: Update request status while API reads it**
```python
# PROBLEM: status = "queued" (from API read)
#          status = "executing" (from worker write)
# Result: Inconsistent state

# SOLUTION: Lock protects both read and write
with lock:
    request.status = "executing"  # Writer holds lock

with lock:
    status = request.status       # Reader holds lock
```

**Example 2: Cancel request while worker is executing**
```python
# PROBLEM: Worker executing, client calls cancel
# Result: request marked as cancelled but execution continues

# SOLUTION: Worker checks status after acquiring lock
with lock:
    if request.status == "cancelled":
        skip_execution()
```

---

## Logging Architecture

### Log Files

**4 rotating log files:**

```
logs/
├── api_calls.log        (200MB max, 5 backups)
│   - POST /api/v1/arm/control
│   - GET /api/v1/queue/status
│   - GET /api/v1/health
│   - Status codes, response times
│
├── queue_status.log     (100MB max, 3 backups)
│   - REQUEST_QUEUED events
│   - QUEUE_UPDATE events
│   - QUEUE_BUILDUP warnings
│   - Queue length changes
│
├── execution.log        (200MB max, 5 backups)
│   - EXECUTION_START events
│   - EXECUTION_PROGRESS events (every 10%)
│   - EXECUTION_SUCCESS events
│   - Execution times, results
│
└── errors.log           (150MB max, 10 backups)
    - Validation failures
    - Execution errors
    - Timeout errors
    - Connection errors
```

### Log Format

```
2026-02-18 10:45:45.123 | INFO | robotic_arm.api_calls | API_CALL | endpoint=/api/v1/arm/control ip=192.168.1.100 status=201 request_id=req_...
```

Structure: `TIMESTAMP | LEVEL | LOGGER_NAME | MESSAGE`

### Rotation Strategy

Each logger uses `RotatingFileHandler`:
- **Size-based rotation**: When file reaches max bytes, rotate
- **Backup count**: Keep specified number of backup files
- **Automatic cleanup**: Old backups automatically removed

Example:
```
api_calls.log       → Current log file
api_calls.log.1     → Oldest backup (rotated first)
api_calls.log.2
api_calls.log.3
api_calls.log.4
api_calls.log.5     → Newest backup (rotated last)
(api_calls.log.6 would be deleted)
```

### Log Levels

- **DEBUG**: Detailed progress information (everything)
- **INFO**: Informational events (normal operation)
- **WARNING**: Warning messages (unusual but not error)
- **ERROR**: Error events (problems)

**Configuration:**
- Console: INFO+ (development)
- File: DEBUG+ (everything)

---

## Performance Characteristics

### Request Processing Time

```
API Receive      ~5ms    (JSON parsing, validation)
├─ Duplicate check          ~1ms
├─ Registry store           ~1ms
└─ Response prepare         ~3ms

Queue Enqueue    ~1ms    (Priority queue put)

Queue Wait       ~0-300s (Depends on queue length)
├─ Typical: ~10 seconds (2 requests in queue)
├─ Peak: ~300 seconds (queue full at 100 items)

Execution        ~5s     (Simulated arm movement)
├─ Serial communication ~2s
├─ Command processing   ~1s
├─ Arm movement         ~2s

Total Time       ~5-310s (Depends on queue position)
```

### Queue Throughput

```
Single request: 5 seconds execution time
Max queue: 100 requests
Sequential processing: 1 request at a time

Throughput = 60 seconds / 5 seconds per request = 12 requests/minute
Max capacity = 100 requests * 5 seconds = 500 seconds = 8.3 minutes
```

### Memory Usage

```
Baseline: ~100 MB (Flask, Python runtime)

Per Request in Registry:
  - QueuedRequest object: ~2 KB
  - Lifecycle events: ~500 bytes
  - Total per request: ~2.5 KB

Max requests in registry: 4000 (1 hour retention)
  × 2.5 KB = 10 MB

Total memory: ~110 MB under typical conditions
```

### CPU Usage

```
Idle: ~0% CPU (waiting for requests)
Processing: ~5-10% CPU (one core actively executing)
Peak: ~15% CPU (multiple threads spinning)
```

---

## Queue Status & Monitoring

### Status Endpoint Response

```python
{
    'total_queued': 5,           # Items waiting
    'currently_executing': {...},# What's running
    'next_queued': [...],        # Next 5 items
    'stats': {
        'requests_processed': 100,
        'average_execution_time': 4.5,
        'uptime_seconds': 3600
    }
}
```

### Health Check Response

```python
{
    'api_status': 'healthy',          # Flask running
    'arm_status': 'ready',            # Arm connected
    'queue_status': 'active',         # Queue running
    'queue_length': 3,                # Items in queue
    'requests_processed': 100,        # Lifetime count
    'average_execution_time': 4.5,    # Seconds
    'uptime_seconds': 3600            # Server uptime
}
```

### Queue Buildup Detection

```python
if queue_length > 5:
    log_queue_buildup(queue_length, oldest_request_age)
    # Example: QUEUE_BUILDUP | queued_requests=8 | oldest_age=45s
```

---

## Error Handling

### Error Categories

**1. Validation Errors (400 Bad Request)**
```json
{
  "error_code": "INVALID_PARAMETER",
  "message": "Invalid value for parameter 'type'",
  "valid_options": ["move", "grip", "release", "rotate", "stop"]
}
```

**2. Resource Errors (404 Not Found)**
```json
{
  "error_code": "REQUEST_NOT_FOUND",
  "message": "Request ID not found"
}
```

**3. Service Errors (503 Service Unavailable)**
```json
{
  "error_code": "QUEUE_FULL",
  "message": "Queue is full, try again later"
}
```

**4. Execution Errors (Logged in execution/errors logs)**
```
ARM_CONNECTION_ERROR
EXECUTION_TIMEOUT
EXECUTION_FAILED
```

### Error Recovery

```python
try:
    success, result = arm_controller.execute_command(...)
except Exception as e:
    # Mark request as failed
    request.status = "failed"
    request.error = str(e)
    # Log the error
    log_execution_failure(request_id, str(e), elapsed_time)
    # Continue processing next request
    continue
```

---

## Configuration & Customization

### File: `app/config.py`

```python
class Config:
    QUEUE_MAX_SIZE = 100              # Max queued requests
    REQUEST_TIMEOUT = 30              # Default timeout in seconds
    ARM_SERIAL_PORT = 'COM3'          # Windows serial port
    # ARM_SERIAL_PORT = '/dev/ttyUSB0' # Linux serial port
    ARM_BAUD_RATE = 115200            # Serial speed
    DUPLICATE_CHECK_WINDOW = 5        # Seconds for fingerprint bucket
    REQUEST_TTL = 3600                # 1 hour auto-cleanup
    QUEUE_CLEANUP_INTERVAL = 300      # 5 minutes cleanup period
    LOG_LEVEL = 'DEBUG'               # or 'INFO', 'WARNING', 'ERROR'
```

### Environment Variables

```bash
export FLASK_HOST=0.0.0.0
export FLASK_PORT=5000
export FLASK_DEBUG=False
export ARM_SERIAL_PORT=/dev/ttyUSB0
```

---

## Deployment Considerations

### Development
- Single instance on one machine
- In-memory queue and registry
- Console + file logging
- Auto-reload enabled

### Production
- Use Gunicorn (WSGI server)
- Multiple workers (4-8 cores)
- External logging (ELK stack, Splunk)
- Systemd service for auto-start
- Monit/supervisor for process management

### Scaling Options (Future)

**Current:** Single machine, single queue
```
        ┌──────────────┐
        │ Flask Server │
        │ Queue Manager│
        │ Arm Control  │
        └──────────────┘
```

**Future:** Distributed with Redis
```
        ┌──────────────┐          ┌──────────────┐
        │ Flask Server1│          │ Flask Server2│
        ├──────────────┤          ├──────────────┤
        │ Redis Client │──────────│ Redis Client │
        └──────────────┘          └──────────────┘
               │                         │
               └─────────────┬───────────┘
                             ▼
                      ┌──────────────┐
                      │ Redis Server │
                      │ (Shared Queue)
                      └──────────────┘
```

---

## Additional Resources

- [README.md](README.md) - Quick start and features
- [API.md](API.md) - API endpoint reference
- [DEPLOYMENT.md](DEPLOYMENT.md) - Network setup
