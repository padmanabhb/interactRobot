import re

class RequestValidator:
    """Validate API request parameters"""

    VALID_ACTIONS = ["tap", "insert"]
    VALID_PRIORITIES = ["low", "normal", "high"]
    VALID_ENVIRONMENTS = ["qa", "stg"]
    MAX_PARAM_LENGTH = 255
    MIN_PARAM_LENGTH = 1

    # Store mappings to environments
    STORE_ENVIRONMENT_MAPPING = {
        "qa": ["1051","0001", "0005", "0010", "0015", "0020", "0050", "0100", "0105", "0200"],
        "stg": ["1546","0002", "0003", "0004", "0025", "0030", "0035", "0040", "0045", "0150", "0175", "0225"]
    }

    @staticmethod
    def validate_request(data):
        """Validate request data"""
        if not isinstance(data, dict):
            return False, "Request body must be JSON object"

        # Check required fields
        required_fields = ['card', 'action', 'deviceType']
        missing = [f for f in required_fields if f not in data]
        if missing:
            return False, f"Missing required fields: {', '.join(missing)}"

        # Validate field types
        for field in required_fields:
            if not isinstance(data[field], str):
                return False, f"Field '{field}' must be string, got {type(data[field]).__name__}"

        # Validate field lengths
        for field in required_fields:
            value = data[field].strip()
            if len(value) < RequestValidator.MIN_PARAM_LENGTH:
                return False, f"Field '{field}' cannot be empty"
            if len(value) > RequestValidator.MAX_PARAM_LENGTH:
                return False, f"Field '{field}' exceeds maximum length of {RequestValidator.MAX_PARAM_LENGTH}"

        # Validate type field
        if data['action'] not in RequestValidator.VALID_ACTIONS:
            return False, f"Invalid 'action' value. Valid options: {', '.join(RequestValidator.VALID_ACTIONS)}"

        # Validate optional priority field
        if 'priority' in data:
            if not isinstance(data['priority'], str):
                return False, f"Field 'priority' must be string"
            if data['priority'] not in RequestValidator.VALID_PRIORITIES:
                return False, f"Invalid 'priority' value. Valid options: {', '.join(RequestValidator.VALID_PRIORITIES)}"

        # Validate optional timeout field
        if 'timeout' in data:
            if not isinstance(data['timeout'], int):
                return False, f"Field 'timeout' must be integer"
            if data['timeout'] < 1 or data['timeout'] > 300:
                return False, f"Field 'timeout' must be between 1 and 300 seconds"

        # Validate optional store field (4 digit numeric)
        if 'store' in data:
            if not isinstance(data['store'], str):
                return False, f"Field 'store' must be string"
            if not data['store'].isdigit() or len(data['store']) != 4:
                return False, f"Field 'store' must be exactly 4 digits (e.g., '0001')"

        # Validate optional env field
        if 'env' in data:
            if not isinstance(data['env'], str):
                return False, f"Field 'env' must be string"
            if data['env'] not in RequestValidator.VALID_ENVIRONMENTS:
                return False, f"Invalid 'env' value. Valid options: {', '.join(RequestValidator.VALID_ENVIRONMENTS)}"

        # Validate store-environment mapping (if both store and env are provided)
        if 'store' in data and 'env' in data:
            store = data['store']
            env = data['env']
            print(f"[VALIDATOR DEBUG] Checking store-env mapping: store={store}, env={env}")

            # Check if store is mapped to the specified environment
            if env in RequestValidator.STORE_ENVIRONMENT_MAPPING:
                mapped_stores = RequestValidator.STORE_ENVIRONMENT_MAPPING[env]
                print(f"[VALIDATOR DEBUG] {env} mapped stores: {mapped_stores}")
                if store not in mapped_stores:
                    # Check which environment(s) this store is mapped to
                    store_envs = []
                    for environment, stores in RequestValidator.STORE_ENVIRONMENT_MAPPING.items():
                        if store in stores:
                            store_envs.append(environment)

                    if store_envs:
                        error_msg = f"Store '{store}' is not configured for environment '{env}'. Available for: {', '.join(store_envs)}"
                        print(f"[VALIDATOR DEBUG] Validation FAILED: {error_msg}")
                        return False, error_msg
                    else:
                        error_msg = f"Store '{store}' is not listed in any environment configuration"
                        print(f"[VALIDATOR DEBUG] Validation FAILED: {error_msg}")
                        return False, error_msg
                else:
                    print(f"[VALIDATOR DEBUG] Store {store} IS in {env} - validation PASSED")

        return True, "Validation passed"

    @staticmethod
    def sanitize_string(value, max_length=255):
        """Sanitize string input"""
        if not isinstance(value, str):
            return None
        sanitized = value.strip()
        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length]
        return sanitized

    @staticmethod
    def get_stores_for_environment(env):
        """Get list of stores configured for a specific environment"""
        return RequestValidator.STORE_ENVIRONMENT_MAPPING.get(env, [])

    @staticmethod
    def get_environments_for_store(store):
        """Get list of environments this store is configured for"""
        environments = []
        for env, stores in RequestValidator.STORE_ENVIRONMENT_MAPPING.items():
            if store in stores:
                environments.append(env)
        return environments

    @staticmethod
    def is_store_valid_for_env(store, env):
        """Check if a store is valid for a specific environment"""
        if env not in RequestValidator.STORE_ENVIRONMENT_MAPPING:
            return False
        return store in RequestValidator.STORE_ENVIRONMENT_MAPPING[env]

    @staticmethod
    def get_all_configured_stores():
        """Get all stores configured in any environment"""
        all_stores = set()
        for stores in RequestValidator.STORE_ENVIRONMENT_MAPPING.values():
            all_stores.update(stores)
        return sorted(list(all_stores))
