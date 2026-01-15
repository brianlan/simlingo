#!/usr/bin/env python3
"""
Test the CARLA shim without needing CARLA server

Usage (Python 3.10):
    python test_carla_shim.py
"""

import sys
import os

# Add team_code to path
sys.path.insert(0, os.path.dirname(__file__))

print("[Test] Testing CARLA shim...")

# Test 1: Import carla_shim directly
print("\n[Test 1] Importing carla_shim...")
import carla_shim
print(f"[Test] ✓ carla_shim imported successfully")
print(f"[Test]   Available: carla_shim.Client, carla_shim.World, etc.")

# Test 2: Create a client (doesn't need CARLA running)
print("\n[Test 2] Creating CARLA client via shim...")
try:
    client = carla_shim.Client(host='localhost', port=2000)
    print(f"[Test] ✓ Client created: {client}")
    print(f"[Test]   Host: {client.host}, Port: {client.port}")
except Exception as e:
    print(f"[Test] ✗ Error creating client: {e}")
    sys.exit(1)

# Test 3: Get world
print("\n[Test 3] Getting CARLA world via shim...")
try:
    world = client.get_world()
    print(f"[Test] ✓ World obtained: {world}")
    map_obj = world.get_map()
    print(f"[Test]   Map: {map_obj.name}")
except Exception as e:
    print(f"[Test] ✗ Error getting world: {e}")
    sys.exit(1)

# Test 4: Test sensor callback (without actual sensors)
print("\n[Test 4] Testing sensor structures...")
try:
    image = carla_shim.Image(width=800, height=600)
    print(f"[Test] ✓ Image created: {image.width}x{image.height}")

    location = carla_shim.Location(x=10.0, y=20.0, z=0.5)
    print(f"[Test] ✓ Location created: {location}")

    transform = carla_shim.Transform(location=location)
    print(f"[Test] ✓ Transform created: {transform}")
except Exception as e:
    print(f"[Test] ✗ Error with structures: {e}")
    sys.exit(1)

# Test 5: Import carla_shim as carla (how agent will use it)
print("\n[Test 5] Testing carla import alias...")
sys.modules['carla'] = carla_shim
import carla
print(f"[Test] ✓ Import carla (aliased to shim) works")
print(f"[Test]   carla.Client: {carla.Client}")
print(f"[Test]   carla.World: {carla.World}")
print(f"[Test]   carla.Location: {carla.Location}")

print("\n" + "="*60)
print("[Test] ✓ All tests passed!")
print("[Test] The CARLA shim is working correctly.")
print("="*60)
