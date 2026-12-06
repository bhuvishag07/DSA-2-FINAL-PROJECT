"""Shortest Job First (SJF - Non-Preemptive) CPU Scheduling Algorithm.

Data Structure: Min-Heap / Priority Queue (heapq)
Type: Non-preemptive
Tie-breaking: (burst_time, arrival_time, pid)
"""

import heapq
from typing import Any, Dict, List, Tuple


def run_sjf(
    processes: List[Dict[str, Any]], include_trace: bool = False
) -> Dict[str, Any]:
    """Simulate non-preemptive Shortest Job First (SJF) scheduling.

    Args:
        processes: List of dicts with keys 'pid', 'arrival_time', and 'burst_time'.

    Returns:
        Dictionary containing algorithm name, per-process metrics, summary metrics,
        Gantt chart segments, and heap operation count.
    """
    if not processes:
        return {
            "algorithm": "SJF",
            "process_metrics": [],
            "summary": {
                "avg_waiting_time": 0.0,
                "avg_turnaround_time": 0.0,
                "avg_response_time": 0.0,
                "throughput": 0.0,
                "total_execution_time": 0,
                "total_cpu_busy_time": 0,
                "total_idle_time": 0,
                "context_switches": 0,
            },
            "gantt_chart": [],
            "operations": 0,
        }

    # Sort by arrival time and process ID to stream arrivals in chronological order
    sorted_processes = sorted(
        processes,
        key=lambda p: (int(p["arrival_time"]), str(p["pid"])),
    )

    n = len(sorted_processes)
    idx = 0
    current_time = 0
    total_busy_time = 0
    total_idle_time = 0
    operations = 0

    # Min-Heap storing (burst_time, arrival_time, pid, process_dict)
    ready_heap: List[Tuple[int, int, str, Dict[str, Any]]] = []
    process_metrics: List[Dict[str, Any]] = []
    gantt_chart: List[Dict[str, Any]] = []
    trace: List[Dict[str, Any]] = []

    while idx < n or ready_heap:
        # If no process is ready, advance CPU clock to the next arrival (idle period)
        if not ready_heap and current_time < int(sorted_processes[idx]["arrival_time"]):
            next_arrival = int(sorted_processes[idx]["arrival_time"])
            gantt_chart.append(
                {"pid": "IDLE", "start": current_time, "end": next_arrival}
            )
            total_idle_time += next_arrival - current_time
            current_time = next_arrival

        # Push all processes that have arrived by current_time into the Min-Heap
        while idx < n and int(sorted_processes[idx]["arrival_time"]) <= current_time:
            proc = sorted_processes[idx]
            heapq.heappush(
                ready_heap,
                (int(proc["burst_time"]), int(proc["arrival_time"]), str(proc["pid"]), proc),
            )
            operations += 1  # Heap push
            idx += 1

        # Snapshot ready Min-Heap contents only when viva trace is requested (avoids O(n^2 log n) in benchmarks)
        ready_snapshot = (
            [
                {"pid": p_id, "burst_time": b_t, "arrival_time": a_t}
                for b_t, a_t, p_id, _ in sorted(ready_heap)
            ]
            if include_trace
            else []
        )

        # Pop the process with the shortest burst time (tie-broken by arrival, then pid)
        burst_time, arrival_time, pid, proc = heapq.heappop(ready_heap)
        operations += 1  # Heap pop

        start_time = current_time
        completion_time = start_time + burst_time
        turnaround_time = completion_time - arrival_time
        waiting_time = turnaround_time - burst_time
        response_time = start_time - arrival_time

        current_time = completion_time
        total_busy_time += burst_time

        gantt_chart.append({"pid": pid, "start": start_time, "end": completion_time})
        if include_trace:
            trace.append(
                {
                    "dispatch_time": start_time,
                    "ready_pool": ready_snapshot,
                    "selected_pid": pid,
                    "burst_time": burst_time,
                    "start": start_time,
                    "end": completion_time,
                }
            )
        process_metrics.append(
            {
                "pid": pid,
                "arrival_time": arrival_time,
                "burst_time": burst_time,
                "first_start_time": start_time,
                "completion_time": completion_time,
                "turnaround_time": turnaround_time,
                "waiting_time": waiting_time,
                "response_time": response_time,
            }
        )

    total_execution_time = current_time

    summary = {
        "avg_waiting_time": sum(p["waiting_time"] for p in process_metrics) / n,
        "avg_turnaround_time": sum(p["turnaround_time"] for p in process_metrics) / n,
        "avg_response_time": sum(p["response_time"] for p in process_metrics) / n,
        "throughput": n / total_execution_time if total_execution_time > 0 else 0.0,
        "total_execution_time": total_execution_time,
        "total_cpu_busy_time": total_busy_time,
        "total_idle_time": total_idle_time,
        "context_switches": n,
    }

    return {
        "algorithm": "SJF",
        "process_metrics": process_metrics,
        "summary": summary,
        "gantt_chart": gantt_chart,
        "trace": trace,
        "operations": operations,
    }
