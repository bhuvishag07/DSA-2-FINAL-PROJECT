"""Reproducible Benchmarking and Graph Generation for CPU Scheduling Algorithms."""

import os
import random
import sys
import time
from typing import Any, Callable, Dict, List

import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from algorithms.fcfs import run_fcfs
from algorithms.round_robin import run_round_robin
from algorithms.sjf import run_sjf

WORKLOAD_SIZES = [10, 50, 100, 500, 1000, 5000]
RANDOM_SEED = 42
REPEATS = 5


def generate_workload(num_processes: int, seed: int) -> List[Dict[str, Any]]:
    """Generate a reproducible random CPU workload."""
    rng = random.Random(seed)
    workload: List[Dict[str, Any]] = []
    current_arrival = 0
    for i in range(1, num_processes + 1):
        # Inter-arrival times between 0 and 4 create realistic contention + occasional idle gaps
        current_arrival += rng.randint(0, 4)
        burst_time = rng.randint(1, 20)
        workload.append(
            {
                "pid": f"P{i}",
                "arrival_time": current_arrival,
                "burst_time": burst_time,
            }
        )
    return workload


def verify_result_correctness(workload: List[Dict[str, Any]], result: Dict[str, Any]) -> None:
    """Verify basic correctness invariants before recording benchmark metrics."""
    metrics = result["process_metrics"]
    assert len(metrics) == len(workload), "Process count mismatch."
    expected_burst = sum(p["burst_time"] for p in workload)
    assert result["summary"]["total_cpu_busy_time"] == expected_burst, "CPU busy time mismatch."
    for m in metrics:
        assert m["completion_time"] >= m["arrival_time"]
        assert m["waiting_time"] >= 0
        assert m["turnaround_time"] >= 0
        assert m["response_time"] >= 0


def measure_algorithm(
    func: Callable[[List[Dict[str, Any]]], Dict[str, Any]],
    workload: List[Dict[str, Any]],
    repeats: int = REPEATS,
) -> Dict[str, Any]:
    """Measure pure simulation runtime (excluding I/O and plotting) over multiple repeats."""
    # Warm-up and correctness verification before timing
    first_result = func(workload)
    verify_result_correctness(workload, first_result)

    runtimes_ms: List[float] = []
    for _ in range(repeats):
        start = time.perf_counter()
        _ = func(workload)
        end = time.perf_counter()
        runtimes_ms.append((end - start) * 1000.0)

    avg_runtime_ms = sum(runtimes_ms) / len(runtimes_ms)
    return {
        "result": first_result,
        "avg_runtime_ms": avg_runtime_ms,
        "min_runtime_ms": min(runtimes_ms),
        "max_runtime_ms": max(runtimes_ms),
    }


def run_all_benchmarks(output_dir: str = PROJECT_ROOT, verbose: bool = False) -> pd.DataFrame:
    """Execute benchmarks across all workload sizes and save CSV + PNG graphs."""
    algorithms: List[tuple[str, Callable[[List[Dict[str, Any]]], Dict[str, Any]]]] = [
        ("FCFS", run_fcfs),
        ("SJF", run_sjf),
        ("RR (Q=2)", lambda w: run_round_robin(w, time_quantum=2)),
        ("RR (Q=3)", lambda w: run_round_robin(w, time_quantum=3)),
        ("RR (Q=4)", lambda w: run_round_robin(w, time_quantum=4)),
    ]

    rows: List[Dict[str, Any]] = []

    for size in WORKLOAD_SIZES:
        if verbose:
            print(f"  -> Benchmarking workload size N = {size} processes...", flush=True)
        workload = generate_workload(size, seed=RANDOM_SEED + size)
        for algo_name, algo_fn in algorithms:
            measurement = measure_algorithm(algo_fn, workload, repeats=REPEATS)
            res = measurement["result"]
            summary = res["summary"]
            rows.append(
                {
                    "dataset_size": size,
                    "algorithm": algo_name,
                    "avg_runtime_ms": round(measurement["avg_runtime_ms"], 4),
                    "min_runtime_ms": round(measurement["min_runtime_ms"], 4),
                    "max_runtime_ms": round(measurement["max_runtime_ms"], 4),
                    "avg_waiting_time": round(summary["avg_waiting_time"], 4),
                    "avg_turnaround_time": round(summary["avg_turnaround_time"], 4),
                    "avg_response_time": round(summary["avg_response_time"], 4),
                    "throughput": round(summary["throughput"], 6),
                    "total_execution_time": summary["total_execution_time"],
                    "operations": res["operations"],
                    "context_switches": summary["context_switches"],
                }
            )

    df = pd.DataFrame(rows)
    results_path = os.path.join(output_dir, "benchmarks", "results.csv")
    os.makedirs(os.path.dirname(results_path), exist_ok=True)
    df.to_csv(results_path, index=False)

    generate_graphs(df, os.path.join(output_dir, "graphs"))
    return df


def _plot_metric(
    df: pd.DataFrame,
    metric_col: str,
    title: str,
    ylabel: str,
    output_path: str,
) -> None:
    """Plot a line chart comparing algorithms across dataset sizes."""
    plt.figure(figsize=(10, 6))
    markers = {
        "FCFS": "o",
        "SJF": "s",
        "RR (Q=2)": "^",
        "RR (Q=3)": "D",
        "RR (Q=4)": "v",
    }

    for algo_name in df["algorithm"].unique():
        subset = df[df["algorithm"] == algo_name].sort_values("dataset_size")
        plt.plot(
            subset["dataset_size"],
            subset[metric_col],
            marker=markers.get(algo_name, "o"),
            linewidth=2,
            label=algo_name,
        )

    plt.title(title, fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Workload Size (Number of Processes)", fontsize=12)
    plt.ylabel(ylabel, fontsize=12)
    plt.xscale("log")
    plt.xticks(WORKLOAD_SIZES, [str(s) for s in WORKLOAD_SIZES])
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend(title="Scheduling Algorithm", fontsize=10)
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def generate_graphs(df: pd.DataFrame, graphs_dir: str) -> None:
    """Generate the three required comparison graphs."""
    os.makedirs(graphs_dir, exist_ok=True)

    _plot_metric(
        df,
        metric_col="avg_runtime_ms",
        title="Runtime Comparison: FCFS vs SJF vs Round Robin",
        ylabel="Average Execution Runtime (ms)",
        output_path=os.path.join(graphs_dir, "runtime_comparison.png"),
    )
    _plot_metric(
        df,
        metric_col="avg_waiting_time",
        title="Average Waiting Time Comparison Across Workload Sizes",
        ylabel="Average Waiting Time (CPU time units)",
        output_path=os.path.join(graphs_dir, "waiting_time_comparison.png"),
    )
    _plot_metric(
        df,
        metric_col="avg_turnaround_time",
        title="Average Turnaround Time Comparison Across Workload Sizes",
        ylabel="Average Turnaround Time (CPU time units)",
        output_path=os.path.join(graphs_dir, "turnaround_comparison.png"),
    )


if __name__ == "__main__":
    results_df = run_all_benchmarks()
    print("Benchmark complete. Summary:")
    print(results_df.to_string(index=False))
