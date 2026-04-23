# API Reference

Complete reference for all endpoints of the Robotic Arm Control API.

## Base URL

```
http://{HOST}:5000/api/v1
```

Replace `{HOST}` with:
- `localhost` or `127.0.0.1` - for local access
- Your machine IP (e.g., `192.168.1.100`) - for network access

## Endpoints

### 1. Control Arm Command

**POST** `/arm/control`

Queue a new robotic arm control command for execution.

**Request Headers:**
```http
Content-Type: application/json
```

**Request Body:**
```json
{
  "ped": "string (required)",
  "card": "string (required)",
  "type": "string (required)",
  "priority": "string (optional: 'low', 'normal', 'high')",
  "timeout": "integer (optional: 1-300 seconds)"
}
```

**Parameters:**

- **ped** (string, required): Pedal/pedestal identifier
  - Min length: 1 character
  - Max length: 255 characters
  - Example: `"pedestal1"`, `"ped_A"`

- **card** (string, required): Card/command identifier
  - Min length: 1 character
  - Max length: 255 characters
  - Example: `"card_A"`, `"position_1"`

- **type** (string, required): Type of command to execute
  - Valid values: `"move"`, `"grip"`, `"release"`, `"rotate"`, `"stop"`
  - Example: `"move"`

- **priority** (string, optional): Request priority level
  - Default: `"normal"`
  - Valid values: `"low"`, `"normal"`, `"high"`
  - `"high"` requests execute before `"normal"` requests

- **timeout** (integer, optional): Maximum execution time in seconds
  - Default: 30
  - Min: 1, Max: 300
  - Example: 45

**Success Response (201 Created):**
```json
{
  "status": "queued",
  "message": "Request queued successfully",
  "request_id": "req_1708346745_a1b2c3d4",
  "queue_position": 2,
  "estimated_wait_time": 10,
  "timestamp": "2026-02-18T10:45:45.123Z"
}
```

**Duplicate Response (201 Created):**
```json
{
  "status": "duplicate",
  "message": "Duplicate request detected - reusing existing request_id",
  "request_id": "req_1708346745_a1b2c3d4",
  "queue_position": 1,
  "estimated_wait_time": 5,
  "timestamp": "2026-02-18T10:45:46.000Z"
}
```

**Error Response (400 Bad Request):**
```json
{
  "status": "error",
  "error_code": "INVALID_PARAMETER",
  "message": "Invalid value for parameter 'type'",
  "error_details": {
    "valid_options": ["move", "grip", "release", "rotate", "stop"]
  },
  "timestamp": "2026-02-18T10:45:45.123Z"
}
```

**Error Response (503 Service Unavailable):**
```json
{
  "status": "error",
  "error_code": "QUEUE_FULL",
  "message": "Queue is full, try again later",
  "timestamp": "2026-02-18T10:45:45.123Z"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/v1/arm/control \
  -H "Content-Type: application/json" \
  -d '{
    "ped": "pedestal1",
    "card": "card_A",
    "type": "move",
    "priority": "normal",
    "timeout": 30
  }'
```

**Python Example:**
```python
import requests

response = requests.post(
    'http://localhost:5000/api/v1/arm/control',
    json={
        'ped': 'pedestal1',
        'card': 'card_A',
        'type': 'move',
        'priority': 'high',
        'timeout': 45
    }
)

print(response.json())
request_id = response.json()['request_id']
```

---

### 2. Get Queue Status

**GET** `/queue/status`

Get current queue status including executing request and queued items.

**Request Headers:**
```http
Accept: application/json
```

**Query Parameters:** None

**Success Response (200 OK):**
```json
{
  "status": "success",
  "message": "Queue status retrieved",
  "queue_stats": {
    "total_queued": 3,
    "requests_processed_total": 15,
    "average_execution_time": 4.2,
    "uptime_seconds": 7200
  },
  "currently_executing": {
    "request_id": "req_1708346750_xyz789",
    "ped": "pedestal1",
    "card": "card_A",
    "type": "move",
    "status": "executing",
    "started_at": "2026-02-18T10:46:10Z",
    "elapsed_time": 5.23
  },
  "next_queued": [
    {
      "request_id": "req_1708346751_abc123",
      "ped": "pedestal1",
      "card": "card_B",
      "type": "grip",
      "priority": "normal",
      "status": "queued",
      "created_at": 1708346751.234,
      "queue_position": 0
    }
  ],
  "timestamp": "2026-02-18T10:46:15.123Z"
}
```

**Response Fields:**

- **queue_stats**: Overall queue statistics
  - `total_queued`: Number of requests in queue
  - `requests_processed_total`: Total requests processed since server start
  - `average_execution_time`: Average time per request in seconds
  - `uptime_seconds`: Server uptime in seconds

- **currently_executing**: Currently executing request (null if none)
  - `request_id`: Unique request identifier
  - `elapsed_time`: Time running in seconds
  - `status`: Always "executing" in this field

- **next_queued**: Array of next requests (up to 5 items)

**cURL Example:**
```bash
curl http://localhost:5000/api/v1/queue/status
```

**Python Example:**
```python
import requests

response = requests.get('http://localhost:5000/api/v1/queue/status')
status = response.json()

print(f"Queue length: {status['queue_stats']['total_queued']}")
print(f"Currently executing: {status['currently_executing']['request_id']}")
```

---

### 3. Health Check

**GET** `/health`

Check system health and status.

**Request Headers:**
```http
Accept: application/json
```

**Query Parameters:** None

**Success Response (200 OK):**
```json
{
  "status": "success",
  "message": "System healthy",
  "api_status": "healthy",
  "arm_status": "ready",
  "queue_status": "active",
  "queue_length": 0,
  "requests_processed": 100,
  "average_execution_time": 4.5,
  "uptime_seconds": 3600,
  "version": "1.0.0",
  "timestamp": "2026-02-18T10:45:45.123Z"
}
```

**Response Fields:**

- **api_status**: Flask API status (`"healthy"` or `"degraded"`)
- **arm_status**: Robotic arm connection status (`"ready"` or `"disconnected"`)
- **queue_status**: Queue system status (`"active"` or `"paused"`)
- **queue_length**: Current number of queued requests
- **requests_processed**: Total requests processed
- **average_execution_time**: Average execution time per request
- **uptime_seconds**: Server uptime
- **version**: API version

**cURL Example:**
```bash
curl http://localhost:5000/api/v1/health
```

**Bash Script Example:**
```bash
#!/bin/bash
HEALTH=$(curl -s http://localhost:5000/api/v1/health | grep '"api_status"')
if [[ $HEALTH == *"healthy"* ]]; then
    echo "API is healthy ✓"
else
    echo "API is not healthy ✗"
fi
```

---

### 4. Get Request Status

**GET** `/request/{request_id}`

Get status of a specific request.

**Path Parameters:**

- **request_id** (string): Unique request identifier from queue response
  - Format: `req_1708346745_a1b2c3d4`

**Request Headers:**
```http
Accept: application/json
```

**Success Response (200 OK):**
```json
{
  "status": "success",
  "message": "Request status retrieved",
  "request_id": "req_1708346745_a1b2c3d4",
  "status": "completed",
  "ped": "pedestal1",
  "card": "card_A",
  "type": "move",
  "priority": "normal",
  "created_at": "2026-02-18T10:45:45Z",
  "started_at": "2026-02-18T10:46:10Z",
  "completed_at": "2026-02-18T10:46:15Z",
  "result": "OK: Executed move on card_A (ped=pedestal1)",
  "error": null,
  "timestamp": "2026-02-18T10:46:20.123Z"
}
```

**Request Status Values:**

- `"queued"`: Waiting in queue
- `"executing"`: Currently being executed
- `"completed"`: Successfully finished
- `"failed"`: Execution failed
- `"cancelled"`: Cancelled by user

**Not Found Response (404 Not Found):**
```json
{
  "status": "error",
  "error_code": "REQUEST_NOT_FOUND",
  "message": "Request not found",
  "request_id": "req_invalid_12345",
  "timestamp": "2026-02-18T10:45:45.123Z"
}
```

**cURL Example:**
```bash
curl http://localhost:5000/api/v1/request/req_1708346745_a1b2c3d4
```

**Python Example:**
```python
import requests
import time

# Queue a request
queue_resp = requests.post(
    'http://localhost:5000/api/v1/arm/control',
    json={'ped': 'p1', 'card': 'c1', 'type': 'move'}
)
request_id = queue_resp.json()['request_id']

# Check status until completion
for i in range(60):  # Try for 60 seconds
    status_resp = requests.get(
        f'http://localhost:5000/api/v1/request/{request_id}'
    )
    status = status_resp.json()['status']

    if status in ['completed', 'failed', 'cancelled']:
        print(f"Request {status}: {status_resp.json()['result']}")
        break

    print(f"Request status: {status}")
    time.sleep(1)
```

---

### 5. Cancel Request

**POST** `/request/{request_id}/cancel`

Cancel a queued request.

**Path Parameters:**

- **request_id** (string): Unique request identifier

**Request Headers:**
```http
Content-Type: application/json
```

**Request Body:** (empty or {})

**Success Response (200 OK):**
```json
{
  "status": "success",
  "message": "Request cancelled",
  "request_id": "req_1708346745_a1b2c3d4",
  "status": "cancelled",
  "message": "Request cancelled successfully",
  "timestamp": "2026-02-18T10:45:50.123Z"
}
```

**Error Response (400 Bad Request) - Already Executing:**
```json
{
  "status": "error",
  "error_code": "CANCEL_FAILED",
  "message": "Cannot cancel executing request",
  "request_id": "req_1708346745_a1b2c3d4",
  "timestamp": "2026-02-18T10:45:50.123Z"
}
```

**Error Response (404 Not Found):**
```json
{
  "status": "error",
  "error_code": "REQUEST_NOT_FOUND",
  "message": "Request not found",
  "request_id": "req_invalid_12345",
  "timestamp": "2026-02-18T10:45:50.123Z"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/v1/request/req_1708346745_a1b2c3d4/cancel
```

**Python Example:**
```python
import requests

request_id = "req_1708346745_a1b2c3d4"

response = requests.post(
    f'http://localhost:5000/api/v1/request/{request_id}/cancel'
)

if response.status_code == 200:
    print("Request cancelled successfully")
else:
    print(f"Error: {response.json()['message']}")
```

---

## HTTP Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK - Request successful | GET health check |
| 201 | Created - Resource created | POST new request |
| 400 | Bad Request - Invalid input | Invalid parameters |
| 404 | Not Found - Resource not found | Invalid request_id |
| 500 | Internal Server Error | Unexpected error |
| 503 | Service Unavailable | Queue full |

---

## Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| INVALID_CONTENT_TYPE | 400 | Content-Type is not application/json |
| INVALID_PARAMETER | 400 | Parameter validation failed |
| INVALID_JSON | 400 | Invalid JSON in request body |
| INVALID_FIELD_TYPE | 400 | Field type mismatch |
| MISSING_REQUIRED_FIELD | 400 | Required field missing |
| QUEUE_FULL | 503 | Queue is at max capacity |
| ARM_UNAVAILABLE | 503 | Arm connection lost |
| REQUEST_NOT_FOUND | 404 | Request ID not found |
| CANCEL_FAILED | 400 | Cannot cancel this request |
| INTERNAL_ERROR | 500 | Unexpected server error |

---

## Rate Limiting & Limits

- **Max queue size**: 100 requests
- **Max request body**: 10 KB
- **Max parameter length**: 255 characters each
- **Request timeout**: 1-300 seconds
- **Duplicate check window**: 10 seconds
- **Request TTL**: 1 hour (old requests auto-cleaned)

---

## Complete Examples

### Example 1: Simple Command Flow

```bash
#!/bin/bash

# 1. Health check
echo "=== Health Check ==="
curl http://localhost:5000/api/v1/health

# 2. Queue a command
echo -e "\n=== Queue Command ==="
RESPONSE=$(curl -s -X POST http://localhost:5000/api/v1/arm/control \
  -H "Content-Type: application/json" \
  -d '{"ped":"p1","card":"c1","type":"move"}')

REQUEST_ID=$(echo $RESPONSE | grep -o '"request_id":"[^"]*"' | cut -d'"' -f4)
echo "Request ID: $REQUEST_ID"

# 3. Check queue
echo -e "\n=== Queue Status ==="
curl http://localhost:5000/api/v1/queue/status

# 4. Monitor request
echo -e "\n=== Monitor Request ==="
for i in {1..10}; do
  curl -s http://localhost:5000/api/v1/request/$REQUEST_ID | grep '"status"'
  sleep 1
done
```

### Example 2: Python Client

```python
#!/usr/bin/env python3
import requests
import time

BASE_URL = "http://localhost:5000/api/v1"

class RoboticArmClient:
    def __init__(self, base_url):
        self.base_url = base_url

    def queue_command(self, ped, card, type_cmd, priority="normal"):
        """Queue a command"""
        response = requests.post(
            f"{self.base_url}/arm/control",
            json={
                "ped": ped,
                "card": card,
                "type": type_cmd,
                "priority": priority
            }
        )
        return response.json()

    def get_status(self, request_id):
        """Get request status"""
        response = requests.get(f"{self.base_url}/request/{request_id}")
        return response.json()

    def wait_for_completion(self, request_id, timeout=60):
        """Wait for request to complete"""
        start = time.time()
        while time.time() - start < timeout:
            status = self.get_status(request_id)
            if status['status'] in ['completed', 'failed', 'cancelled']:
                return status
            time.sleep(1)
        return None

# Usage
client = RoboticArmClient(BASE_URL)

# Queue command
result = client.queue_command("pedestal1", "card_A", "move")
request_id = result['request_id']
print(f"Queued: {request_id}")

# Wait for completion
final_status = client.wait_for_completion(request_id)
print(f"Result: {final_status['result']}")
```

---

## Additional Resources

- [README.md](README.md) - Quick start
- [DEPLOYMENT.md](DEPLOYMENT.md) - Network setup
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design
