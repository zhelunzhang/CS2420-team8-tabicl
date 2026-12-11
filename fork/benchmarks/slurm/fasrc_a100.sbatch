#!/bin/bash
# tabicl-fast benchmark on one A100 of the FASRC Cannon cluster.
#
#   sbatch --export=ALL,TIER=quick benchmarks/slurm/fasrc_a100.sbatch
#   sbatch --export=ALL,TIER=discovery benchmarks/slurm/fasrc_a100.sbatch
#
# Written from the public FASRC documentation without access to the cluster.
# Before the first submission check, with `spart` and `sacctmgr show assoc user=$USER`,
# the partition, the account and the time limit, and edit the three EDIT lines.
#
# Use a whole GPU. Do not use gpu_test for timing: its A100s are MIG slices that
# share one physical card with other jobs. On gpu_requeue the job can be
# pre-empted; that is safe here (finished jobs are skipped on resubmission) but
# pin the model with --constraint=a100 so that all records come from one GPU type.
#
#SBATCH --job-name=tabicl-fast
#SBATCH --partition=gpu                 # EDIT: gpu (A100), or gpu_requeue with the constraint below
##SBATCH --constraint=a100              # EDIT: uncomment on gpu_requeue
##SBATCH --account=YOUR_LAB             # EDIT: only if you have more than one account
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --time=0-12:00
#SBATCH --requeue
#SBATCH --output=slurm-%x-%j.out

set -euo pipefail
TIER="${TIER:?set TIER, e.g. --export=ALL,TIER=quick}"
REPO="${REPO:-$SLURM_SUBMIT_DIR}"                       # the tabicl-fast checkout
ENV="${ENV:-$REPO/.venv}"                               # created by docs/GPU_RUNBOOK.md, step 2
RESULTS="${RESULTS:-$REPO/results}"                     # keep on persistent storage
DATA="${DATA:-$REPO/benchmarks/data}"                   # filled on the login node by --check-data

source "$ENV/bin/activate"
cd "$REPO"
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-8}"
export HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-1}"            # the checkpoint was fetched on the login node

nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
python - <<'PY'
import torch
assert torch.cuda.is_available(), "no CUDA device in this job"
name = torch.cuda.get_device_name(0)
total = torch.cuda.get_device_properties(0).total_memory / 2**30
print(f"torch {torch.__version__}, {name}, {total:.1f} GiB")
assert "MIG" not in name.upper(), "this is a MIG slice; request a whole GPU"
PY

python benchmarks/run.py --tier "$TIER" --out "$RESULTS" --data-dir "$DATA" ${CHECKPOINT:+--checkpoint "$CHECKPOINT"}
python benchmarks/validate_results.py --results "$RESULTS" --tier "$TIER" || true
python benchmarks/analyze.py --results "$RESULTS"
