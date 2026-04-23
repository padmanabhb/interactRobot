#!/usr/bin/env python3
"""Debug script to trace validation flow"""
# import requests
import json
import sys

BASE_URL = "http://127.0.0.1:5000/api/v1"

def test_validator_directly():
    """Test the validator in isolation"""
    print("\n" + "="*70)
    print("TESTING VALIDATOR DIRECTLY (Not via API)")
    print("="*70 + "\n")

    sys.path.insert(0, '/app' if __name__ == '__main__' else '')
    from app.api.validators import RequestValidator

    # Test 1: Valid store-env combo
    test_data_1 = {
        'card': 'test',
        'action': 'move',
        'store': '0050',  # QA store
        'deviceType': 'M440',
        'env': 'qa'       # QA env
    }
    is_valid, msg = RequestValidator.validate_request(test_data_1)
    print(f"Test 1 - Valid (0050, qa): is_valid={is_valid}, msg='{msg}'")

    # Test 2: Invalid store-env combo (store is for QA but env is STG)
    test_data_2 = {
        'card': 'test',
        'action': 'move',
        'store': '0050',  # QA store
        'deviceType': 'M440',
        'env': 'stg'      # STG env (should fail)
    }
    is_valid, msg = RequestValidator.validate_request(test_data_2)
    print(f"Test 2 - Invalid (0050, stg): is_valid={is_valid}, msg='{msg}'")

    # Test 3: Invalid store-env combo (store is for STG but env is QA)
    test_data_3 = {
        'ped': 'test',
        'card': 'test',
        'type': 'move',
        'store': '0100',  # STG store
        'env': 'qa'       # QA env (should fail)
    }
    is_valid, msg = RequestValidator.validate_request(test_data_3)
    print(f"Test 3 - Invalid (0100, qa): is_valid={is_valid}, msg='{msg}'")

def test_api_directly():
    """Test API with invalid store-env combos"""
    print("\n" + "="*70)
    print("TESTING API ENDPOINT")
    print("="*70 + "\n")

    # Test 1: Valid combo
    print("API Test 1 - Valid (0050, qa):")
    response = requests.post(
        f"{BASE_URL}/arm/control",
        json={
            'ped': 'test',
            'card': 'test',
            'type': 'move',
            'store': '0050',
            'env': 'qa'
        }
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {json.dumps(response.json(), indent=2)}\n")

    # Test 2: Invalid combo (0050 is QA store, but requesting STG)
    print("API Test 2 - Invalid (0050, stg):")
    response = requests.post(
        f"{BASE_URL}/arm/control",
        json={
            'ped': 'test',
            'card': 'test',
            'type': 'move',
            'store': '0050',
            'env': 'stg'
        }
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {json.dumps(response.json(), indent=2)}")
    if response.status_code != 400:
        print("  *** ERROR: Expected 400, got", response.status_code, "***\n")
    else:
        print("  (Correctly rejected)\n")

    # Test 3: Invalid combo (0100 is STG store, but requesting QA)
    print("API Test 3 - Invalid (0100, qa):")
    response = requests.post(
        f"{BASE_URL}/arm/control",
        json={
            'ped': 'test',
            'card': 'test',
            'type': 'move',
            'store': '0100',
            'env': 'qa'
        }
    )
    print(f"  Status: {response.status_code}")
    print(f"  Response: {json.dumps(response.json(), indent=2)}")
    if response.status_code != 400:
        print("  *** ERROR: Expected 400, got", response.status_code, "***\n")
    else:
        print("  (Correctly rejected)\n")

if __name__ == "__main__":
    try:
        test_validator_directly()
        test_api_directly()
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
