#!/bin/bash
#SBATCH -J tabicl-adapt
#SBATCH --gres=gpu:1
#SBATCH -c 4
#SBATCH --mem=48G
#SBATCH -t 05:00:00
#SBATCH -o logs/%x-%j.out
# Shared maps, sweep of n fixed heads x head order with both error proxies.
# usage: sbatch -p <partition> jobs/adaptive.sbatch <tag> <narrow|wide>
cd "${SLURM_SUBMIT_DIR:-$PWD}"   # submit from the baseline/ directory
source "${VENV:-.venv}/bin/activate"
export HF_HUB_OFFLINE=1
A=results/${1:-run}_adaptive; mkdir -p $A
nvidia-smi --query-gpu=name,memory.total --format=csv
ad() { name=$1; shift; echo "=== $name $*"; python src/adaptive.py "$@" --out $A/$name.json > logs/ad_$name.log 2>&1 || echo "FAILED $name"; }
if [ "$2" = narrow ]; then
  for d in adult bank_marketing credit_default phishing satimage spambase; do
    for s in 101 202 303; do ad ${d}_s$s --data $d --query 512 --seed $s; done
  done
  for d in htru2 magic electricity miniboone covertype jannis; do ad ${d}_q8192 --data $d --time; done
else
  for s in 0 1 2; do
    T=""; [ $s = 0 ] && T="--time --reps 2"
    ad madelon_s$s --data madelon --seed $s $T
    ad synth512_s$s --data synth --features 512 --seed $s $T
    ad bioresponse_s$s --data bioresponse --seed $s $T
    ad christine_s$s --data christine --seed $s $T
  done
fi
