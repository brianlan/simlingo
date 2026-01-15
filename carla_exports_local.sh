#!/bin/bash
# CARLA environment variables for local evaluation (no SLURM)

# CARLA installation
export CARLA_ROOT=/ssd4/software/carla0915

# Project directories
export WORK_DIR=/home/rlan/projects/simlingo
export SCENARIO_RUNNER_ROOT=${WORK_DIR}/Bench2Drive/scenario_runner
export LEADERBOARD_ROOT=${WORK_DIR}/Bench2Drive/leaderboard

# Python paths
export PYTHONPATH=$PYTHONPATH:${WORK_DIR}
export PYTHONPATH=$PYTHONPATH:${CARLA_ROOT}/PythonAPI
export PYTHONPATH=$PYTHONPATH:${CARLA_ROOT}/PythonAPI/carla
export PYTHONPATH=$PYTHONPATH:${CARLA_ROOT}/PythonAPI/carla/dist/carla-0.9.15-py3.7-linux-x86_64.egg
export PYTHONPATH="${CARLA_ROOT}/PythonAPI/carla/":"${SCENARIO_RUNNER_ROOT}":"${LEADERBOARD_ROOT}":${PYTHONPATH}

# CARLA Python client (extracted egg for Python 3.7)
export CARLA_CLIENT_PATH=${CARLA_ROOT}/PythonAPI/carla/dist/carla-0.9.15-py3.7-linux-x86_64.egg
