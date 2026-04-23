# Updated API - Store and Env Parameters Implementation

## Summary

The Robotic Arm Control API has been successfully updated with two new optional parameters for the `POST /api/v1/arm/control` endpoint:

- **store** (string): 4-digit numeric store identifier (e.g., "0001", "0050", "0100")
- **env** (string): Environment selector - either "qa" or "stg"

---

## What Was Implemented

### 1. **Request Validation** ✓
- `store` parameter: Must be exactly 4 digits
- `env` parameter: Must be either "qa" or "stg"
- Both parameters are optional
- Invalid values are rejected with helpful error messages

### 2. **Data Models Updated** ✓
- `QueuedRequest` class now includes `store` and `env` fields
- Fields are properly tracked through request lifecycle
- `to_dict()` method includes both fields

### 3. **API Routes Updated** ✓
- POST endpoint accepts store and env parameters
- Parameters are logged with all API calls
- GET request status endpoint includes store and env in response

### 4. **Queue Manager Updated** ✓
- `enqueue_request()` method accepts and stores store/env
- Parameters passed through to request objects
- Preserved across queue processing

### 5. **Logging Enhanced** ✓
- Store and env logged in API calls log with all requests

---

## Usage Examples

### Request with Store and Environment

```bash
curl -X POST http://127.0.0.1:5000/api/v1/arm/control \
  -H "Content-Type: application/json" \
  -d '{
    "ped": "pedestal1",
    "card": "card_A",
    "type": "move",
    "store": "0050",
    "env": "qa"
  }'
```

### Success Response

```json
{
  "status": "queued",
  "message": "Request queued successfully",
  "request_id": "req_1771452872_b3e84f06",
  "queue_position": 0,
  "estimated_wait_time": 1
}
```

### Error Response (Invalid Store)

```json
{
  "status": "error",
  "error_code": "INVALID_PARAMETER",
  "message": "Field 'store' must be exactly 4 digits (e.g., '0001')"
}
```

### Error Response (Invalid Env)

```json
{
  "status": "error",
  "error_code": "INVALID_PARAMETER",
  "message": "Invalid 'env' value. Valid options: qa, stg"
}
```

### Get Request Status

```bash
curl http://127.0.0.1:5000/api/v1/request/req_1771452872_b3e84f06 | python -m json.tool
```

Response includes store and env:
```json
{
  "request_id": "req_1771452872_b3e84f06",
  "status": "completed",
  "card": "card_A",
  "action": "tap",
  "store": "0050",
  "env": "qa",
  "priority": "normal",
  "created_at": "2026-02-18T14:07:00.340209Z",
  "completed_at": "2026-02-18T15:14:32.791187Z",
  "result": "OK: Executed move on card_A (ped=pedestal1)"
}
```

---

## Request Validation Rules

### Store Parameter
- **Type**: String (required format)
- **Format**: Exactly 4 digits
- **Valid**: "0001", "0050", "0100", "9999"
- **Invalid**: "1", "123", "12345", "ABCD"

### Environment Parameter
- **Type**: String
- **Valid Values**: "qa", "stg"
- **Invalid**: "prod", "dev", "production", "staging"

### Example Valid Requests

```python
# Request 1: QA environment, store 0050
{
  "card": "card_1",
  "action": "tap",
  "store": "0050",
  "env": "qa"
}

# Request 2: STG environment, store 0100
{
  "card": "card_2",
  "action": "release",
  "store": "0100",
  "env": "stg"
}

# Request 3: No store/env (backward compatible)
{
  "card": "card_3",
  "action": "move"
  "store": "0100",
  "env": "stg"
}
```

---

## Files Modified

1. **`app/utils/validators.py`**
   - Added `VALID_ENVIRONMENTS = ["qa", "stg"]`
   - Added store validation (4 digits)
   - Added env validation (qa or stg)

2. **`app/models/request.py`**
   - Added `store: Optional[str] = None` field to QueuedRequest
   - Added `env: Optional[str] = None` field to QueuedRequest
   - Updated `to_dict()` method to include store and env

3. **`app/api/routes.py`**
   - Updated `control_arm()` to extract store and env parameters
   - Updated `enqueue_request()` call to pass store and env
   - Updated params logging to include store and env
   - Updated `get_request_status()` response to include store and env

4. **`app/core/queue_manager.py`**
   - Updated `enqueue_request()` signature to accept store and env
   - Updated QueuedRequest creation to pass store and env

---

## Testing Verification

### Test 1: Valid QA Request ✓
```
store: "0050", env: "qa"
Result: 201 Created - Request queued successfully
```

### Test 2: Valid STG Request ✓
```
store: "0100", env: "stg"
Result: 201 Created - Request queued successfully
```

### Test 3: No Store/Env (Backward Compatible) ✓
```
No store or env parameters
Result: 201 Created - Request queued successfully
```

### Test 4: Invalid Store (3 digits) ✓
Via validator test:
```python
store: "123", env: "qa"
Result: Validation FAILED
Error: "Field 'store' must be exactly 4 digits (e.g., '0001')"
```

### Test 5: Invalid Environment ✓
Via validator test:
```python
store: "0001", env: "prod"
Result: Validation FAILED
Error: "Invalid 'env' value. Valid options: qa, stg"
```

---

## API Documentation Update

The API documentation in `docs/API.md` should be updated to include:

### New Parameters Section

```markdown
#### Optional Parameters

- **store** (string, optional): 4-digit store identifier
  - Format: Exactly 4 digits (e.g., "0001", "0050")
  - Used to specify which retail store location
  - Default: None

- **env** (string, optional): Environment identifier
  - Valid values: "qa", "stg"
  - qa: Quality Assurance environment
  - stg: Staging environment
  - Default: None
```

---

## Backward Compatibility

✓ **Fully backward compatible** - both parameters are optional
- Existing requests without store/env continue to work
- Store and env default to None
- No breaking changes to existing API

---

## Database/Logging Implications

- **API Calls Log**: Now includes store and env in logged parameters
- **Request Registry**: Store and env persisted with request objects
- **Queue Status**: Store and env included in request tracking
- **Request Status Endpoint**: Returns store and env in response

---

## Python Test

```python
from app.utils.validators import RequestValidator

# Valid request
is_valid, msg = RequestValidator.validate_request({
    'card': 'c1',
    'action': 'move',
    'store': '0001',
    'env': 'qa'
})
# Result: is_valid = True

# Invalid store
is_valid, msg = RequestValidator.validate_request({
    'card': 'c1',
    'action': 'move',
    'store': '123',  # Only 3 digits!
    'env': 'qa'
})
# Result: is_valid = False
# Message: "Field 'store' must be exactly 4 digits (e.g., '0001')"

# Invalid env
is_valid, msg = RequestValidator.validate_request({
    'card': 'c1',
    'action': 'move',
    'store': '0001',
    'env': 'prod'  # Invalid!
})
# Result: is_valid = False
# Message: "Invalid 'env' value. Valid options: qa, stg"
```

---

## Next Steps

1. **Update API Documentation** (`docs/API.md`) with new parameter descriptions
2. **Update README** (`docs/README.md`) to mention store and env parameters
3. **Update DEPLOYMENT.md** if needed with examples
4. **Add to ARCHITECTURE.md** explaining parameter handling

---

## Test File Created

A comprehensive test script has been created at:
```
c:\Users\pabandi\OneDrive - Discount Tire\Padmanabh\Vision\Robotic Arm\interactRobot\test_new_params.py
```

Run it with:
```bash
python test_new_params.py
```

---
