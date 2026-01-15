#!/bin/bash
# Kill all CARLA-related processes

echo "Cleaning up CARLA processes..."

# Kill CARLA UE4 server
pkill -9 -f CarlaUE4.sh 2>/dev/null
pkill -9 -f CarlaUE4 2>/dev/null
pkill -9 -f carla-rpc 2>/dev/null

# Kill Python leaderboard processes
pkill -9 -f leaderboard_evaluator 2>/dev/null
pkill -9 -f scenario_runner 2>/dev/null

# Kill anything using CARLA ports
fuser -k 2000/tcp 2>/dev/null
fuser -k 2001/tcp 2>/dev/null
fuser -k 2002/tcp 2>/dev/null
fuser -k 8000/tcp 2>/dev/null

echo "CARLA cleanup complete!"
