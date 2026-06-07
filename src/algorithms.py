"""
algorithms.py
All scheduling algorithms implementation:
1. FCFS  - First Come First Served
2. SJF   - Shortest Job First
3. Priority Scheduling
4. EDF   - Earliest Deadline First
5. Round Robin
6. Job Scheduling (Greedy + Max Profit)
7. Rate Monotonic
"""

import heapq
import copy
import traceback
from src.task import Task



# ─────────────────────────────────────────────────────
# 1. FCFS — First Come First Served
# ─────────────────────────────────────────────────────
def fcfs(tasks):
    """
    First Come First Served Scheduling.
    Tasks executed in order of arrival time.

    Time Complexity : O(N log N) for sorting
    Space Complexity: O(N)
    Type            : Non-preemptive
    """
    tasks = copy.deepcopy(tasks)
    tasks.sort(key=lambda t: (t.arrival, t.id))

    current_time = 0
    scheduled    = []

    for task in tasks:
        start = max(current_time, task.arrival)
        end   = start + task.duration

        task.start_time = start
        task.end_time   = end
        task.status     = (
            "completed" if end <= task.deadline
            else "missed"
        )
        current_time = end
        scheduled.append(task)

    return scheduled


# ─────────────────────────────────────────────────────
# 2. SJF — Shortest Job First
# ─────────────────────────────────────────────────────
def sjf(tasks):
    """
    Shortest Job First Scheduling.
    Always picks task with shortest duration.

    Time Complexity : O(N^2) or O(N log N) with heap
    Space Complexity: O(N)
    Type            : Non-preemptive
    """
    tasks        = copy.deepcopy(tasks)
    current_time = 0
    scheduled    = []
    remaining    = list(tasks)

    while remaining:
        # Get tasks available at current time
        available = [
            t for t in remaining
            if t.arrival <= current_time
        ]

        if not available:
            current_time += 1
            continue

        # Pick shortest duration
        task = min(available, key=lambda t: t.duration)
        remaining.remove(task)

        start = current_time
        end   = start + task.duration

        task.start_time = start
        task.end_time   = end
        task.status     = (
            "completed" if end <= task.deadline
            else "missed"
        )
        current_time = end
        scheduled.append(task)

    return scheduled


# ─────────────────────────────────────────────────────
# 3. Priority Scheduling (Min Heap)
# ─────────────────────────────────────────────────────
def priority_scheduling(tasks):
    """
    Priority-based Scheduling using Min Heap.
    Lower priority number = higher priority.

    Time Complexity : O(N log N)
    Space Complexity: O(N)
    Type            : Non-preemptive
    Uses            : Min Heap / Priority Queue
    """
    tasks        = copy.deepcopy(tasks)
    current_time = 0
    scheduled    = []
    heap         = []
    remaining    = sorted(tasks, key=lambda t: t.arrival)
    idx          = 0

    while idx < len(remaining) or heap:
        # Push all arrived tasks to heap
        while (idx < len(remaining) and
               remaining[idx].arrival <= current_time):
            t = remaining[idx]
            heapq.heappush(heap, (t.priority, t.id, t))
            idx += 1

        if not heap:
            # Jump to next arrival time
            if idx < len(remaining):
                current_time = remaining[idx].arrival
            continue

        _, _, task = heapq.heappop(heap)

        start = current_time
        end   = start + task.duration

        task.start_time = start
        task.end_time   = end
        task.status     = (
            "completed" if end <= task.deadline
            else "missed"
        )
        current_time = end
        scheduled.append(task)

    return scheduled

# ─────────────────────────────────────────────────────
# 4. EDF — Earliest Deadline First
# ─────────────────────────────────────────────────────
def edf(tasks):
    """
    Earliest Deadline First Scheduling.
    Always schedules task with nearest deadline.
    Optimal for minimizing missed deadlines.

    Time Complexity : O(N log N)
    Space Complexity: O(N)
    Type            : Non-preemptive
    """
    tasks        = copy.deepcopy(tasks)
    current_time = 0
    scheduled    = []
    heap         = []
    remaining    = sorted(tasks, key=lambda t: t.arrival)
    idx          = 0

    while idx < len(remaining) or heap:
        # Push all arrived tasks to heap
        while (idx < len(remaining) and
               remaining[idx].arrival <= current_time):
            t = remaining[idx]
            heapq.heappush(heap, (t.deadline, t.id, t))
            idx += 1

        if not heap:
            # Jump time to next task arrival
            if idx < len(remaining):
                current_time = remaining[idx].arrival
            continue

        _, _, task = heapq.heappop(heap)

        start = current_time
        end   = start + task.duration

        task.start_time = start
        task.end_time   = end
        task.status     = (
            "completed" if end <= task.deadline
            else "missed"
        )
        current_time = end
        scheduled.append(task)

    return scheduled

# ─────────────────────────────────────────────────────
# 5. Round Robin
# ─────────────────────────────────────────────────────
def round_robin(tasks, quantum=3):
    """
    Round Robin Scheduling with time quantum.
    Each task gets equal time slice (quantum).
    Used in OS process scheduling.

    Time Complexity : O(N * total_time/quantum)
    Space Complexity: O(N)
    Type            : Preemptive
    """
    tasks        = copy.deepcopy(tasks)
    current_time = 0
    scheduled    = []
    queue        = []
    remaining    = sorted(tasks, key=lambda t: t.arrival)
    idx          = 0

    # Track remaining duration for each task
    rem_duration = {t.id: t.duration for t in tasks}
    task_map     = {t.id: t for t in tasks}
    start_times  = {}

    # Add first batch
    while (idx < len(remaining) and
           remaining[idx].arrival <= current_time):
        queue.append(remaining[idx])
        idx += 1

    visited = set()

    while queue or idx < len(remaining):
        if not queue:
            current_time = remaining[idx].arrival
            queue.append(remaining[idx])
            idx += 1

        task = queue.pop(0)

        if task.id not in start_times:
            start_times[task.id] = current_time

        exec_time    = min(quantum, rem_duration[task.id])
        current_time += exec_time
        rem_duration[task.id] -= exec_time

        # Add newly arrived tasks
        while (idx < len(remaining) and
               remaining[idx].arrival <= current_time):
            queue.append(remaining[idx])
            idx += 1

        if rem_duration[task.id] > 0:
            queue.append(task)
        else:
            t = task_map[task.id]
            t.start_time = start_times[task.id]
            t.end_time   = current_time
            t.status     = (
                "completed"
                if current_time <= t.deadline
                else "missed"
            )
            if task.id not in visited:
                scheduled.append(t)
                visited.add(task.id)

    return scheduled


# ─────────────────────────────────────────────────────
# 6. Job Scheduling — Greedy Max Profit
# ─────────────────────────────────────────────────────
def job_scheduling_greedy(tasks):
    """
    Greedy Job Scheduling to Maximize Profit.
    Selects tasks with highest profit that fit deadlines.
    Classic DSA problem — O(N^2) solution.

    Time Complexity : O(N^2)
    Space Complexity: O(N)
    Type            : Greedy
    """
    tasks = copy.deepcopy(tasks)

    # Sort by profit descending
    tasks.sort(key=lambda t: t.profit, reverse=True)

    max_deadline = max(t.deadline for t in tasks)
    slots        = [None] * (max_deadline + 1)
    scheduled    = []
    total_profit = 0

    for task in tasks:
        # Find latest available slot before deadline
        for slot in range(
            min(task.deadline, max_deadline), 0, -1
        ):
            if slots[slot] is None:
                slots[slot]     = task
                task.start_time = slot - task.duration
                task.end_time   = slot
                task.status     = "completed"
                scheduled.append(task)
                total_profit   += task.profit
                break
        else:
            task.status = "missed"

    # Sort by start time for display
    scheduled.sort(
        key=lambda t: t.start_time
        if t.start_time is not None else 0
    )

    return scheduled


# ─────────────────────────────────────────────────────
# 7. Least Laxity First (LLF)
# ─────────────────────────────────────────────────────
def llf(tasks):
    """
    Least Laxity First Scheduling.
    Laxity = deadline - current_time - remaining_duration
    Task with least slack gets highest priority.

    Time Complexity : O(N^2)
    Space Complexity: O(N)
    Type            : Dynamic Priority
    """
    tasks        = copy.deepcopy(tasks)
    current_time = 0
    scheduled    = []
    remaining    = list(tasks)
    rem_dur      = {t.id: t.duration for t in tasks}

    while remaining:
        available = [
            t for t in remaining
            if t.arrival <= current_time
        ]

        if not available:
            current_time += 1
            continue

        # Calculate laxity for each available task
        def laxity(t):
            return (t.deadline - current_time -
                    rem_dur[t.id])

        task = min(available, key=laxity)
        remaining.remove(task)

        start = current_time
        end   = start + task.duration

        task.start_time = start
        task.end_time   = end
        task.status     = (
            "completed" if end <= task.deadline
            else "missed"
        )
        current_time = end
        scheduled.append(task)

    return scheduled


# ─────────────────────────────────────────────────────
# Utility: Run all algorithms
# ─────────────────────────────────────────────────────
ALGORITHMS = {
    "FCFS":              fcfs,
    "SJF":               sjf,
    "Priority":          priority_scheduling,
    "EDF":               edf,
    "Round Robin":       lambda t: round_robin(t, quantum=3),
    "Greedy (Max Profit)": job_scheduling_greedy,
    "LLF":               llf,
}


def run_all(tasks):
    """Run all algorithms on given tasks."""
    results = {}
    for name, algo in ALGORITHMS.items():
        try:
            scheduled = algo(tasks)
            results[name] = scheduled
        except Exception as e:
            print(f"❌ {name} failed: {e}")
            traceback.print_exc() 
            results[name] = []
    return results


if __name__ == "__main__":
    from src.generator import generate_tasks

    tasks = generate_tasks(10)
    print("=" * 50)
    print("  Algorithm Demo — 10 Tasks")
    print("=" * 50)

    for name, algo in ALGORITHMS.items():
        scheduled = algo(tasks)
        completed = sum(
            1 for t in scheduled
            if t.status == "completed"
        )
        total_profit = sum(
            t.profit for t in scheduled
            if t.status == "completed"
        )
        print(f"\n  {name:<25}")
        print(f"    Completed : {completed}/{len(tasks)}")
        print(f"    Profit    : ₹{total_profit:.2f}")