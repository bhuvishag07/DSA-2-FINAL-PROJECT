"""Automated correctness tests for FCFS, SJF, and Round Robin schedulers."""

import os
import sys

import pytest

# Ensure project root is on sys.path for direct pytest or python execution
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from algorithms.fcfs import run_fcfs
from algorithms.round_robin import run_round_robin
from algorithms.sjf import run_sjf

SAMPLE_WORKLOAD = [
    {"pid": "P1", "arrival_time": 0, "burst_time": 5},
    {"pid": "P2", "arrival_time": 1, "burst_time": 3},
    {"pid": "P3", "arrival_time": 2, "burst_time": 8},
    {"pid": "P4", "arrival_time": 3, "burst_time": 2},
    {"pid": "P5", "arrival_time": 4, "burst_time": 6},
]


def assert_schedule_invariants(workload, result):
    """Verify universal scheduling correctness invariants on any result."""
    metrics = result["process_metrics"]
    gantt = result["gantt_chart"]
    summary = result["summary"]

    if not workload:
        assert metrics == []
        assert gantt == []
        assert summary["total_execution_time"] == 0
        assert summary["throughput"] == 0.0
        return

    # 1. Every process completes exactly once
    input_pids = sorted(p["pid"] for p in workload)
    output_pids = sorted(p["pid"] for p in metrics)
    assert output_pids == input_pids

    arrival_map = {p["pid"]: p["arrival_time"] for p in workload}
    burst_map = {p["pid"]: p["burst_time"] for p in workload}

    # 2. Mathematical relationships and non-negativity
    for m in metrics:
        pid = m["pid"]
        assert m["arrival_time"] == arrival_map[pid]
        assert m["burst_time"] == burst_map[pid]
        assert m["completion_time"] >= m["arrival_time"]
        assert m["first_start_time"] >= m["arrival_time"]
        assert m["waiting_time"] >= 0
        assert m["turnaround_time"] >= 0
        assert m["response_time"] >= 0
        assert m["turnaround_time"] == m["completion_time"] - m["arrival_time"]
        assert m["waiting_time"] == m["turnaround_time"] - m["burst_time"]
        assert m["response_time"] == m["first_start_time"] - m["arrival_time"]

    # 3. Gantt chart invariants: no execution before arrival, contiguous timeline, total CPU time
    executed_per_pid = {p["pid"]: 0 for p in workload}
    prev_end = 0
    for seg in gantt:
        assert seg["start"] == prev_end
        assert seg["end"] > seg["start"]
        prev_end = seg["end"]
        if seg["pid"] != "IDLE":
            assert seg["start"] >= arrival_map[seg["pid"]]
            executed_per_pid[seg["pid"]] += seg["end"] - seg["start"]

    assert executed_per_pid == burst_map
    assert summary["total_cpu_busy_time"] == sum(p["burst_time"] for p in workload)
    assert summary["total_execution_time"] == prev_end

    n = len(workload)
    assert summary["avg_waiting_time"] == pytest.approx(
        sum(m["waiting_time"] for m in metrics) / n
    )
    assert summary["avg_turnaround_time"] == pytest.approx(
        sum(m["turnaround_time"] for m in metrics) / n
    )
    assert summary["avg_response_time"] == pytest.approx(
        sum(m["response_time"] for m in metrics) / n
    )
    assert summary["throughput"] == pytest.approx(n / summary["total_execution_time"])


@pytest.mark.parametrize(
    "scheduler",
    [
        run_fcfs,
        run_sjf,
        lambda p: run_round_robin(p, time_quantum=2),
        lambda p: run_round_robin(p, time_quantum=3),
        lambda p: run_round_robin(p, time_quantum=4),
    ],
)
class TestUniversalInvariants:
    """Test all schedulers against edge cases and universal invariants."""

    def test_empty_input(self, scheduler):
        result = scheduler([])
        assert_schedule_invariants([], result)

    def test_single_process(self, scheduler):
        workload = [{"pid": "P1", "arrival_time": 0, "burst_time": 7}]
        result = scheduler(workload)
        assert_schedule_invariants(workload, result)
        m = result["process_metrics"][0]
        assert m["completion_time"] == 7
        assert m["waiting_time"] == 0
        assert m["turnaround_time"] == 7
        assert m["response_time"] == 0

    def test_same_arrival_times(self, scheduler):
        workload = [
            {"pid": "P1", "arrival_time": 0, "burst_time": 6},
            {"pid": "P2", "arrival_time": 0, "burst_time": 2},
            {"pid": "P3", "arrival_time": 0, "burst_time": 4},
        ]
        result = scheduler(workload)
        assert_schedule_invariants(workload, result)

    def test_same_burst_times(self, scheduler):
        workload = [
            {"pid": "P1", "arrival_time": 0, "burst_time": 4},
            {"pid": "P2", "arrival_time": 1, "burst_time": 4},
            {"pid": "P3", "arrival_time": 2, "burst_time": 4},
        ]
        result = scheduler(workload)
        assert_schedule_invariants(workload, result)

    def test_different_arrival_times(self, scheduler):
        result = scheduler(SAMPLE_WORKLOAD)
        assert_schedule_invariants(SAMPLE_WORKLOAD, result)

    def test_cpu_idle_periods(self, scheduler):
        workload = [
            {"pid": "P1", "arrival_time": 3, "burst_time": 2},
            {"pid": "P2", "arrival_time": 10, "burst_time": 4},
        ]
        result = scheduler(workload)
        assert_schedule_invariants(workload, result)
        assert result["summary"]["total_idle_time"] == 8  # [0,3] and [5,10]
        assert result["summary"]["total_execution_time"] == 14

    def test_very_short_processes(self, scheduler):
        workload = [
            {"pid": "P1", "arrival_time": 0, "burst_time": 1},
            {"pid": "P2", "arrival_time": 0, "burst_time": 1},
            {"pid": "P3", "arrival_time": 1, "burst_time": 1},
        ]
        result = scheduler(workload)
        assert_schedule_invariants(workload, result)

    def test_large_burst_times(self, scheduler):
        workload = [
            {"pid": "P1", "arrival_time": 0, "burst_time": 1000},
            {"pid": "P2", "arrival_time": 5, "burst_time": 500},
            {"pid": "P3", "arrival_time": 10, "burst_time": 250},
        ]
        result = scheduler(workload)
        assert_schedule_invariants(workload, result)


class TestHandCalculatedSampleDataset:
    """Verify exact hand-calculated results for the 5-process sample dataset."""

    def test_fcfs_sample_dataset(self):
        result = run_fcfs(SAMPLE_WORKLOAD)
        by_pid = {m["pid"]: m for m in result["process_metrics"]}

        assert by_pid["P1"]["completion_time"] == 5
        assert by_pid["P2"]["completion_time"] == 8
        assert by_pid["P3"]["completion_time"] == 16
        assert by_pid["P4"]["completion_time"] == 18
        assert by_pid["P5"]["completion_time"] == 24

        assert result["summary"]["avg_waiting_time"] == pytest.approx(7.4)
        assert result["summary"]["avg_turnaround_time"] == pytest.approx(12.2)
        assert result["summary"]["avg_response_time"] == pytest.approx(7.4)
        assert result["summary"]["throughput"] == pytest.approx(5 / 24)

    def test_sjf_sample_dataset(self):
        result = run_sjf(SAMPLE_WORKLOAD)
        by_pid = {m["pid"]: m for m in result["process_metrics"]}

        # Execution order: P1 (0-5), P4 (5-7), P2 (7-10), P5 (10-16), P3 (16-24)
        assert by_pid["P1"]["completion_time"] == 5
        assert by_pid["P4"]["completion_time"] == 7
        assert by_pid["P2"]["completion_time"] == 10
        assert by_pid["P5"]["completion_time"] == 16
        assert by_pid["P3"]["completion_time"] == 24

        assert result["summary"]["avg_waiting_time"] == pytest.approx(5.6)
        assert result["summary"]["avg_turnaround_time"] == pytest.approx(10.4)
        assert result["summary"]["avg_response_time"] == pytest.approx(5.6)
        assert result["summary"]["throughput"] == pytest.approx(5 / 24)

    def test_sjf_tie_breaking(self):
        workload = [
            {"pid": "P3", "arrival_time": 0, "burst_time": 4},
            {"pid": "P1", "arrival_time": 0, "burst_time": 4},
            {"pid": "P2", "arrival_time": 1, "burst_time": 4},
        ]
        result = run_sjf(workload)
        order = [seg["pid"] for seg in result["gantt_chart"]]
        # Same burst (4): P1 and P3 arrive at 0 (P1 < P3 by pid), then P2 arrives at 1
        assert order == ["P1", "P3", "P2"]

    def test_round_robin_q2_sample_dataset(self):
        result = run_round_robin(SAMPLE_WORKLOAD, time_quantum=2)
        by_pid = {m["pid"]: m for m in result["process_metrics"]}

        assert by_pid["P4"]["completion_time"] == 10
        assert by_pid["P2"]["completion_time"] == 13
        assert by_pid["P1"]["completion_time"] == 16
        assert by_pid["P5"]["completion_time"] == 22
        assert by_pid["P3"]["completion_time"] == 24

        assert result["summary"]["avg_waiting_time"] == pytest.approx(10.2)
        assert result["summary"]["avg_turnaround_time"] == pytest.approx(15.0)
        assert result["summary"]["avg_response_time"] == pytest.approx(2.8)
        assert result["summary"]["throughput"] == pytest.approx(5 / 24)

    def test_round_robin_quanta_comparison(self):
        r2 = run_round_robin(SAMPLE_WORKLOAD, time_quantum=2)
        r3 = run_round_robin(SAMPLE_WORKLOAD, time_quantum=3)
        r4 = run_round_robin(SAMPLE_WORKLOAD, time_quantum=4)

        assert_schedule_invariants(SAMPLE_WORKLOAD, r2)
        assert_schedule_invariants(SAMPLE_WORKLOAD, r3)
        assert_schedule_invariants(SAMPLE_WORKLOAD, r4)
        # Larger quantum should reduce or equal context switches
        assert r2["summary"]["context_switches"] >= r3["summary"]["context_switches"]
        assert r3["summary"]["context_switches"] >= r4["summary"]["context_switches"]

    def test_round_robin_invalid_quantum(self):
        with pytest.raises(ValueError):
            run_round_robin(SAMPLE_WORKLOAD, time_quantum=0)
        with pytest.raises(ValueError):
            run_round_robin(SAMPLE_WORKLOAD, time_quantum=-2)
