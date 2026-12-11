#!/bin/bash
#SBATCH -J tabicl-smoke
#SBATCH -p gpu_test
#SBATCH --gres=gpu:1
#SBATCH -c 4
#SBATCH --mem=24G
#SBATCH -t 00:20:00
#SBATCH -o logs/%x-%j.out
cd "${SLURM_SUBMIT_DIR:-$PWD}"   # submit from the baseline/ directory
source "${VENV:-.venv}/bin/activate"
export HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv
python src/bench.py --data christine --reps 2 --warmup 1 --out results/smoke_christine.json && python src/bench.py --data htru2 --amp --reps 5 --warmup 2 --out results/smoke_htru2_amp.json
