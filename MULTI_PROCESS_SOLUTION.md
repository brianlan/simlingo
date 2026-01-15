# Multi-Process CARLA Bridge for SimLingo

## Summary

This solution enables running SimLingo (Python 3.10) with CARLA 0.9.15 (Python 3.7) using a multi-process architecture with IPC bridge.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│         Leaderboard Evaluator (Python 3.7)                  │
│                    Loads agent_simlingo_mp.py              │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│         agent_simlingo_mp.py (Python 3.7)                  │
│    - Patches 'carla' import to use carla_shim             │
│    - Imports SimLingoAgent                                 │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│         SimLingoAgent (Python 3.10)                        │
│    - Uses carla_shim (thinks it's real carla)             │
│    - Loads PyTorch model from checkpoint                   │
└───────────────────────────┬─────────────────────────────────┘
                            │
                    IPC (JSON over pipes)
                            │
┌───────────────────────────┴─────────────────────────────────┐
│         carla_bridge_client.py (Python 3.10)              │
│    - Communicates with bridge server                       │
└───────────────────────────┬─────────────────────────────────┘
                            │
                    Subprocess
                            │
┌───────────────────────────┴─────────────────────────────────┐
│         carla_bridge_server.py (Python 3.7)               │
│    - Connects to CARLA server                              │
│    - Handles sensor/control requests                       │
│    - Returns results via JSON                              │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│         CARLA Server (CarlaUE4.sh)                         │
│    - Runs independently (no Python dependency)             │
└─────────────────────────────────────────────────────────────┘
```

## Files Created

### Bridge Components
- `team_code/carla_bridge_server.py` - Python 3.7 server that talks to CARLA
- `team_code/carla_bridge_client.py` - Python 3.10 client
- `team_code/carla_shim.py` - CARLA API shim for Python 3.10

### Agent Wrapper
- `team_code/agent_simlingo_mp.py` - Multi-process agent wrapper

### Tests
- `team_code/test_carla_shim.py` - Test CARLA shim
- `team_code/test_bridge.py` - Test bridge communication

### Scripts
- `tools/clean_carla.sh` - CARLA process cleanup
- `carla_exports_local.sh` - Environment variables
- `eval_simlingo_local.sh` - Local evaluation script

## How It Works

1. **Leaderboard** loads `agent_simlingo_mp.py` (runs in Python 3.7 due to leaderboard requirements)

2. **agent_simlingo_mp.py**:
   - Patches `sys.modules['carla']` to use `carla_shim`
   - Imports and re-exports `SimLingoAgent`
   - The agent runs in Python 3.10 with all dependencies

3. **SimLingoAgent** uses `carla_shim` which:
   - Provides CARLA-like API
   - Spawns bridge server in Python 3.7
   - Routes all CARLA calls through the bridge

4. **Bridge Communication**:
   - JSON serialization over stdin/stdout
   - Request/response pattern
   - No pickle compatibility issues

## Test Results

✓ Bridge server starts in Python 3.7
✓ Client connects from Python 3.10
✓ JSON communication works bidirectionally
✓ Error handling works (CARLA not running is expected)

## Usage

### Test the Bridge
```bash
# Activate Python 3.10 environment
conda activate /ssd4/envs/simlingo_py310_torch271

# Test bridge communication
python team_code/test_bridge.py

# Test CARLA shim
python team_code/test_carla_shim.py
```

### Start CARLA Server
```bash
# Start CARLA server
cd /ssd4/software/carla0915
./CarlaUE4.sh
```

### Run Evaluation
```bash
# Use the multi-process agent
# Modify eval_simlingo_local.sh to use agent_simlingo_mp.py
# instead of agent_simlingo.py
```

## Remaining Work

1. **Implement actual sensor retrieval** in bridge server
   - Currently has placeholder implementations
   - Need to add camera, lidar sensor data retrieval
   - Need to serialize numpy arrays over JSON (use base64)

2. **Implement actual control commands** in bridge server
   - Currently just logs the command
   - Need to apply throttle/steer/brake to vehicle

3. **Test with running CARLA server**
   - Start CARLA server
   - Test full pipeline
   - Verify SimLingo model can drive

4. **Update evaluation script** to use agent_simlingo_mp.py

5. **Handle numpy array serialization** for sensor data
   - Convert to base64 or use shared memory
   - Add to bridge protocol

## Advantages

✓ No need to build CARLA from source (saves 4+ hours, 100GB disk)
✓ Uses existing CARLA 0.9.15 installation
✓ Python 3.10 can use PyTorch 2.7.1 and SimLingo model
✓ Minimal code changes to agent
✓ Clean separation of concerns

## Limitations

- Additional IPC overhead for each CARLA call
- JSON serialization for all data (can be optimized later)
- Need to serialize numpy arrays for sensor data
- Python 3.7 process runs alongside Python 3.10

## Next Steps

1. Start CARLA server: `cd /ssd4/software/carla0915 && ./CarlaUE4.sh`
2. Implement actual CARLA operations in bridge server
3. Add numpy array serialization
4. Test full pipeline
5. Run evaluation on routes
