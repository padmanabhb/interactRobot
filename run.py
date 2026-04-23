#!/usr/bin/env python3
"""
Robotic Arm Control API - Entry Point
Hosts a Flask API for controlling a robotic arm with request queueing and logging
"""

import sys
import os
import signal
from app import create_app

def signal_handler(sig, frame):
    """Handle graceful shutdown"""
    print("\nShutting down gracefully...")
    if hasattr(signal_handler, 'app') and hasattr(signal_handler.app, 'queue_manager'):
        signal_handler.app.queue_manager.stop()
    sys.exit(0)

def main():
    """Main entry point"""
    # Create Flask app
    app = create_app()
    signal_handler.app = app

    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Configuration
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', '5000'))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    print(f"""
================================================================================
     Robotic Arm Control API - Server Started
================================================================================
  Server: http://{host}:{port}
  API Base: http://{host}:{port}/api/v1
  Health Check: http://{host}:{port}/api/v1/health
  Queue Status: http://{host}:{port}/api/v1/queue/status
================================================================================
  Available Endpoints:
  - POST   /api/v1/arm/control         Queue arm command
  - GET    /api/v1/queue/status        View queue status
  - GET    /api/v1/health              System health
  - GET    /api/v1/request/{{id}}      Get request status
  - POST   /api/v1/request/{{id}}/cancel  Cancel request
================================================================================
  Logs stored in: ./logs/
  - api_calls.log
  - queue_status.log
  - execution.log
  - errors.log
================================================================================
    """)

    try:
        # Run Flask development server
        app.run(
            host=host,
            port=port,
            debug=debug,
            use_reloader=False,
            threaded=True
        )
    except Exception as e:
        print(f"Error starting server: {str(e)}")
        if hasattr(app, 'queue_manager'):
            app.queue_manager.stop()
        sys.exit(1)

if __name__ == '__main__':
    main()
