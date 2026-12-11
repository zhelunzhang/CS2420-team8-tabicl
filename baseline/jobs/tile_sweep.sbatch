#!/bin/bash
#SBATCH -J tabicl-tiles
#SBATCH --gres=gpu:1
#SBATCH -c 4
#SBATCH --mem=48G
#SBATCH -t 04:00:00
#SBATCH -o logs/%x-%j.out
# Tile size x table width sweep.
# usage: sbatch -p <partition> jobs/tile_sweep.sbatch <tag>
cd "${SLURM_SUBMIT_DIR:-$PWD}"   # submit from the baseline/ directory
source "${VENV:-.venv}/bin/activate"
export HF_HUB_OFFLINE=1
TAG=${1:-run}
nvidia-smi --query-gpu=name,memory.total --format=csv
T=results/${TAG}_tiles; mkdir -p $T
sw() { name=$1; shift; echo "=== $name $*"; python src/sweep_tile.py "$@" --out $T/$name.json || echo "FAILED $name"; }
for f in 8 32 128; do sw synth${f}_fp32 --data synth --features $f; done
sw synth512_fp32 --data synth --features 512 --reps 5 --warmup 1
sw synth1024_fp32 --data synth --features 1024 --reps 3 --warmup 1
for f in 8 128 512; do sw synth${f}_amp --data synth --features $f --amp --reps 5 --warmup 1; done
sw htru2_fp32 --data htru2
sw covertype_fp32 --data covertype
sw christine_fp32 --data christine --reps 3 --warmup 1
