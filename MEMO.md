# SimLingo Setup Memo

## Project Overview

**SimLingo** - CVPR 2025 Highlight paper: Vision-Language-Action (VLA) model for autonomous driving

- **Base Model**: InternVL2-1B (OpenGVLab)
- **Dataset**: CARLA driving data with commentary, QA, and dreamer labels
- **Benchmark**: CARLA Leaderboard 2.0, Bench2Drive

---

## Environment Setup

### Hardware
- **GPU**: NVIDIA GeForce RTX 5090 (Blackwell, sm_120, compute capability 12.0)
- **CUDA**: 12.8
- **Storage**: `/ssd4/` for models, `/ssd5/` for datasets

### Conda Environment

Created from base: `/home/rlan/anaconda3/envs/prerfusion_py310_torch271_cu128`

**New environment**: `/ssd4/envs/simlingo_py310_torch271`

```bash
# Clone the base environment
conda create --clone prerfusion_py310_torch271_cu128 -p /ssd4/envs/simlingo_py310_torch271 -y

# Activate
conda activate /ssd4/envs/simlingo_py310_torch271
```

**Key Packages**:
- Python 3.10.14
- torch 2.7.1+cu128
- transformers 4.46.3
- pytorch-lightning 2.5.2
- deepspeed 0.16.2
- accelerate 1.0.1
- wandb 0.16.3
- flash-attn 2.8.1+cu128torch2.7 (custom wheel for RTX 5090)
- ujson (manually installed)

### Missing Dependencies (to install manually)
```bash
pip install ujson
pip install einops==0.7.0 peft==0.13.2 hydra-core==1.3.2 omegaconf==2.3.0
pip install transformers==4.46.3 carla==0.9.15 gym==0.26.2
pip install scikit-learn==1.3.2 scikit-image==0.21.0
pip install imgaug==0.4.0 timm==0.9.16 hydra-zen==0.12.1
```

---

## RTX 5090 (Blackwell) Compatibility

### Issue
Standard FlashAttention 2.x doesn't support RTX 5090 (sm_120). Only supports up to Ampere (sm_80/sm_90).

### Solution
Use custom FlashAttention wheel with CUDA 12.8 support:

```bash
pip install --no-build-isolation /home/rlan/Downloads/flash_attn-2.8.1+cu128torch2.7-cp310-cp310-linux_x86_64.whl
```

This specific wheel (`flash_attn-2.8.1+cu128torch2.7`) includes Blackwell support.

---

## Model Setup

### Download InternVL2-1B Model

**Target location**: `/ssd4/models/OpenGVLab/InternVL2-1B`

```bash
# Download using huggingface-cli
huggingface-cli download OpenGVLab/InternVL2-1B --local-dir /ssd4/models/OpenGVLab/InternVL2-1B --local-dir-use-symlinks False

# Or using Python
from huggingface_hub import snapshot_download
snapshot_download(
    repo_id="OpenGVLab/InternVL2-1B",
    local_dir="/ssd4/models/OpenGVLab/InternVL2-1B",
    local_dir_use_symlinks=False
)
```

---

## Pre-trained Checkpoint (Open Source)

**SimLingo has released a pre-trained checkpoint** on HuggingFace: `RenzKa/simlingo`

### Download Checkpoint

```bash
# Using huggingface-cli
huggingface-cli download RenzKa/simlingo --local-dir /ssd4/models/simlingo-checkpoint --local-dir-use-symlinks False

# Or using Python
from huggingface_hub import snapshot_download

snapshot_download(
    repo_id="RenzKa/simlingo",
    local_dir="/ssd4/models/simlingo-checkpoint",
    local_dir_use_symlinks=False
)
```

### Checkpoint Contents

```
/ssd4/models/simlingo-checkpoint/simlingo/checkpoints/epoch=013.ckpt/
├── pytorch_model.pt              # Main model weights (use this for inference)
├── checkpoint/                   # DeepSpeed checkpoint files (8 GPUs)
│   ├── mp_rank_00_model_states.pt
│   ├── zero_pp_rank_*_mp_rank_*_optim_states.pt
│   └── ...
├── zero_to_fp32.py               # Conversion utility
└── latest                        # Symlink to latest
```

### Inference & Evaluation

**For closed-loop driving evaluation** (requires CARLA 0.9.15):
```bash
# Update checkpoint path in start_eval_simlingo.py (line 174)
"checkpoint": "/ssd4/models/simlingo-checkpoint/simlingo/checkpoints/epoch=013.ckpt/pytorch_model.pt"

# Run Bench2Drive evaluation
conda activate /ssd4/envs/simlingo_py310_torch271
export PYTHONPATH=/home/rlan/projects/simlingo:$PYTHONPATH
python start_eval_simlingo.py
```

**For language-only evaluation** (VQA, commentary metrics - no CARLA needed):
```bash
python simlingo_training/eval.py
```

---

## Dataset Setup

### Directory Structure

```
/ssd5/datasets/simlingo/
├── simlingo/                    # Main data directory
│   ├── data/                    # Driving data (images, waypoints)
│   ├── commentary/              # Commentary labels
│   └── drivelm/                 # QA labels
└── bucketsv2_simlingo/          # Bucket sampling file
    └── buckets_paths.pkl
```

### Symlinks for Project

The code expects data relative to project root. Created symlinks:

```bash
mkdir -p /home/rlan/projects/simlingo/database
ln -s /ssd5/datasets/simlingo/simlingo /home/rlan/projects/simlingo/database/simlingo
ln -s /ssd5/datasets/simlingo/bucketsv2_simlingo /home/rlan/projects/simlingo/database/bucketsv2_simlingo
```

### Download Dataset

**HuggingFace Dataset**: `RenzKa/simlingo`

```bash
# Full dataset (~4TB)
git clone https://huggingface.co/datasets/RenzKa/simlingo
cd simlingo && git lfs pull

# Minimal subset (for testing)
# Use huggingface_hub to download specific files:
from huggingface_hub import hf_hub_download

files = [
    'buckets_paths.pkl',
    'commentary_simlingo_lb1_split_routes_training_noScenarios_chunk_001.tar.gz',
    'data_simlingo_lb1_split_routes_training_noScenarios_chunk_001.tar.gz',
    'drivelm_simlingo_lb1_split_routes_training_noScenarios_chunk_001.tar.gz',
]

for file in files:
    hf_hub_download(
        repo_id="RenzKa/simlingo",
        filename=file,
        repo_type="dataset",
        local_dir="/ssd5/datasets/simlingo",
        local_dir_use_symlinks=False
    )
```

**Extract**:
```bash
cd /ssd5/datasets/simlingo
mkdir -p extracted
for f in data_simlingo_*.tar.gz commentary_simlingo_*.tar.gz drivelm_simlingo_*.tar.gz; do
    tar -xzf "$f" -C extracted/
done

# Reorganize structure
mkdir -p simlingo
mv extracted/data simlingo/
mv extracted/commentary simlingo/
mv extracted/drivelm simlingo/

mkdir -p bucketsv2_simlingo
mv buckets_paths.pkl bucketsv2_simlingo/
```

---

## Configuration Files

### Key Configs Updated

**Files**: `simlingo_training/config/experiment/{debug,simlingo_seed1,simlingo_seed2}.yaml`

**Changes made**:

1. **Model path** (absolute path for local model):
```yaml
model:
  language_model:
    variant: '/ssd4/models/OpenGVLab/InternVL2-1B'
  vision_model:
    variant: '/ssd4/models/OpenGVLab/InternVL2-1B'
```

2. **Data path** (relative to project root):
```yaml
data_module:
  base_dataset:
    data_path: database/simlingo
    bucket_path: database/bucketsv2_simlingo
```

---

## Code Modifications

### 1. Fixed `ujson` Import Error

**Issue**: `ModuleNotFoundError: No module named 'ujson'`

**Solution**: `pip install ujson`

### 2. Fixed Absolute Path in `snapshot_download`

**File**: `simlingo_training/utils/internvl2_utils.py:108-120`

**Issue**: Function couldn't handle absolute local paths

**Fix**:
```python
# Check if encoder_variant is an absolute path (local model) or a HuggingFace repo ID
if os.path.isabs(encoder_variant):
    # Use the local path directly
    model_path = f"{encoder_variant}/conversation.py"
else:
    # HuggingFace repo ID - use cache directory
    cache_dir = f"{cache_root_dir}/{(encoder_variant.split('/')[1])}"
    cache_dir = to_absolute_path(cache_dir)
    model_path = f"{cache_dir}/conversation.py"
    if not os.path.exists(model_path):
        from huggingface_hub import snapshot_download
        snapshot_download(repo_id=encoder_variant, local_dir=cache_dir)
```

### 3. Fixed `verbose` Parameter in OneCycleLR

**File**: `simlingo_training/models/driving.py:729-731`

**Issue**: PyTorch 2.7 doesn't support `verbose` parameter

**Fix**:
```python
scheduler = torch.optim.lr_scheduler.OneCycleLR(
    optimizer, max_lr=self.lr, total_steps=max_steps, pct_start=self.pct_start
)
# Removed: verbose=False
```

### 4. FlashAttention RTX 5090 Support

Using custom `flash_attn-2.8.1+cu128torch2.7` wheel. No code changes needed.

**Note**: Previous attempts to disable FlashAttention by modifying model files were reverted after installing the correct wheel.

---

## Training Commands

### Environment Setup

```bash
# Activate environment
conda activate /ssd4/envs/simlingo_py310_torch271

# Set PYTHONPATH
export PYTHONPATH=/home/rlan/projects/simlingo:$PYTHONPATH
```

### Run Training

**Debug mode** (1 GPU, small batch):
```bash
WANDB_DISABLED=true PYTHONPATH=/home/rlan/projects/simlingo python simlingo_training/train.py experiment=debug
```

**Full training** (8 GPUs):
```bash
WANDB_DISABLED=true PYTHONPATH=/home/rlan/projects/simlingo python simlingo_training/train.py experiment=simlingo_seed1 gpus=8
```

### Skip WandB Prompt

```bash
WANDB_DISABLED=true  # Disable wandb entirely
WANDB_MODE=offline     # Or use offline mode
```

---

## Common Issues and Solutions

### 1. "ModuleNotFoundError: ujson"
```bash
pip install ujson
```

### 2. "Repo id must be in the form 'repo_name' or 'namespace/repo_name'"
- This happens when using absolute path with `snapshot_download`
- Fixed by updating `simlingo_training/utils/internvl2_utils.py`

### 3. "Found 0 routes in database/simlingo"
- Data symlinks not created or pointing to wrong location
- Check: `ls -la /home/rlan/projects/simlingo/database/`

### 4. "FlashAttention only supports Ampere GPUs or newer"
- Need custom FlashAttention wheel for RTX 5090
- Use: `flash_attn-2.8.1+cu128torch2.7` wheel

### 5. "Datasets with 0 samples: {'all_dreamer'}"
- Warning only - training continues without dreamer data
- Download dreamer data chunks if needed

---

## CARLA Setup (Optional)

CARLA is **NOT required** for training or language evaluation. Only needed for:
- Closed-loop driving evaluation (Bench2Drive)
- Generating new training data

```bash
chmod +x setup_carla.sh
./setup_carla.sh
```

Sets up CARLA 0.9.15 at `~/software/carla0915/`

---

## Project Structure Reference

```
simlingo/
├── database/                          # Symlinks to actual data
│   ├── simlingo -> /ssd5/datasets/simlingo/simlingo
│   └── bucketsv2_simlingo -> /ssd5/datasets/simlingo/bucketsv2_simlingo
├── simlingo_training/
│   ├── config/
│   │   ├── experiment/
│   │   │   ├── debug.yaml
│   │   │   ├── simlingo_seed1.yaml
│   │   │   └── simlingo_seed2.yaml
│   │   └── data_module/
│   ├── models/
│   │   ├── driving.py
│   │   ├── encoder/
│   │   │   └── internvl2_model.py
│   │   └── language_model/
│   │       └── llm.py
│   ├── dataloader/
│   ├── utils/
│   │   └── internvl2_utils.py
│   ├── train.py
│   └── eval.py
├── team_code/                         # Inference agents
├── start_eval_simlingo.py             # Evaluation script
└── environment.yaml                   # Original env spec
```

---

## Quick Start Reference

```bash
# 1. Activate environment
conda activate /ssd4/envs/simlingo_py310_torch271

# 2. Set paths
export PYTHONPATH=/home/rlan/projects/simlingo:$PYTHONPATH

# 3. Run training
WANDB_DISABLED=true python simlingo_training/train.py experiment=debug
```

---

## Training Output

- **Checkpoints**: `outputs/{wandb_name}/checkpoints/`
- **Logs**: Weights & Biases (disabled offline) or CSV logs
- **Speed**: ~3.7-3.8 it/s (RTX 5090 with FlashAttention 2.8.1)

---

## Notes

- **FlashAttention**: Using custom 2.8.1 wheel for RTX 5090 (Blackwell) support
- **Data paths**: Must use relative paths from project root (`database/simlingo`)
- **Model paths**: Use absolute paths for HuggingFace models (`/ssd4/models/OpenGVLab/InternVL2-1B`)
- **Symlinks**: Required for data as code expects relative paths
- **Dataset**: Current minimal dataset ~19GB, full dataset ~4TB
- **Pre-trained Checkpoint**: Available at `RenzKa/simlingo` (epoch 13, used for paper results)

---

## Resources

- SimLingo GitHub: https://github.com/RenzKa/simlingo
- SimLingo Model (checkpoint): https://huggingface.co/RenzKa/simlingo
- InternVL2 Base Model: https://huggingface.co/OpenGVLab/InternVL2-1B
- Dataset: https://huggingface.co/datasets/RenzKa/simlingo
- Paper: CVPR 2025 Highlight
