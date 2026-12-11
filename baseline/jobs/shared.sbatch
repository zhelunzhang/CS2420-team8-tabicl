#!/bin/bash
#SBATCH -J tabicl-shared
#SBATCH --gres=gpu:1
#SBATCH -c 4
#SBATCH --mem=48G
#SBATCH -t 02:00:00
#SBATCH -o logs/%x-%j.out
# Shared attention maps (Tiling 5) on GPU. usage: sbatch -p <partition> jobs/shared.sbatch <tag>
cd "${SLURM_SUBMIT_DIR:-$PWD}"   # submit from the baseline/ directory
source "${VENV:-.venv}/bin/activate"
export HF_HUB_OFFLINE=1
OUT=results/${1:-run}_shared; mkdir -p $OUT
nvidia-smi --query-gpu=name,memory.total --format=csv
run() { name=$1; shift; echo "=== $name $*"; python src/bench.py "$@" --only_shared --out $OUT/$name.json || echo "FAILED $name"; }
# the team's six fidelity tasks, in their setting: 2,048 support + 512 query rows, 3 split seeds
for d in adult bank_marketing credit_default phishing satimage spambase; do
  for s in 101 202 303; do run ${d}_s$s --data $d --query 512 --seed $s --reps 10; done
done
# larger query sets and other tables
for d in htru2 magic electricity miniboone covertype jannis; do run ${d}_q8192 --data $d --reps 10; done
run synth512 --data synth --features 512 --reps 3 --warmup 1
for d in madelon christine bioresponse; do run ${d} --data $d --reps 3 --warmup 1; done
