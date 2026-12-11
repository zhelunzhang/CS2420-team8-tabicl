#!/bin/bash
# Submit the four benchmark tiers on a whole A100 80GB and a whole H200 (FASRC partition and GPU names).
# usage: ./submit.sh            (run from this directory)
# Run "quick" first: it also writes the GPU test log and provenance files of each results directory.
set -euo pipefail
FORK_DIR="$(realpath "${FORK_DIR:-$(dirname "$0")/../fork}")"
mkdir -p slurm-logs
sub() { # name partition gres results tier time mem
  sbatch --parsable -p "$2" --gres="gpu:$3:1" -t "$6" --mem="$7" --job-name="$1" \
    --export="ALL,FORK_DIR=$FORK_DIR,TIER=$5,RESULTS=$PWD/results/$4" tier.sbatch
  sleep 1
}
for spec in "a100 gpu,gpu_requeue nvidia_a100-sxm4-80gb a100_80gb" "h200 gpu_h200,gpu_requeue nvidia_h200 h200"; do
  set -- $spec
  quick=$(sub "tf-quick-$1" "$2" "$3" "$4" quick 03:00:00 32G)
  echo "$1 quick $quick"
  # The other tiers wait for quick so that two jobs never write the provenance files at once.
  for t in confirmation discovery approx; do
    mem=32G; [ "$t" = approx ] && mem=64G
    id=$(sbatch --parsable --dependency=afterok:"$quick" -p "$2" --gres="gpu:$3:1" -t 03:00:00 --mem=$mem \
         --job-name="tf-$t-$1" --export="ALL,FORK_DIR=$FORK_DIR,TIER=$t,RESULTS=$PWD/results/$4" tier.sbatch)
    echo "$1 $t $id"; sleep 1
  done
done
