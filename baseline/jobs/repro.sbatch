#!/bin/bash
#SBATCH -J tabicl-repro
#SBATCH --gres=gpu:1
#SBATCH -c 4
#SBATCH --mem=48G
#SBATCH -t 02:00:00
#SBATCH -o logs/%x-%j.out
# usage: sbatch -p <partition> jobs/repro.sbatch <tag>
cd "${SLURM_SUBMIT_DIR:-$PWD}"   # submit from the baseline/ directory
source "${VENV:-.venv}/bin/activate"
export HF_HUB_OFFLINE=1
TAG=${1:-run}
OUT=results/$TAG; mkdir -p $OUT
nvidia-smi --query-gpu=name,memory.total --format=csv
run() { name=$1; shift; echo "=== $name $*"; python src/bench.py "$@" --out $OUT/$name.json || echo "FAILED $name"; }
# headline table of the slides: HTRU2, 2048 support rows, 128-row query tiles
run htru2_fp32 --data htru2
run htru2_amp  --data htru2 --amp
# other narrow/medium tables
for d in magic electricity miniboone covertype jannis; do run ${d}_fp32 --data $d; done
# wide tables: synthetic 512 features (slide 2 setting uses 32-row tiles) and real ones
run synth512_t128_fp32 --data synth --features 512 --reps 5 --warmup 1
run synth512_t32_fp32  --data synth --features 512 --tile 32 --reps 5 --warmup 1
run synth512_t128_amp  --data synth --features 512 --amp --reps 5 --warmup 1
for d in madelon christine bioresponse; do run ${d}_fp32 --data $d --reps 5 --warmup 1; done
