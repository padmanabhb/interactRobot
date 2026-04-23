# Robotic Arm Control API

A Python Flask-based REST API for controlling a robotic arm with sequential request queueing, comprehensive logging, and network accessibility.

## Features

✨ **Core Features:**
- RESTful API for robotic arm control
- Thread-safe request queuing with priority support
- Sequential request execution (one at a time)
- Automatic duplicate request detection
- Real-time queue status monitoring
- Comprehensive logging system with log rotation
- Network accessible from any computer on same LAN
- Health check and system monitoring endpoints

📊 **Logging:**
- API calls logging (endpoint, IP, parameters, status)
- Queue status updates
- Execution progress and results
- Error tracking and debugging

🔒 **Queue Management:**
- Priority-based request ordering (high, normal, low)
- Request timeout handling
- Duplicate prevention with fingerprinting
- Automatic cleanup of old requests
- Queue status visibility

## Quick Start

### Installation

1. **Clone or download the project:**
```bash
cd "c:\Users\pabandi\OneDrive - Discount Tire\Padmanabh\Vision\Robotic Arm\interactRobot"
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

### Running the Server

1. **Start the API server:**
```bash
python run.py
```

2. **You should see output like:**
```
╔════════════════════════════════════════════════════════════╗
║     Robotic Arm Control API - Server Started              ║
╠════════════════════════════════════════════════════════════╣
║  Server: http://0.0.0.0:5000                              ║
║  API Base: http://0.0.0.0:5000/api/v1                     ║
║  Health Check: http://0.0.0.0:5000/api/v1/health          ║
║  Queue Status: http://0.0.0.0:5000/api/v1/queue/status    ║
```

3. **Server is ready to accept requests on port 5000**

### Testing Locally

1. **Check health status:**
```bash
curl http://127.0.0.1:5000/api/v1/health
```

2. **Queue a command:**
```bash
curl -X POST http://127.0.0.1:5000/api/v1/arm/control \
  -H "Content-Type: application/json" \
  -d '{"ped":"pedestal1","card":"card_A","type":"move"}'
```

3. **Check queue status:**
```bash
curl http://127.0.0.1:5000/api/v1/queue/status
```

4. **Get request status:**
```bash
curl http://127.0.0.1:5000/api/v1/request/{request_id}
```

## API Endpoints

### POST /api/v1/arm/control
Queue a new robotic arm control command.

**Request:**
```json
{
  "ped": "pedestal1",
  "card": "card_A",
  "type": "move",
  "priority": "normal",
  "timeout": 30
}
```

**Response (201):**
```json
{
  "status": "queued",
  "message": "Request queued successfully",
  "request_id": "req_1708346745_abc123",
  "queue_position": 2,
  "estimated_wait_time": 10
}
```

---

### GET /api/v1/queue/status
Get current queue status and executing request.

**Response (200):**
```json
{
  "status": "success",
  "queue_stats": {
    "total_queued": 2,
    "requests_processed_total": 5,
    "average_execution_time": 4.2,
    "uptime_seconds": 3600
  },
  "currently_executing": {
    "request_id": "req_1708346750_xyz789",
    "ped": "pedestal1",
    "status": "executing",
    "elapsed_time": 2.5
  },
  "next_queued": [...]
}
```

---

### GET /api/v1/health
Get system health and status.

**Response (200):**
```json
{
  "status": "success",
  "api_status": "healthy",
  "arm_status": "ready",
  "queue_status": "active",
  "queue_length": 3,
  "requests_processed": 10,
  "average_execution_time": 4.1,
  "uptime_seconds": 3600,
  "version": "1.0.0"
}
```

---

### GET /api/v1/request/{request_id}
Get status of a specific request.

**Response (200):**
```json
{
  "status": "success",
  "request_id": "req_1708346745_abc123",
  "status": "completed",
  "ped": "pedestal1",
  "card": "card_A",
  "type": "move",
  "result": "OK: Executed move on card_A (ped=pedestal1)",
  "created_at": "2026-02-18T10:45:45Z",
  "completed_at": "2026-02-18T10:46:00Z"
}
```

---

### POST /api/v1/request/{request_id}/cancel
Cancel a queued request.

**Response (200):**
```json
{
  "status": "success",
  "request_id": "req_1708346745_abc123",
  "message": "Request cancelled successfully"
}
```

## Valid Parameters

### Parameter: type
Valid command types:
- `move` - Move the arm
- `grip` - Grip with end effector
- `release` - Release grip
- `rotate` - Rotate the arm
- `stop` - Stop current movement

### Parameter: priority
Valid priority levels:
- `low` - Low priority (executes last)
- `normal` - Normal priority (default)
- `high` - High priority (executes first)

## Logs

All logs are stored in the `logs/` directory with automatic rotation:

- **api_calls.log** - All API requests and responses
- **queue_status.log** - Queue operations and updates
- **execution.log** - Command execution details
- **errors.log** - Errors and failures

View logs:
```bash
tail -f logs/api_calls.log
tail -f logs/execution.log
```

## Accessing from Other Computers

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed instructions on:
- Finding your machine's network IP
- Configuring Windows Firewall
- Accessing the API from other computers on the same network
- Troubleshooting network connectivity

## Documentation

- **[API.md](docs/API.md)** - Complete API reference with examples
- **[DEPLOYMENT.md](docs/DEPLOYMENT.md)** - Network setup and deployment guide
- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System architecture and design details

## Configuration

Configure the API by editing `app/config.py`:

- `FLASK_HOST` - Server host (default: 0.0.0.0)
- `FLASK_PORT` - Server port (default: 5000)
- `QUEUE_MAX_SIZE` - Maximum queue size (default: 100)
- `REQUEST_TIMEOUT` - Default timeout per request (default: 30 seconds)
- `ARM_SERIAL_PORT` - Serial port for arm (default: COM3 on Windows)

## Requirements

- Python 3.7+
- Flask 2.3.0
- Flask-CORS 4.0.0
- pyserial 3.5 (for real arm control)

See `requirements.txt` for complete list.

## Development

### Environment Variables

Set environment variables to customize behavior:

```bash
export FLASK_HOST=0.0.0.0
export FLASK_PORT=5000
export FLASK_DEBUG=True
```

### Running in Production

Use Gunicorn for production:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

## Troubleshooting

### Port 5000 Already in Use
Change the port:
```bash
export FLASK_PORT=8000
python run.py
```

### Cannot Connect from Other Computer
1. Check firewall allows Python.exe
2. Ensure both computers are on same network
3. Use correct IP address (find with `ipconfig`)

### Requests Not Executing
1. Check arm connection status: `GET /api/v1/health`
2. Review error logs: `tail -f logs/errors.log`
3. Verify arm parameters (ped, card, type)

## License

MIT License

## Support

For issues or questions:
1. Check logs in `logs/` directory
2. Review [API.md](docs/API.md) for endpoint details
3. See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for system design
