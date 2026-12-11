# tabicl-fast GPU benchmark

Measures the fork's execution options against stock TabICL, and its opt-in
approximate row stage against its own accuracy gate.

- **How to run it, step by step, with every expected output:**
  [../docs/GPU_RUNBOOK.md](../docs/GPU_RUNBOOK.md).
- **What is measured and what counts as success:** [PROTOCOL.md](PROTOCOL.md),
  fixed on 28 November 2026 and amended once on 29 November 2026, both before
  any GPU run.

Nothing in this directory has been run on a GPU yet. The harness has been run
end to end on CPU with random weights (`--tier smoke`).

## Short version

```sh
pip install -e . pytest pandas matplotlib            # repository root, branch tabicl-fast

pytest tests/test_fast_cuda.py tests/test_fast_pipeline.py tests/test_fast_memory.py \
       tests/test_fast_claims.py tests/test_tied_rows.py -q        # preflight; all must pass
python benchmarks/host_audit.py --device cuda --out results/host_audit.json
for tier in discovery confirmation approx; do python benchmarks/run.py --tier $tier --check-data; done

python benchmarks/run.py --tier quick --out results               # first look
for tier in discovery confirmation ensemble regime pressure approx; do
  python benchmarks/run.py --tier $tier --out results
done
python benchmarks/validate_results.py --results results           # is everything there?
python benchmarks/analyze.py --results results                    # results/analysis/REPORT.md
```

Runs are resumable: a job whose result file exists is skipped. `--retry-failed`
reruns failed jobs, `--only adult higgs` restricts datasets, `--skip-memory`
skips the per-arm memory processes.

## Files

| File | Role |
|---|---|
| `suite.py` | datasets, roles, workload shapes, arms, tiers, pre-declared arms, gates, amendments |
| `run.py` | runs a tier; one fresh process per job |
| `worker.py` | one process: timing of all arms, or one arm's memory |
| `validate_results.py` | compares a results directory with `suite.py`; `--manifest` lists every required file |
| `analyze.py` | tables, figures and `REPORT.md` |
| `host_audit.py` | operations, device queries and host reads per tile on this machine |
| `slurm/fasrc_a100.sbatch` | batch template for one A100 on FASRC Cannon |
| `colab_benchmark.ipynb` | the same steps in Colab, results on Drive |
| `PROTOCOL.md` | what is measured and what counts as success |

## Known gaps to close on the first GPU session

- The OpenML ids and Hugging Face paths in `suite.py` were written without
  network access. `--check-data` prints what each id actually returns.
- The CUDA paths (streams, graph capture, the automatic tile size on a real
  device, tied rows under AMP) have not been executed in this fork.
  `tests/test_fast_cuda.py` is the first time they run.
- Run time per tier is unknown until the quick tier has run. `run.py` prints
  the time of each job and an estimate of the time left.
