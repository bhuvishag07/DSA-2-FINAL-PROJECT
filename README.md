# DSA-II Case Study No. 85: Fair CPU Process Scheduler Simulation

![Python](https://img.shields.io/badge/Python-3.15-blue.svg)
![Subject](https://img.shields.io/badge/Subject-DSA--II-brightgreen.svg)
![Tests](https://img.shields.io/badge/Pytest-46%20Passed-success.svg)
![License](https://img.shields.io/badge/Academic-Case%20Study%2085-orange.svg)

---

## 1. Project Title and Introduction

**Fair CPU Process Scheduler Simulation** is an algorithmic investigation developed for **Data Structures and Algorithms II (DSA-II)**. It models, compares, and empirically benchmarks three classical CPU scheduling algorithms—**First Come First Served (FCFS)**, **Shortest Job First (SJF – Non-preemptive)**, and **Round Robin (RR – Preemptive)**—using appropriate core data structures (`collections.deque` and `heapq`), reproducible workloads, automated invariant testing, and visual performance analysis.

## 2. Student Information

| Field | Details |
| :--- | :--- |
| **Student Name** | Bhuvisha Gohil |
| **Roll No** | 150096725190 |
| **University** | ITM Skills University |
| **Degree** | B.Tech Computer Science and Engineering |
| **Year** | Second Year |
| **Cohort** | Demis Hassabis |
| **Subject** | Data Structures and Algorithms II |
| **Case Study Number** | 85 |
| **Case Study Title** | Fair CPU Process Scheduler Simulation |

## 3. Case Study Problem Statement

An operating system must schedule ready processes onto a single CPU core fairly and efficiently. Given a workload of processes—each defined by a Process ID (`pid`), Arrival Time, and CPU Burst Time—design and evaluate a simulation framework that:
1. Executes identical workloads under **FCFS**, **SJF (Non-preemptive)**, and **Round Robin** ($Q \in \{2, 3, 4\}$).
2. Handles CPU idle periods, simultaneous arrivals, tie-breaking, and mid-execution arrivals accurately.
3. Computes per-process and aggregate scheduling metrics alongside dynamic Gantt charts.
4. Benchmarks runtime and scheduling quality across workloads scaling from 10 to 5,000 processes.

## 4. Objectives

- Implement clean, independent, modular Python implementations of FCFS, SJF, and Round Robin.
- Select optimal DSA-II data structures (FIFO Queue and Binary Min-Heap) and justify their asymptotic complexity.
- Build an interactive terminal application suitable for live academic viva demonstration.
- Verify correctness through automated unit and mathematical invariant tests before benchmarking.
- Generate reproducible empirical data and publication-ready Matplotlib comparison graphs.

## 5. Learning Outcomes

- Practical mastery of **FIFO Queues (`collections.deque`)** and **Min-Heaps (`heapq`)** in event-driven simulation.
- Understanding the trade-offs between throughput/turnaround minimization (**SJF**) and interactive responsiveness/fairness (**Round Robin**).
- Experience isolating pure algorithmic runtime from I/O and plotting overhead during empirical benchmarking.

## 6. Technologies Used

- **Python 3.15** (Standard Library: `collections.deque`, `heapq`, `time`, `random`, `csv`)
- **Pandas** (`>=2.1.0`) – Tabular terminal formatting and CSV dataset/results management
- **Matplotlib** (`>=3.8.0`) – Line-chart performance visualizations
- **NumPy** (`>=1.26.0`) – Numerical utilities
- **Pytest** (`>=8.0.0`) – Automated test runner (46 test cases)
- **Visual Studio Code (VS Code)** – Development and integrated terminal execution

## 7. Data Structures Used

| Algorithm | Data Structure | Python Module | Purpose & Justification |
| :--- | :--- | :--- | :--- |
| **FCFS** | FIFO Queue | `collections.deque` | Enforces strict arrival-order execution with $O(1)$ `append` and `popleft` operations. |
| **SJF (Non-preemptive)** | Binary Min-Heap | `heapq` | Dynamically retrieves the shortest available burst-time job in $O(\log n)$ without re-sorting on every dispatch. |
| **Round Robin** | FIFO Ready Queue | `collections.deque` | Rotates unfinished processes cyclically in $O(1)$ per preemption while preserving arrival order. |

## 8. Algorithm Explanations

### A. First Come First Served (FCFS)
Processes are sorted chronologically by arrival time (preserving input order for ties) and pushed into a FIFO queue. Each process runs non-preemptively to completion. If the CPU is free before the next arrival, an `IDLE` segment is recorded and the clock advances.

### B. Shortest Job First (SJF – Non-Preemptive)
Processes are streamed in arrival order. Whenever the CPU is ready, all processes with `arrival_time <= current_time` are pushed onto a Min-Heap keyed by `(burst_time, arrival_time, pid)`. The heap pops the minimum-burst job and runs it to completion, resolving equal bursts by arrival time and process ID.

### C. Round Robin (RR – Preemptive)
Each dispatched process from the front of the FIFO ready queue runs for at most `time_quantum` ($Q$) units. Any processes arriving during `[start_time, end_time]` are enqueued *before* a preempted process is re-inserted at the tail of the ready queue, preventing newly arrived jobs from being starved behind the preempted job.

## 9. Mathematical Formulas

For each process $i$:
- **Turnaround Time:** $\text{TAT}_i = \text{Completion Time}_i - \text{Arrival Time}_i$
- **Waiting Time:** $\text{WT}_i = \text{TAT}_i - \text{Burst Time}_i$
- **Response Time:** $\text{RT}_i = \text{First Start Time}_i - \text{Arrival Time}_i$

Overall system metrics for $n$ completed processes:
- **Average Waiting / Turnaround / Response Time:** Arithmetic mean across all $n$ processes.
- **Throughput:** $\text{Throughput} = \frac{n}{\text{Total Elapsed Simulation Time}}$

## 10. Project Architecture and Folder Structure

```text
DSA_CASE_STUDY_85/
├── algorithms/
│   ├── __init__.py
│   ├── fcfs.py
│   ├── sjf.py
│   └── round_robin.py
├── benchmarks/
│   ├── benchmark.py
│   └── results.csv
├── datasets/
│   ├── sample_data.csv
│   └── benchmark_data.csv
├── graphs/
│   ├── runtime_comparison.png
│   ├── waiting_time_comparison.png
│   └── turnaround_comparison.png
├── screenshots/
│   ├── 01_welcome_menu.png
│   ├── 02_fcfs_execution.png
│   ├── 03_sjf_execution.png
│   ├── 04_round_robin_execution.png
│   ├── 05_algorithm_comparison.png
│   ├── 06_benchmark_results.png
│   └── 07_automated_tests.png
├── tests/
│   └── test_scheduler.py
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

## 11. Installation Instructions

```bash
git clone https://github.com/bhuvishag07/DSA-2-FINAL-PROJECT.git
cd DSA-2-FINAL-PROJECT
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 12. How to Execute the Application

- **Interactive CLI Simulator (VS Code Integrated Terminal):**
  ```bash
  python3 main.py
  ```
- **Automated Correctness Tests:**
  ```bash
  pytest -v tests/test_scheduler.py
  ```
- **Reproducible Benchmarks & Graph Generation:**
  ```bash
  python3 benchmarks/benchmark.py
  ```

## 13. Terminal Demonstration Screenshots

### 13.1 Welcome Screen and Main Menu
![Welcome Screen and Main Menu](screenshots/01_welcome_menu.png)

### 13.2 FCFS Execution
![FCFS Execution](screenshots/02_fcfs_execution.png)

### 13.3 SJF Execution (Min-Heap Selection Logic)
![SJF Execution](screenshots/03_sjf_execution.png)

### 13.4 Round Robin Execution (Time Quantum = 2)
![Round Robin Execution](screenshots/04_round_robin_execution.png)

### 13.5 Side-by-Side Algorithm Comparison
![Algorithm Comparison](screenshots/05_algorithm_comparison.png)

### 13.6 Performance Benchmark Execution
![Benchmark Results](screenshots/06_benchmark_results.png)

### 13.7 Automated Test Suite Results
![Automated Test Results](screenshots/07_automated_tests.png)

## 14. Sample Input Dataset

Stored in [`datasets/sample_data.csv`](datasets/sample_data.csv):

| PID | Arrival Time | Burst Time |
| :--- | :---: | :---: |
| P1 | 0 | 5 |
| P2 | 1 | 3 |
| P3 | 2 | 8 |
| P4 | 3 | 2 |
| P5 | 4 | 6 |

## 15. Algorithm Output and Gantt Charts

Computed dynamically on `sample_data.csv`:

| Algorithm | Avg Waiting Time | Avg Turnaround Time | Avg Response Time | Throughput | Context Switches |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **FCFS** | 7.40 | 12.20 | 7.40 | 0.2083 | 5 |
| **SJF** | 5.60 | 10.40 | 5.60 | 0.2083 | 5 |
| **Round Robin (Q=2)** | 10.20 | 15.00 | 2.80 | 0.2083 | 13 |
| **Round Robin (Q=3)** | 8.40 | 13.20 | 4.20 | 0.2083 | 9 |
| **Round Robin (Q=4)** | 10.00 | 14.80 | 5.00 | 0.2083 | 8 |

- **FCFS:** `0 | P1 | 5 | P2 | 8 | P3 | 16 | P4 | 18 | P5 | 24`
- **SJF:** `0 | P1 | 5 | P4 | 7 | P2 | 10 | P5 | 16 | P3 | 24`
- **Round Robin (Q=2):** `0 | P1 | 2 | P2 | 4 | P3 | 6 | P1 | 8 | P4 | 10 | P5 | 12 | P2 | 13 | P3 | 15 | P1 | 16 | P5 | 18 | P3 | 20 | P5 | 22 | P3 | 24`
- **Round Robin (Q=3):** `0 | P1 | 3 | P2 | 6 | P3 | 9 | P4 | 11 | P1 | 13 | P5 | 16 | P3 | 19 | P5 | 22 | P3 | 24`
- **Round Robin (Q=4):** `0 | P1 | 4 | P2 | 7 | P3 | 11 | P4 | 13 | P5 | 17 | P1 | 18 | P3 | 22 | P5 | 24`

## 16. Correctness Validation

All **46 automated tests** in [`tests/test_scheduler.py`](tests/test_scheduler.py) pass (`46 passed in 0.03s`). Tests verify:
- Edge cases: empty input, single process, identical arrival times, identical burst times, CPU idle gaps, 1-unit bursts, 1000-unit bursts, and invalid time quanta ($Q \le 0$).
- Universal invariants: every process completes once, no execution before arrival, total CPU busy time equals total burst time, non-negative metrics, and exact formula consistency.
- Exact match against hand-calculated expected completion, waiting, turnaround, and response times for `sample_data.csv`.

## 17. Complexity Analysis

Let $n$ be the number of processes, $T = \sum_{i=1}^{n} \text{Burst}_i$ be the total CPU burst time, and $Q$ be the Round Robin time quantum.

| Algorithm | Time Complexity | Auxiliary Space | Implementation Effort | Scalability | Fairness |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **FCFS** | $O(n \log n)$ sort + $O(n)$ queue | $O(n)$ | Low | High | Low (convoy effect) |
| **SJF (Non-preemptive)** | $O(n \log n)$ sort + $O(n \log n)$ heap | $O(n)$ | Moderate | High | Poor for long jobs (starvation risk) |
| **Round Robin** | $O(n \log n)$ sort + $O(n + \lceil T / Q \rceil)$ | $O(n)$ queue / $O(n + \lceil T / Q \rceil)$ Gantt | Moderate | Moderate (depends on $Q$) | High (bounded response time) |

## 18. Benchmark Methodology

- **Workload Sizes:** `10, 50, 100, 500, 1000, 5000` processes.
- **Reproducibility:** Fixed random seed (`RANDOM_SEED = 42`), inter-arrival increments in $[0, 4]$, burst times in $[1, 20]$.
- **Measurement Isolation:** Each configuration is verified for correctness first, then timed over `REPEATS = 5` runs using `time.perf_counter()`, strictly excluding CSV I/O and graph plotting from timing.

## 19. Actual Benchmark Results

Full results are recorded in [`benchmarks/results.csv`](benchmarks/results.csv). Selected measured values:

| Size | Algorithm | Avg Runtime (ms) | Avg Waiting Time | Avg Turnaround Time | Avg Response Time | Context Switches | DS Ops |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | FCFS | 0.0520 | 414.46 | 424.74 | 414.46 | 100 | 200 |
| 100 | SJF | 0.0635 | 280.03 | 290.31 | 280.03 | 100 | 200 |
| 100 | RR (Q=2) | 0.2102 | 577.71 | 587.99 | 86.71 | 539 | 1,078 |
| 100 | RR (Q=3) | 0.1501 | 568.96 | 579.24 | 127.45 | 376 | 752 |
| 100 | RR (Q=4) | 0.1256 | 563.20 | 573.48 | 164.26 | 295 | 590 |
| 1,000 | FCFS | 3.2456 | 4,076.03 | 4,086.28 | 4,076.03 | 1,000 | 2,000 |
| 1,000 | SJF | 0.7450 | 2,594.78 | 2,605.03 | 2,594.78 | 1,000 | 2,000 |
| 1,000 | RR (Q=2) | 2.4949 | 5,453.29 | 5,463.54 | 852.31 | 5,378 | 10,756 |
| 1,000 | RR (Q=3) | 1.8870 | 5,390.24 | 5,400.49 | 1,232.75 | 3,767 | 7,534 |
| 1,000 | RR (Q=4) | 1.5423 | 5,333.49 | 5,343.74 | 1,577.68 | 2,933 | 5,866 |
| 5,000 | FCFS | 6.0321 | 21,447.32 | 21,457.95 | 21,447.32 | 5,000 | 10,000 |
| 5,000 | SJF | 4.2476 | 13,876.13 | 13,886.76 | 13,876.13 | 5,000 | 10,000 |
| 5,000 | RR (Q=2) | 18.1070 | 29,167.90 | 29,178.54 | 4,318.29 | 27,802 | 55,604 |
| 5,000 | RR (Q=3) | 14.4752 | 28,990.05 | 29,000.69 | 6,262.28 | 19,496 | 38,992 |
| 5,000 | RR (Q=4) | 8.5078 | 28,594.64 | 28,605.27 | 8,067.33 | 15,133 | 30,266 |

## 20. Performance Graphs

### Runtime Comparison
![Runtime Comparison](graphs/runtime_comparison.png)

### Average Waiting Time Comparison
![Average Waiting Time Comparison](graphs/waiting_time_comparison.png)

### Average Turnaround Time Comparison
![Average Turnaround Time Comparison](graphs/turnaround_comparison.png)

## 21. Comparative Analysis

- **Waiting & Turnaround Minimization:** SJF consistently achieves the lowest average waiting and turnaround times across all workload sizes (e.g., `13,876.13` vs FCFS `21,447.32` at $n=5,000$, a **35.3% reduction**).
- **Responsiveness:** Round Robin ($Q=2$) reduces average response time to `4,318.29` at $n=5,000$ compared to `13,876.13` (SJF) and `21,447.32` (FCFS)—an **80% reduction** over FCFS.
- **Quantum Sensitivity:** Increasing $Q$ from `2` to `4` cuts context switches from `27,802` to `15,133` and simulation runtime from `18.11 ms` to `8.51 ms` at $n=5,000$, while trading off higher response time (`4,318.29` -> `8,067.33`).
- **Theory vs. Measured Runtime:** Python interpreter overhead, garbage collection pauses (seen as occasional max-runtime spikes in `FCFS` at $n=1000$ and `RR`), and Timsort's $O(n)$ best-case on pre-sorted arrivals explain minor deviations from idealized asymptotic curves.

## 22. Advantages and Disadvantages of Each Algorithm

| Algorithm | Advantages | Disadvantages |
| :--- | :--- | :--- |
| **FCFS** | Simple FIFO queue; zero starvation; minimal context switches. | Convoy effect stalls short jobs behind long ones; high average waiting time. |
| **SJF (Non-preemptive)** | Provably optimal average waiting time for non-preemptive scheduling. | Starvation of long processes; requires knowing burst times in advance. |
| **Round Robin** | Fair CPU sharing; bounded and low response time; no starvation. | Higher average waiting/turnaround time and more context switches for small $Q$. |

## 23. Real-World Applications

- **FCFS:** Print spoolers, batch job queues, and simple embedded task loops.
- **SJF:** Batch compute clusters and database query schedulers where job durations are estimated.
- **Round Robin:** Interactive desktop/mobile OS time-sharing, web server request workers, and network packet scheduling.

## 24. Assumptions and Limitations

- Context-switch latency is modeled as zero in waiting/turnaround formulas (though switch counts are measured).
- Single-core CPU execution model without I/O blocking or dynamic priority aging.
- SJF assumes exact CPU burst times are known upon arrival.

## 25. Final Recommendation

- **Batch / Throughput-Oriented Workloads:** Use **SJF** when burst estimates are available, as it reduced average waiting time by **~35%** over FCFS in our $n=5,000$ benchmark.
- **Interactive / Multi-User Systems:** Use **Round Robin** with a balanced quantum ($Q=3$ or $Q=4$), which cuts response latency by **62%–71%** relative to FCFS/SJF without the excessive context-switch overhead of $Q=2$.

## 26. Conclusion

This case study demonstrates how data structure choice directly governs scheduler efficiency and fairness: a **FIFO queue** enables lightweight **FCFS** and fair **Round Robin** time-slicing, while a **Min-Heap** enables $O(\log n)$ **SJF** selection that minimizes waiting time. All algorithms passed 46 automated correctness tests and reproducible benchmarks up to 5,000 processes.

## 27. Author Information and GitHub Repository

- **Author:** Bhuvisha Gohil (Roll No: 150096725190) — ITM Skills University, B.Tech CSE (Second Year, Cohort: Demis Hassabis)
- **GitHub Repository:** [https://github.com/bhuvishag07/DSA-2-FINAL-PROJECT](https://github.com/bhuvishag07/DSA-2-FINAL-PROJECT)
