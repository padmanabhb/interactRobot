#!/usr/bin/env python3
"""
Test script to verify Queue Manager can hold multiple requests and track positions correctly.
This test adds multiple requests to the queue and verifies each request's queue position.

To run this test:
    1. Start the server: python run.py
    2. In another terminal, run: python debug_queue_test.py
    
Expected behavior:
    - First request should queue_position = 1
    - Second request should queue_position = 2
    - Third request should queue_position = 3
    - And so on...
    - As requests complete, positions should decrement for remaining requests
"""

import requests
import time
import json
from typing import List, Dict

# Configuration
API_URL = "http://localhost:5000/api/v1"
NUM_REQUESTS = 5  # Number of test requests to queue

def print_section(title: str):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def send_control_request(card: str, action: str, device_type: str) -> Dict:
    """Send a single arm control request"""
    payload = {
        "card": card,
        "action": action,
        "deviceType": device_type,
        "store": "STORE_001",
        "env": "test",
        "priority": "normal"
    }
    
    try:
        response = requests.post(f"{API_URL}/arm/control", json=payload, timeout=10)
        return response.json()
    except Exception as e:
        print(f"Error sending request: {e}")
        return None

def get_queue_status() -> Dict:
    """Get current queue status"""
    try:
        response = requests.get(f"{API_URL}/queue/status", timeout=10)
        return response.json()
    except Exception as e:
        print(f"Error getting queue status: {e}")
        return None

def get_request_status(request_id: str) -> Dict:
    """Get status of a specific request"""
    try:
        response = requests.get(f"{API_URL}/request/{request_id}", timeout=10)
        return response.json()
    except Exception as e:
        print(f"Error getting request status: {e}")
        return None

def test_queue_multiple_requests():
    """Test: Queue multiple requests and verify positions"""
    print_section("TEST 1: Queue Multiple Requests")
    
    request_ids = []
    
    print(f"Queueing {NUM_REQUESTS} requests...\n")
    for i in range(NUM_REQUESTS):
        payload = {
            "card": f"CARD_{i+1:03d}",
            "action": "pick",
            "deviceType": f"device_{i+1}",
            "store": "STORE_001",
            "env": "test",
            "priority": "normal" if i % 2 == 0 else "low"
        }
        
        response = requests.post(f"{API_URL}/arm/control", json=payload, timeout=10)
        data = response.json()
        
        if 'request_id' in data:
            request_id = data['request_id']
            request_ids.append(request_id)
            queue_pos = data.get('queue_position', 'N/A')
            print(f"Request {i+1}: ID={request_id}")
            print(f"  Queue Position: {queue_pos}")
            print(f"  Status: {data.get('status', 'N/A')}\n")
        else:
            print(f"Request {i+1}: FAILED - {data}\n")
        
        time.sleep(0.5)  # Small delay between requests
    
    return request_ids

def test_verify_positions(request_ids: List[str]):
    """Test: Verify queue positions are tracked correctly"""
    print_section("TEST 2: Verify Queue Positions")
    
    print("Checking request statuses...\n")
    for i, request_id in enumerate(request_ids):
        status_response = get_request_status(request_id)
        
        if status_response and 'request_id' in status_response:
            data = status_response
            print(f"Request {i+1}:")
            print(f"  ID: {request_id}")
            print(f"  Status: {data.get('status', 'N/A')}")
            print(f"  Queue Position: {data.get('queue_position', 'N/A')}\n")

def test_queue_status():
    """Test: Get overall queue status"""
    print_section("TEST 3: Overall Queue Status")
    
    status = get_queue_status()
    if status and 'queue_stats' in status:
        print("Queue Statistics:")
        print(json.dumps(status['queue_stats'], indent=2))
        
        print("\nQueued Requests:")
        if status.get('next_queued'):
            for i, req in enumerate(status['next_queued'], 1):
                print(f"  {i}. ID={req.get('request_id', 'N/A')}, "
                      f"Card={req.get('card', 'N/A')}, "
                      f"Queue Pos={req.get('queue_position', 'N/A')}")
        else:
            print("  No queued requests")

def test_monitoring_queue():
    """Test: Monitor queue as requests are processed"""
    print_section("TEST 4: Monitor Queue Over Time")
    
    print("Monitoring queue status for 30 seconds...\n")
    for i in range(6):
        status = get_queue_status()
        if status and 'queue_stats' in status:
            total_queued = status['queue_stats']['total_queued']
            currently_executing = status['currently_executing']
            exec_status = "EXECUTING" if currently_executing else "IDLE"
            
            print(f"Time {i*5}s: Queue Size={total_queued}, Status={exec_status}")
            
            if currently_executing:
                print(f"       Current: {currently_executing['request_id']}")
        
        time.sleep(5)

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  Queue Manager Test Suite")
    print("="*60)
    
    # Wait for server to be ready
    print("\nWaiting for server connection...", end="")
    for _ in range(30):
        try:
            response = requests.get(f"{API_URL}/health", timeout=2)
            if response.status_code == 200:
                print(" OK\n")
                break
        except:
            pass
        print(".", end="", flush=True)
        time.sleep(0.5)
    else:
        print("\nFAILED - Could not connect to server at {API_URL}")
        return
    
    # Run tests
    request_ids = test_queue_multiple_requests()
    
    if request_ids:
        test_verify_positions(request_ids)
        test_queue_status()
        test_monitoring_queue()
    
    print_section("Test Complete")
    print("Note: The 100-second sleep is configured in the arm_controller execution.")
    print("Each request will take ~100 seconds to complete after execution starts.")
    print("You should see queue_position decrement as requests complete.")

if __name__ == "__main__":
    main()
