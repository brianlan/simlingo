#!/usr/bin/env python3
"""
CARLA Bridge Server - Runs in Python 3.7
Bridges between CARLA client (Python 3.7) and SimLingo model (Python 3.10)

This uses JSON for communication to avoid pickle compatibility issues.
"""

import carla
import json
import sys
import struct


class CarlaBridgeServer:
    """Bridge server that connects Python 3.10 to CARLA (Python 3.7)"""

    def __init__(self, host='localhost', port=2000, timeout=10.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.client = None
        self.world = None

    def connect_to_carla(self):
        """Connect to CARLA server"""
        print(f"[Bridge] Connecting to CARLA at {self.host}:{self.port}...")
        try:
            self.client = carla.Client(self.host, self.port)
            self.client.set_timeout(self.timeout)
            self.world = self.client.get_world()
            print(f"[Bridge] Connected to CARLA!")
            return {"status": "ok", "message": f"Connected to CARLA: {self.world.get_map().name}"}
        except Exception as e:
            print(f"[Bridge] Failed to connect: {e}")
            return {"status": "error", "message": f"Failed to connect: {e}"}

    def handle_get_sensors(self, data):
        """Handle sensor data request (placeholder)"""
        return {"status": "ok", "message": "Sensors retrieved (placeholder)"}

    def handle_control(self, data):
        """Handle control command (placeholder)"""
        throttle = data.get('throttle', 0.0)
        steer = data.get('steer', 0.0)
        brake = data.get('brake', 0.0)
        return {"status": "ok", "message": f"Control: t={throttle:.3f}, s={steer:.3f}, b={brake:.3f}"}

    def handle_tick(self, data):
        """Handle world tick"""
        if self.world:
            self.world.tick()
        return {"status": "ok", "message": "World ticked"}

    def run(self):
        """Main server loop using JSON over stdin/stdout"""
        print("[Bridge] Server ready, waiting for requests...")

        try:
            while True:
                # Read message length
                length_bytes = sys.stdin.buffer.read(4)
                if not length_bytes or len(length_bytes) < 4:
                    break

                length = struct.unpack('I', length_bytes)[0]

                # Read message data
                message_bytes = sys.stdin.buffer.read(length)
                request = json.loads(message_bytes.decode('utf-8'))

                print(f"[Bridge] Received: {request.get('type')}")

                # Handle request
                response = None
                req_type = request.get('type')

                if req_type == 'connect':
                    response = self.connect_to_carla()
                elif req_type == 'get_sensors':
                    response = self.handle_get_sensors(request.get('data', {}))
                elif req_type == 'control':
                    response = self.handle_control(request.get('data', {}))
                elif req_type == 'tick':
                    response = self.handle_tick(request.get('data', {}))
                elif req_type == 'shutdown':
                    response = {"status": "ok", "message": "Shutdown"}
                    # Send shutdown response before breaking
                    response_json = json.dumps(response)
                    response_bytes = response_json.encode('utf-8')
                    response_length = struct.pack('I', len(response_bytes))
                    sys.stdout.buffer.write(response_length + response_bytes)
                    sys.stdout.buffer.flush()
                    break
                else:
                    response = {"status": "error", "message": f"Unknown: {req_type}"}

                # Send response
                if response:
                    response_json = json.dumps(response)
                    response_bytes = response_json.encode('utf-8')
                    response_length = struct.pack('I', len(response_bytes))
                    sys.stdout.buffer.write(response_length + response_bytes)
                    sys.stdout.buffer.flush()

        except Exception as e:
            print(f"[Bridge] Error: {e}")
        finally:
            print("[Bridge] Server done")


def main():
    """Main entry point"""
    print("[Bridge] Starting bridge server...")
    server = CarlaBridgeServer()
    server.run()


if __name__ == '__main__':
    main()
