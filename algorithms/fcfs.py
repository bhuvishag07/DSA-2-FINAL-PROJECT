"""First Come First Served (FCFS) CPU Scheduling Algorithm.

Data Structure: FIFO Queue (collections.deque)
Type: Non-preemptive
"""

from collections import deque
from typing import Any, Dict, List


def run_fcfs(processes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Simulate non-preemptive First Come First Served (FCFS) scheduling.

    Args:
        processes: List of dicts with keys 'pid', 'arrival_time', and 'burst_time'.

    Returns:
        Dictionary containing algorithm name, per-process metrics, summary metrics,
        Gantt chart segments, and queue operation count.
    """
    if not processes:
        return {
            "algorithm": "FCFS",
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

    # Sort by arrival time; preserve input order for simultaneous arrivals
    sorted_processes = [
        proc
        for _, proc in sorted(
            enumerate(processes),
            key=lambda item: (item[1]["arrival_time"], item[0]),
        )
    ]

    # Enqueue all processes into the FIFO queue in arrival order
    ready_queue: deque = deque()
    operations = 0
    for proc in sorted_processes:
        ready_queue.append(proc)
        operations += 1  # Queue enqueue

    current_time = 0
    total_busy_time = 0
    total_idle_time = 0
    process_metrics: List[Dict[str, Any]] = []
    gantt_chart: List[Dict[str, Any]] = []
    trace: List[Dict[str, Any]] = []

    while ready_queue:
        proc = ready_queue.popleft()
        operations += 1  # Queue dequeue

        arrival_time = int(proc["arrival_time"])
        burst_time = int(proc["burst_time"])

        # Handle CPU idle period if next process has not arrived yet
        if current_time < arrival_time:
            gantt_chart.append(
                {"pid": "IDLE", "start": current_time, "end": arrival_time}
            )
            total_idle_time += arrival_time - current_time
            current_time = arrival_time

        start_time = current_time
        completion_time = start_time + burst_time
        turnaround_time = completion_time - arrival_time
        waiting_time = turnaround_time - burst_time
        response_time = start_time - arrival_time

        current_time = completion_time
        total_busy_time += burst_time

        gantt_chart.append(
            {"pid": proc["pid"], "start": start_time, "end": completion_time}
        )
        trace.append(
            {
                "pid": proc["pid"],
                "arrival_time": arrival_time,
                "burst_time": burst_time,
                "start": start_time,
                "end": completion_time,
            }
        )
        process_metrics.append(
            {
                "pid": proc["pid"],
                "arrival_time": arrival_time,
                "burst_time": burst_time,
                "first_start_time": start_time,
                "completion_time": completion_time,
                "turnaround_time": turnaround_time,
                "waiting_time": waiting_time,
                "response_time": response_time,
            }
        )

    num_processes = len(process_metrics)
    total_execution_time = current_time

    summary = {
        "avg_waiting_time": sum(p["waiting_time"] for p in process_metrics) / num_processes,
        "avg_turnaround_time": sum(p["turnaround_time"] for p in process_metrics) / num_processes,
        "avg_response_time": sum(p["response_time"] for p in process_metrics) / num_processes,
        "throughput": num_processes / total_execution_time if total_execution_time > 0 else 0.0,
        "total_execution_time": total_execution_time,
        "total_cpu_busy_time": total_busy_time,
        "total_idle_time": total_idle_time,
        "context_switches": num_processes,
    }

    return {
        "algorithm": "FCFS",
        "process_metrics": process_metrics,
        "summary": summary,
        "gantt_chart": gantt_chart,
        "trace": trace,
        "operations": operations,
    }
