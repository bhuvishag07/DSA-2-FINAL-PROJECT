"""Round Robin (RR - Preemptive) CPU Scheduling Algorithm.

Data Structure: FIFO Ready Queue (collections.deque)
Type: Preemptive with configurable time quantum
"""

from collections import deque
from typing import Any, Dict, List


def run_round_robin(
    processes: List[Dict[str, Any]], time_quantum: int = 2
) -> Dict[str, Any]:
    """Simulate preemptive Round Robin (RR) CPU scheduling.

    Args:
        processes: List of dicts with keys 'pid', 'arrival_time', and 'burst_time'.
        time_quantum: Maximum CPU time slice per dispatch (must be > 0).

    Returns:
        Dictionary containing algorithm name, per-process metrics, summary metrics,
        Gantt chart segments, and queue operation count.
    """
    if time_quantum <= 0:
        raise ValueError("time_quantum must be a positive integer.")

    algo_label = f"Round Robin (Q={time_quantum})"

    if not processes:
        return {
            "algorithm": algo_label,
            "time_quantum": time_quantum,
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

    # Sort processes chronologically by arrival time, preserving input order on ties
    sorted_processes = [
        proc
        for _, proc in sorted(
            enumerate(processes),
            key=lambda item: (int(item[1]["arrival_time"]), item[0]),
        )
    ]

    n = len(sorted_processes)
    remaining_burst = [int(p["burst_time"]) for p in sorted_processes]
    first_start_time: List[int] = [-1] * n

    ready_queue: deque = deque()
    idx = 0
    current_time = 0
    total_busy_time = 0
    total_idle_time = 0
    operations = 0
    context_switches = 0

    process_metrics: List[Dict[str, Any]] = []
    gantt_chart: List[Dict[str, Any]] = []
    trace: List[Dict[str, Any]] = []

    while idx < n or ready_queue:
        # Advance clock if CPU is idle and no process is in the ready queue
        if not ready_queue and current_time < int(sorted_processes[idx]["arrival_time"]):
            next_arrival = int(sorted_processes[idx]["arrival_time"])
            gantt_chart.append(
                {"pid": "IDLE", "start": current_time, "end": next_arrival}
            )
            total_idle_time += next_arrival - current_time
            current_time = next_arrival

        # Enqueue all processes that have arrived by current_time
        while idx < n and int(sorted_processes[idx]["arrival_time"]) <= current_time:
            ready_queue.append(idx)
            operations += 1  # Queue enqueue
            idx += 1

        # Dispatch the front process from the FIFO ready queue
        proc_idx = ready_queue.popleft()
        operations += 1  # Queue dequeue
        context_switches += 1

        proc = sorted_processes[proc_idx]
        if first_start_time[proc_idx] == -1:
            first_start_time[proc_idx] = current_time

        exec_time = min(time_quantum, remaining_burst[proc_idx])
        start_time = current_time
        end_time = start_time + exec_time
        current_time = end_time

        remaining_burst[proc_idx] -= exec_time
        total_busy_time += exec_time

        gantt_chart.append(
            {"pid": proc["pid"], "start": start_time, "end": end_time}
        )
        trace.append(
            {
                "slice_num": context_switches,
                "pid": proc["pid"],
                "start": start_time,
                "end": end_time,
                "ran": exec_time,
                "remaining": remaining_burst[proc_idx],
            }
        )

        # Enqueue any processes that arrived during this execution slice BEFORE re-queuing
        while idx < n and int(sorted_processes[idx]["arrival_time"]) <= current_time:
            ready_queue.append(idx)
            operations += 1  # Queue enqueue
            idx += 1

        if remaining_burst[proc_idx] > 0:
            # Preempted: reinsert unfinished process at the back of the ready queue
            ready_queue.append(proc_idx)
            operations += 1  # Queue enqueue
        else:
            # Process completed
            arrival_time = int(proc["arrival_time"])
            burst_time = int(proc["burst_time"])
            completion_time = current_time
            turnaround_time = completion_time - arrival_time
            waiting_time = turnaround_time - burst_time
            response_time = first_start_time[proc_idx] - arrival_time

            process_metrics.append(
                {
                    "pid": proc["pid"],
                    "arrival_time": arrival_time,
                    "burst_time": burst_time,
                    "first_start_time": first_start_time[proc_idx],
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
        "context_switches": context_switches,
    }

    return {
        "algorithm": algo_label,
        "time_quantum": time_quantum,
        "process_metrics": process_metrics,
        "summary": summary,
        "gantt_chart": gantt_chart,
        "trace": trace,
        "operations": operations,
    }
