#!/bin/bash
# Local evaluation script for SimLingo (no SLURM required)

# Environment setup
source /home/rlan/projects/simlingo/carla_exports_local.sh

# Use Python 3.7 environment for CARLA
CONDA_ENV="/ssd4/envs/carla_py37"
SIMLINGO_ENV="/ssd4/envs/simlingo_py310_torch271"

# Configuration
CHECKPOINT="/ssd4/models/simlingo-checkpoint/simlingo/checkpoints/epoch=013.ckpt/pytorch_model.pt"
ROUTES="${ROUTES:-/home/rlan/projects/simlingo/Bench2Drive/leaderboard/data/bench2drive220}"
AGENT="/home/rlan/projects/simlingo/team_code/agent_simlingo.py"
OUTPUT_DIR="/home/rlan/projects/simlingo/eval_results"

# CARLA ports
PORT=${PORT:-2000}
TM_PORT=${TM_PORT:-8000}
GPU_RANK=${GPU_RANK:-0}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --routes)
            ROUTES="$2"
            shift 2
            ;;
        --checkpoint)
            CHECKPOINT="$2"
            shift 2
            ;;
        --port)
            PORT="$2"
            shift 2
            ;;
        --output)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Clean up any existing CARLA processes
bash /home/rlan/projects/simlingo/tools/clean_carla.sh
sleep 2

# Set up Python path for CARLA in the Python 3.7 environment
export PYTHONPATH="${CARLA_ROOT}/PythonAPI/carla":"${LEADERBOARD_ROOT}":"${WORK_DIR}":${PYTHONPATH}

echo "Starting CARLA evaluation with:"
echo "  Routes: $ROUTES"
echo "  Checkpoint: $CHECKPOINT"
echo "  Port: $PORT"
echo "  Output: $OUTPUT_DIR"

# Run evaluation using Python 3.7 environment with CARLA client
# Note: The SimLingo model will be loaded from the checkpoint path
CUDA_VISIBLE_DEVICES=${GPU_RANK} ~/anaconda3/bin/conda run -p ${CONDA_ENV} \
    ${LEADERBOARD_ROOT}/leaderboard/leaderboard_evaluator.py \
    --routes=${ROUTES} \
    --repetitions=1 \
    --track=SENSORS \
    --checkpoint=${OUTPUT_DIR}/results.json \
    --agent=${AGENT} \
    --agent-config=${CHECKPOINT} \
    --timeout=600 \
    --port=${PORT} \
    --traffic-manager-port=${TM_PORT}

# Clean up after evaluation
bash /home/rlan/projects/simlingo/tools/clean_carla.sh

echo "Evaluation complete! Results saved to: ${OUTPUT_DIR}/results.json"
