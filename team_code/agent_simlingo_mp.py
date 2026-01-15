#!/usr/bin/env python3
"""
SimLingo Agent with Multi-Process CARLA Bridge

This agent:
1. Runs in Python 3.10 with SimLingo model
2. Uses CARLA bridge to communicate with Python 3.7 CARLA client
3. Provides the same interface as agent_simlingo.py

Usage:
    python agent_simlingo_mp.py
"""

import sys
import os

# Add team_code to path
sys.path.insert(0, os.path.dirname(__file__))

# Patch sys.modules to use carla_shim instead of carla
print("[Agent] Initializing CARLA bridge for Python 3.10...")
import carla_shim as carla_real
sys.modules['carla'] = carla_real

# Now import the original agent - it will use our carla shim
try:
    from agent_simlingo import SimLingoAgent
    print("[Agent] SimLingo agent loaded successfully with CARLA bridge!")
except ImportError as e:
    print(f"[Agent] Error importing SimLingo agent: {e}")
    print("[Agent] The agent_simlingo.py module needs to be in the same directory")
    sys.exit(1)

# Re-export the agent class
__all__ = ['SimLingoAgent']
