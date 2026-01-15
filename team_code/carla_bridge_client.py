#!/usr/bin/env python3
"""
CARLA Bridge Client - Runs in Python 3.10
Provides CARLA-like interface to SimLingo model by communicating with bridge server (Python 3.7)

This uses JSON for communication to avoid pickle compatibility issues.
"""

import json
import struct
import subprocess
import sys


class CarlaBridgeClient:
    """Bridge client that provides CARLA interface to Python 3.10"""

    def __init__(self):
        self.bridge_process = None
        self.connected = False

    def start_bridge(self):
        """Start the bridge server in Python 3.7"""
        conda_env = "/ssd4/envs/carla_py37"
        python37 = f"{conda_env}/bin/python"

        # Start bridge server using stdin/stdout
        bridge_script = "/home/rlan/projects/simlingo/team_code/carla_bridge_server.py"

        print(f"[Client] Starting bridge server with {python37}...")

        self.bridge_process = subprocess.Popen(
            [python37, bridge_script],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0
        )

        print("[Client] Bridge server started, connecting...")

        # Request connection to CARLA
        response = self.send_request({
            'type': 'connect',
            'data': {}
        })

        if response.get('status') == 'ok':
            self.connected = True
            print(f"[Client] Connected: {response.get('message')}")
        else:
            print(f"[Client] Failed to connect: {response}")

        return self.connected

    def send_request(self, request):
        """Send a request to the bridge server"""
        if self.bridge_process is None:
            return {"status": "error", "message": "Bridge not started"}

        try:
            # Serialize request as JSON
            request_json = json.dumps(request)
            request_bytes = request_json.encode('utf-8')
            length_bytes = struct.pack('I', len(request_bytes))

            # Send request
            self.bridge_process.stdin.write(length_bytes + request_bytes)
            self.bridge_process.stdin.flush()

            # Read response length
            length_bytes = self.bridge_process.stdout.read(4)
            if not length_bytes or len(length_bytes) < 4:
                return {"status": "error", "message": "No response from bridge"}

            length = struct.unpack('I', length_bytes)[0]

            # Read response
            response_bytes = self.bridge_process.stdout.read(length)
            response = json.loads(response_bytes.decode('utf-8'))

            return response

        except Exception as e:
            import traceback
            traceback.print_exc()
            return {"status": "error", "message": f"Communication error: {e}"}

    def get_sensors(self, sensor_config=None):
        """Get sensor data from CARLA"""
        return self.send_request({
            'type': 'get_sensors',
            'data': sensor_config or {}
        })

    def send_control(self, throttle=0.0, steer=0.0, brake=0.0):
        """Send control command to CARLA"""
        return self.send_request({
            'type': 'control',
            'data': {
                'throttle': throttle,
                'steer': steer,
                'brake': brake
            }
        })

    def tick(self):
        """Tick the CARLA world"""
        return self.send_request({
            'type': 'tick',
            'data': {}
        })

    def shutdown(self):
        """Shutdown the bridge server"""
        if self.connected:
            self.send_request({'type': 'shutdown', 'data': {}})

        if self.bridge_process:
            self.bridge_process.stdin.close()
            self.bridge_process.stdout.close()
            self.bridge_process.stderr.close()
            self.bridge_process.wait(timeout=5)

        print("[Client] Bridge shutdown complete")

    def __enter__(self):
        self.start_bridge()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.shutdown()


# Test the bridge client
if __name__ == '__main__':
    with CarlaBridgeClient() as client:
        if client.connected:
            print("Testing sensor retrieval...")
            response = client.get_sensors()
            print(f"Sensors: {response}")

            print("\nTesting control...")
            response = client.send_control(throttle=0.5, steer=0.1)
            print(f"Control: {response}")

            print("\nTesting tick...")
            response = client.tick()
            print(f"Tick: {response}")
