"""Main CLI entry point for DSA-II Case Study No. 85: Fair CPU Process Scheduler Simulation."""

import os
import sys
from typing import Any, Dict, List

import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from algorithms.fcfs import run_fcfs
from algorithms.round_robin import run_round_robin
from algorithms.sjf import run_sjf
from benchmarks.benchmark import run_all_benchmarks

SAMPLE_DATA_PATH = os.path.join(PROJECT_ROOT, "datasets", "sample_data.csv")


def load_processes_from_csv(csv_path: str) -> List[Dict[str, Any]]:
    """Load processes from a CSV file with columns pid, arrival_time, burst_time."""
    df = pd.read_csv(csv_path)
    processes: List[Dict[str, Any]] = []
    for _, row in df.iterrows():
        processes.append(
            {
                "pid": str(row["pid"]),
                "arrival_time": int(row["arrival_time"]),
                "burst_time": int(row["burst_time"]),
            }
        )
    return processes


def format_gantt_chart(gantt_chart: List[Dict[str, Any]]) -> str:
    """Format a computed Gantt chart schedule into a readable timeline string."""
    if not gantt_chart:
        return "(empty schedule)"
    parts = [str(gantt_chart[0]["start"])]
    for seg in gantt_chart:
        parts.append(f"{seg['pid']} | {seg['end']}")
    return " | ".join(parts)


def display_input_processes(processes: List[Dict[str, Any]]) -> None:
    """Display the input workload table."""
    print("\n--- Input Processes ---")
    input_df = pd.DataFrame(processes).rename(
        columns={
            "pid": "PID",
            "arrival_time": "Arrival Time",
            "burst_time": "Burst Time",
        }
    )
    print(input_df.to_string(index=False))


def display_algorithm_trace(result: Dict[str, Any]) -> None:
    """Display algorithm-specific execution trace computed during simulation."""
    algo = result["algorithm"]
    trace = result.get("trace", [])

    if algo == "FCFS":
        order = " -> ".join(step["pid"] for step in trace)
        print("\n--- FCFS Execution Order (FIFO Queue) ---")
        print(f"Sequence: {order}")
        for step in trace:
            print(
                f"  [t={step['start']:>2} -> {step['end']:>2}] "
                f"Execute {step['pid']} (Arrival={step['arrival_time']}, Burst={step['burst_time']})"
            )

    elif algo == "SJF":
        order = " -> ".join(step["selected_pid"] for step in trace)
        print("\n--- SJF Ready-Process Selection Logic (Min-Heap) ---")
        print(f"Execution Sequence: {order}")
        for step in trace:
            pool_str = ", ".join(
                f"{p['pid']}(BT={p['burst_time']}, AT={p['arrival_time']})"
                for p in step["ready_pool"]
            )
            print(
                f"  t={step['dispatch_time']:>2} | Ready Min-Heap: [{pool_str}] "
                f"-> Selected {step['selected_pid']} (BT={step['burst_time']}) "
                f"[{step['start']} -> {step['end']}]"
            )

    elif algo.startswith("Round Robin"):
        print(f"\n--- {algo} Time-Slice Execution Trace ---")
        for step in trace:
            status = "COMPLETED" if step["remaining"] == 0 else f"Remaining={step['remaining']}"
            print(
                f"  Slice {step['slice_num']:>2}: [t={step['start']:>2} -> {step['end']:>2}] "
                f"{step['pid']} | Ran={step['ran']} | {status}"
            )


def display_single_result(
    processes: List[Dict[str, Any]], result: Dict[str, Any]
) -> None:
    """Print input processes, trace, metrics, summary, and Gantt chart."""
    print("\n" + "=" * 78)
    print(f"Algorithm: {result['algorithm']}")
    print("=" * 78)

    display_input_processes(processes)
    display_algorithm_trace(result)

    print("\n--- Process Scheduling Metrics ---")
    metrics_df = pd.DataFrame(result["process_metrics"])
    if not metrics_df.empty:
        metrics_df = metrics_df.sort_values("pid")
        display_df = metrics_df[
            [
                "pid",
                "arrival_time",
                "burst_time",
                "completion_time",
                "waiting_time",
                "turnaround_time",
                "response_time",
            ]
        ].rename(
            columns={
                "pid": "PID",
                "arrival_time": "Arrival",
                "burst_time": "Burst",
                "completion_time": "Completion",
                "waiting_time": "Waiting",
                "turnaround_time": "Turnaround",
                "response_time": "Response",
            }
        )
        print(display_df.to_string(index=False))

    s = result["summary"]
    print("\n--- Average & Overall Metrics ---")
    print(f"Average Waiting Time    : {s['avg_waiting_time']:.2f}")
    print(f"Average Turnaround Time : {s['avg_turnaround_time']:.2f}")
    print(f"Average Response Time   : {s['avg_response_time']:.2f}")
    print(f"Throughput              : {s['throughput']:.4f} processes/unit time")
    print(f"Total Execution Time    : {s['total_execution_time']} time units")
    print(f"Context Switches        : {s['context_switches']}")
    print(f"Data Structure Ops      : {result['operations']}")

    print("\n--- Gantt Chart ---")
    print(f"{result['algorithm']}:")
    print(format_gantt_chart(result["gantt_chart"]))
    print("=" * 78)


def display_comparison(processes: List[Dict[str, Any]]) -> None:
    """Run FCFS, SJF, and Round Robin (Q=2, 3, 4) and display side-by-side comparison."""
    results = [
        run_fcfs(processes),
        run_sjf(processes),
        run_round_robin(processes, time_quantum=2),
        run_round_robin(processes, time_quantum=3),
        run_round_robin(processes, time_quantum=4),
    ]

    comparison_rows = []
    for res in results:
        s = res["summary"]
        comparison_rows.append(
            {
                "Algorithm": res["algorithm"],
                "Avg Wait": round(s["avg_waiting_time"], 2),
                "Avg TAT": round(s["avg_turnaround_time"], 2),
                "Avg Resp": round(s["avg_response_time"], 2),
                "Throughput": round(s["throughput"], 4),
                "Total Time": s["total_execution_time"],
                "Switches": s["context_switches"],
                "DS Ops": res["operations"],
            }
        )

    print("\n" + "=" * 86)
    print("SIDE-BY-SIDE ALGORITHM COMPARISON (Identical Dataset: 5 Processes)")
    print("=" * 86)
    print(pd.DataFrame(comparison_rows).to_string(index=False))

    print("\n--- Gantt Charts ---")
    for res in results:
        print(f"\n{res['algorithm']}:")
        print(format_gantt_chart(res["gantt_chart"]))
    print("=" * 86)


def print_welcome_banner() -> None:
    """Display the academic project welcome screen."""
    print("DSA-II | Case Study No. 85")
    print("Student: Bhuvisha Gohil")
    print("ITM Skills University\n")
    print("Algorithms:")
    print("1. First Come First Served (FCFS)")
    print("2. Shortest Job First (SJF)")
    print("3. Round Robin (RR)\n")
    print("=" * 56)


def print_menu() -> None:
    """Display the interactive simulation menu."""
    print("\n1. Run FCFS")
    print("2. Run SJF")
    print("3. Run Round Robin")
    print("4. Compare All Algorithms")
    print("5. Run Performance Benchmark")
    print("6. Exit")


def main() -> None:
    """Run the interactive terminal application."""
    processes = load_processes_from_csv(SAMPLE_DATA_PATH)
    print_welcome_banner()

    while True:
        print_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            display_single_result(processes, run_fcfs(processes))
        elif choice == "2":
            display_single_result(processes, run_sjf(processes, include_trace=True))
        elif choice == "3":
            q_input = input("Enter time quantum (e.g., 2, 3, 4) [default 2]: ").strip()
            try:
                quantum = int(q_input) if q_input else 2
                display_single_result(
                    processes, run_round_robin(processes, time_quantum=quantum)
                )
            except ValueError as exc:
                print(f"Invalid time quantum: {exc}")
        elif choice == "4":
            display_comparison(processes)
        elif choice == "5":
            print("\nRunning performance benchmarks across N = [10, 50, 100, 500, 1000, 5000]...")
            df = run_all_benchmarks(PROJECT_ROOT, verbose=True)
            print("\nBenchmark Results:")
            print(df.to_string(index=False))
            print("\nSaved CSV to benchmarks/results.csv and graphs to graphs/*.png")
        elif choice == "6":
            print("Exiting Fair CPU Process Scheduler Simulation. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 6.")


if __name__ == "__main__":
    main()
