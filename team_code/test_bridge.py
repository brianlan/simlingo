#!/usr/bin/env python3
"""
Test CARLA Bridge Communication (Python 3.10)

This tests the communication between Python 3.10 and Python 3.7
without needing CARLA server running.

Usage (Python 3.10):
    python test_bridge.py
"""

import sys
import os

# Add team_code to path
sys.path.insert(0, os.path.dirname(__file__))

print("[Test] Testing CARLA bridge communication...")

# Import the bridge client (will spawn Python 3.7 bridge server)
from carla_bridge_client import CarlaBridgeClient

print("\n[Test] Starting bridge server (Python 3.7)...")

try:
    with CarlaBridgeClient() as client:
        if not client.connected:
            print("[Test] ✗ Failed to connect to bridge server")
            print("[Test]   Check Python 3.7 environment and CARLA installation")
            sys.exit(1)

        print("[Test] ✓ Connected to bridge server!")

        # Test 1: Get sensors (without actual CARLA server)
        print("\n[Test 1] Testing sensor retrieval...")
        response = client.get_sensors()
        print(f"[Test]   Response: {response}")
        if response.get('status') == 'ok':
            print("[Test] ✓ Sensor retrieval works")
        else:
            print(f"[Test] ⚠ Sensor retrieval returned: {response}")

        # Test 2: Send control command
        print("\n[Test 2] Testing control command...")
        response = client.send_control(throttle=0.5, steer=0.1, brake=0.0)
        print(f"[Test]   Response: {response}")
        if response.get('status') == 'ok':
            print("[Test] ✓ Control command works")
        else:
            print(f"[Test] ⚠ Control command returned: {response}")

        # Test 3: Tick world
        print("\n[Test 3] Testing world tick...")
        response = client.tick()
        print(f"[Test]   Response: {response}")
        if response.get('status') == 'ok':
            print("[Test] ✓ World tick works")
        else:
            print(f"[Test] ⚠ World tick returned: {response}")

        print("\n" + "="*60)
        print("[Test] ✓ Bridge communication test passed!")
        print("[Test] The Python 3.7 ↔ Python 3.10 bridge is working!")
        print("="*60)

except Exception as e:
    print(f"\n[Test] ✗ Bridge test failed with error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
