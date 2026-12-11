#!/bin/bash
#SBATCH --job-name=tf-tier
#SBATCH --partition=gpu_requeue
#SBATCH --gres=gpu:nvidia_a100-sxm4-80gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=0-03:00
#SBATCH --requeue
#SBATCH --output=slurm-logs/%x-%j.out
# One or more tiers of the tabicl-fast benchmark on one whole GPU. Resumable: finished jobs are skipped.
#
# Required environment (pass with --export=ALL,...):
#   FORK_DIR   checkout of the tabicl-fast fork with the patch in this directory applied
#   TIER       tiers to run, in order, e.g. "quick" or "discovery approx"
# Optional:
#   RESULTS    output directory (default: results/a100_80gb next to this script's submit directory)
#   VENV       virtualenv with the fork's dependencies (default: $FORK_DIR/.venv)
#   DATA_DIR   OpenML cache of the benchmark (default: $FORK_DIR/benchmarks/data)
#   ALLOW_MIG  set to 1 to allow a MIG slice (dry runs only; timings are not comparable)
set -euo pipefail
TIER="${TIER:?set TIER}"
FORK_DIR="${FORK_DIR:?set FORK_DIR}"
HERE="${SLURM_SUBMIT_DIR:-$PWD}"
RESULTS="${RESULTS:-$HERE/results/a100_80gb}"
DATA_DIR="${DATA_DIR:-$FORK_DIR/benchmarks/data}"
source "${VENV:-$FORK_DIR/.venv}/bin/activate"
cd "$FORK_DIR"
export PYTHONPATH="$FORK_DIR/src" HF_HUB_OFFLINE=1 OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-8}"
mkdir -p "$RESULTS"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
python - <<'PY'
import os, torch, tabicl
name = torch.cuda.get_device_name(0)
print(f"torch {torch.__version__}, {name}, {torch.cuda.get_device_properties(0).total_memory / 2**30:.1f} GiB"); print(tabicl.__file__)
assert os.environ.get("ALLOW_MIG") == "1" or "MIG" not in name.upper(), "this is a MIG slice; request a whole GPU"
assert os.path.realpath(tabicl.__file__).startswith(os.path.realpath(os.environ["FORK_DIR"])), "tabicl is not imported from FORK_DIR"
PY
# First run in a results directory: GPU test suite, host audit and provenance.
if [ ! -f "$RESULTS/preflight-cuda.log" ]; then
  pytest tests/test_fast_cuda.py -v -p no:cacheprovider > "$RESULTS/preflight-cuda.log" 2>&1 || true
  tail -3 "$RESULTS/preflight-cuda.log"
  python benchmarks/host_audit.py --device cuda --out "$RESULTS/host_audit.json" > /dev/null
  git rev-parse HEAD > "$RESULTS/fork-commit.txt"; pip freeze > "$RESULTS/pip-freeze.txt"; nvidia-smi > "$RESULTS/nvidia-smi.txt"
fi
for T in $TIER; do
  python benchmarks/run.py --tier "$T" --out "$RESULTS" --data-dir "$DATA_DIR"
  python benchmarks/validate_results.py --results "$RESULTS" --tier "$T" || true
done
