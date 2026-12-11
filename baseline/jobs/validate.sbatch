#!/bin/bash
#SBATCH -J tabicl-valid
#SBATCH --gres=gpu:1
#SBATCH -c 4
#SBATCH --mem=48G
#SBATCH -t 04:00:00
#SBATCH -o logs/%x-%j.out
# End-to-end run of the adaptive rule on splits that were not used to choose its threshold.
cd "${SLURM_SUBMIT_DIR:-$PWD}"   # submit from the baseline/ directory
source "${VENV:-.venv}/bin/activate"
export HF_HUB_OFFLINE=1
A=results/${1:-run}_adaptive_valid; mkdir -p $A
nvidia-smi --query-gpu=name,memory.total --format=csv
ad() { name=$1; shift; echo "=== $name $*"; python src/adaptive.py --mode auto --time "$@" --out $A/$name.json > logs/val_$name.log 2>&1 || echo "FAILED $name"; }
for d in adult bank_marketing credit_default phishing satimage spambase; do
  for s in 404 505; do ad ${d}_s$s --data $d --query 512 --seed $s --reps 5; done
done
for d in htru2 magic electricity miniboone covertype jannis; do ad ${d}_s7 --data $d --seed 7 --reps 5; done
for s in 3 4; do
  ad madelon_s$s --data madelon --seed $s --reps 3
  ad synth512_s$s --data synth --features 512 --seed $s --reps 2
  ad bioresponse_s$s --data bioresponse --seed $s --reps 2
  ad christine_s$s --data christine --seed $s --reps 2
done
