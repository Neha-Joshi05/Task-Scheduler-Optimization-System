# 🗓️ Task Scheduler Optimization System

> **A DSA-based Task Scheduler that implements 7 scheduling algorithms — FCFS, SJF, Priority Scheduling, EDF, Round Robin, Greedy Max Profit and LLF — with a stunning real-time Streamlit dashboard!**

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![DSA](https://img.shields.io/badge/DSA-Scheduling%20Algorithms-orange)
![Algorithms](https://img.shields.io/badge/Algorithms-7-green)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-purple)

---

## 📌 Project Overview

A complete **Task Scheduler Optimization System** that includes:
- ⚡ **FCFS** — First Come First Served
- 📦 **SJF** — Shortest Job First
- 🔴 **Priority Scheduling** — Min Heap based
- ⏰ **EDF** — Earliest Deadline First
- 🔄 **Round Robin** — Preemptive time quantum
- 💰 **Greedy Max Profit** — Job scheduling
- 🎯 **LLF** — Least Laxity First
- 📅 **Gantt Chart** — Visual execution timeline
- 📊 **Algorithm Battle** — Head-to-head comparison
- 🔬 **What-If Simulator** — Parameter simulation
- 📈 **Analytics** — Bottleneck & resource analysis

**Industry relevance:** Used by Operating Systems (Linux,
Windows), Cloud Schedulers (AWS, Google Cloud), Project
Management (Jira, Asana), and CPU Process Schedulers.

---

## 🗂️ Folder Structure

```
Task-Scheduler-Optimization/
├── src/
│   ├── task.py           # Task data model
│   ├── generator.py      # Synthetic task generation
│   ├── algorithms.py     # All 7 scheduling algorithms
│   ├── scheduler.py      # Main scheduling engine
│   ├── analyzer.py       # Performance analyzer
│   └── reporter.py       # Report generation
├── data/                 # Input data files
├── outputs/
│   ├── schedule.csv      # Generated schedule
│   ├── metrics.csv       # Algorithm metrics
│   └── report.txt        # Text report
├── reports/              # Archived reports
├── dashboard.py          # Streamlit dashboard
├── main.py               # CLI interface
├── requirements.txt
└── README.md
```

---

## ⚙️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11 |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Data | Pandas, NumPy |
| Charts | Matplotlib, Seaborn |
| Algorithms | Custom DSA Implementation |

---

## 🧠 Algorithms Implemented

### 1. ⚡ FCFS — First Come First Served
```
Time Complexity  : O(N log N)
Space Complexity : O(N)
Type             : Non-preemptive
Best For         : Simple queue-based systems
```
**How it works:**
- Tasks sorted by arrival time
- Executed in order of arrival
- Simple but may cause convoy effect
- No starvation — every task runs

### 2. 📦 SJF — Shortest Job First
```
Time Complexity  : O(N²) or O(N log N) with heap
Space Complexity : O(N)
Type             : Non-preemptive
Best For         : Minimizing average waiting time
```
**How it works:**
- Always picks task with shortest duration
- Optimal for minimizing average wait time
- May cause starvation for long tasks
- Better throughput than FCFS

### 3. 🔴 Priority Scheduling (Min Heap)
```
Time Complexity  : O(N log N)
Space Complexity : O(N)
Type             : Non-preemptive
Data Structure   : Min Heap / Priority Queue
Best For         : Priority-based systems
```
**How it works:**
- Uses Min Heap (priority queue)
- Lower priority number = higher priority
- Greedy selection of highest priority task
- May cause starvation for low priority tasks

### 4. ⏰ EDF — Earliest Deadline First
```
Time Complexity  : O(N log N)
Space Complexity : O(N)
Type             : Non-preemptive
Best For         : Real-time systems, minimizing missed deadlines
```
**How it works:**
- Always schedules task with nearest deadline
- Optimal for minimizing deadline violations
- Used in real-time operating systems
- Theoretically optimal for feasible task sets

### 5. 🔄 Round Robin
```
Time Complexity  : O(N × total_time/quantum)
Space Complexity : O(N)
Type             : Preemptive
Best For         : Time-sharing systems, fairness
```
**How it works:**
- Each task gets equal time slice (quantum)
- Preempts running task after quantum expires
- Fair CPU allocation among all tasks
- Used in OS process scheduling

### 6. 💰 Greedy Max Profit
```
Time Complexity  : O(N²)
Space Complexity : O(N)
Type             : Greedy
Best For         : Maximizing total profit/value
```
**How it works:**
- Sort tasks by profit (descending)
- Greedily assign each task to latest available slot
- Guarantees maximum total profit
- Classic DSA job scheduling problem

### 7. 🎯 LLF — Least Laxity First
```
Time Complexity  : O(N²)
Space Complexity : O(N)
Type             : Dynamic Priority
Best For         : Tight deadline scenarios
```
**Laxity Formula:**
```
Laxity = deadline - current_time - remaining_duration
```
**How it works:**
- Dynamically calculates laxity for each task
- Task with least slack gets highest priority
- Adapts to changing time constraints
- More sophisticated than EDF

---

## 📊 Performance Metrics

| Metric | Description |
|--------|-------------|
| Completion Rate | % of tasks completed before deadline |
| Total Profit | Sum of profit from completed tasks |
| Avg Waiting Time | Average time tasks wait before execution |
| Avg Turnaround | Average time from arrival to completion |
| Makespan | Total time to complete all tasks |
| Score | Composite performance score |

---

## 🔄 System Workflow

```
Task Input
(name, priority, deadline, duration, profit)
         │
         ▼
Task Validation & Preprocessing
         │
         ▼
Scheduling Algorithms (7)
┌────────┬────────┬────────┐
│  FCFS  │  SJF   │Priority│
├────────┼────────┼────────┤
│  EDF   │   RR   │ Greedy │
└────────┴────────┴────────┘
              │LLF│
              └───┘
         │
         ▼
Performance Metrics Calculation
         │
    ┌────┴────┐
    ▼         ▼
Gantt Chart  Analytics
Dashboard    Reports
```

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/Neha-Joshi05/Task-Scheduler-Optimization-System.git
cd Task-Scheduler-Optimization
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run CLI version
```bash
python main.py
```

### 5. Run dashboard
```bash
python -m streamlit run dashboard.py
```

### 6. Open the app
```
http://localhost:8501
```

---

## 📊 Dashboard Pages

| Page | Features |
|------|---------|
| 🏠 Overview | Algorithm cards, score comparison bar chart |
| 📋 Task Manager | Filter, sort, scatter plot, department charts |
| ⚡ Algorithm Battle | Head-to-head, radar chart, metrics table |
| 📅 Gantt Chart | Visual timeline with deadline markers |
| 📊 Analytics | Department, resource, bottleneck analysis |
| 🔬 What-If Simulator | Change params, compare results live |

---

## 💡 DSA Concepts Used

```
Data Structures
├── Min Heap (Priority Queue)  → Priority & EDF scheduling
├── Queue (FIFO)               → FCFS & Round Robin
├── Array / List               → Task storage
└── Hash Map                   → Task tracking

Algorithms
├── Greedy Algorithm           → Greedy Max Profit
├── Sorting (QuickSort/Merge)  → Task ordering
├── Dynamic Priority           → LLF scheduling
└── Time-slice Preemption      → Round Robin

Algorithm Analysis
├── Time Complexity Analysis
├── Space Complexity Analysis
├── Best/Worst/Average Case
└── Comparative Analysis
```

---

## 🏢 Real-World Applications

| Domain | Use Case |
|--------|---------|
| Operating Systems | CPU process scheduling |
| Cloud Computing | AWS Lambda, Google Cloud Tasks |
| Project Management | Jira sprint planning |
| Manufacturing | Job shop scheduling |
| Healthcare | Patient appointment scheduling |
| Logistics | Delivery route optimization |
| Databases | Query execution planning |

---

## 📈 Sample Output

```
📊 SCHEDULING RESULTS SUMMARY

Algorithm              Done   Missed    Profit   Score
─────────────────────────────────────────────────────
EDF                    18/20       2  ₹1423.5   78.4 🏆
Priority               17/20       3  ₹1380.2   75.1
Greedy (Max Profit)    15/20       5  ₹1456.8   74.3
SJF                    16/20       4  ₹1312.4   72.1
LLF                    17/20       3  ₹1398.1   74.8
Round Robin            14/20       6  ₹1198.3   68.2
FCFS                   13/20       7  ₹1089.5   62.4

🏆 Best Algorithm: EDF
```

---

## 🎓 Learning Outcomes

- Implementing scheduling algorithms from scratch
- Min Heap / Priority Queue with Python heapq
- Greedy algorithm for job scheduling
- Preemptive vs non-preemptive scheduling
- Performance metrics calculation
- Gantt chart visualization
- Comparative algorithm analysis
- Interactive dashboard with Streamlit

---

## 🏷️ Topics

`python` `dsa` `scheduling-algorithms` `priority-queue`
`heap` `greedy` `round-robin` `edf` `fcfs` `sjf`
`streamlit` `plotly` `gantt-chart` `operating-systems`
`task-scheduling` `optimization`

---

## 👤 Author

**NEHA JOSHI**

- GitHub: https://github.com/Neha-Joshi05/Task-Scheduler-Optimization-System.git

- LinkedIn: https://www.linkedin.com/in/neha-joshi-0851a2322?utm_source=share_via&utm_content=profile&utm_medium=member_android

---

