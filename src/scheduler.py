"""
scheduler.py
Main scheduling engine — runs algorithms,
tracks metrics and generates schedule timeline.
"""

import copy
import pandas as pd
from src.algorithms import ALGORITHMS, run_all
from src.generator  import generate_tasks, tasks_to_dataframe


class TaskScheduler:
    """
    Main task scheduling engine.
    Runs multiple algorithms and compares performance.
    """

    def __init__(self):
        self.tasks      = []
        self.results    = {}
        self.metrics    = {}
        self.best_algo  = None

    def load_tasks(self, tasks):
        """Load tasks into scheduler."""
        self.tasks = tasks
        print(f"✅ Loaded {len(tasks)} tasks")
        return self

    def run(self, algorithm="all"):
        """
        Run scheduling algorithm(s).

        Args:
            algorithm: "all" or specific algorithm name
        """
        if not self.tasks:
            raise ValueError("No tasks loaded!")

        if algorithm == "all":
            print(f"\n🚀 Running all algorithms...")
            self.results = run_all(self.tasks)
        elif algorithm in ALGORITHMS:
            print(f"\n🚀 Running {algorithm}...")
            self.results[algorithm] = ALGORITHMS[algorithm](
                self.tasks
            )
        else:
            raise ValueError(
                f"Unknown algorithm: {algorithm}"
            )

        # Calculate metrics for each result
        for algo_name, scheduled in self.results.items():
            self.metrics[algo_name] = self._calc_metrics(
                scheduled, algo_name
            )

        # Find best algorithm
        if self.metrics:
            self.best_algo = max(
                self.metrics.items(),
                key=lambda x: x[1]["score"]
            )[0]

        print(f"✅ Scheduling complete!")
        print(f"   Best algorithm: {self.best_algo}")
        return self

    def _calc_metrics(self, scheduled, algo_name):
        """Calculate performance metrics for a schedule."""
        if not scheduled:
            return {}

        completed = [
            t for t in scheduled
            if t.status == "completed"
        ]
        missed    = [
            t for t in scheduled
            if t.status == "missed"
        ]

        total_tasks  = len(scheduled)
        n_completed  = len(completed)
        n_missed     = len(missed)

        total_profit = sum(t.profit for t in completed)
        missed_profit= sum(t.profit for t in missed)

        avg_waiting  = (
            sum(t.waiting_time() for t in completed) /
            max(n_completed, 1)
        )
        avg_turnaround = (
            sum(t.turnaround_time() for t in completed) /
            max(n_completed, 1)
        )

        latenesses   = [
            t.lateness() for t in completed
            if t.lateness() is not None and
               t.lateness() != float("inf")
        ]
        avg_lateness = (
            sum(latenesses) / len(latenesses)
            if latenesses else 0
        )

        makespan = (
            max(
                t.end_time for t in scheduled
                if t.end_time is not None
            ) if scheduled else 0
        )

        # Composite score (higher is better)
        score = (
            (n_completed / total_tasks * 40) +
            (total_profit / max(
                sum(t.profit for t in self.tasks), 1
            ) * 40) +
            (max(0, 20 - avg_waiting) / 20 * 20)
        )

        return {
            "algorithm":        algo_name,
            "total_tasks":      total_tasks,
            "completed":        n_completed,
            "missed":           n_missed,
            "completion_rate":  round(
                n_completed / total_tasks * 100, 1
            ),
            "total_profit":     round(total_profit, 2),
            "missed_profit":    round(missed_profit, 2),
            "avg_waiting":      round(avg_waiting, 2),
            "avg_turnaround":   round(avg_turnaround, 2),
            "avg_lateness":     round(avg_lateness, 2),
            "makespan":         makespan,
            "score":            round(score, 2),
        }

    def get_timeline(self, algorithm):
        """
        Get Gantt chart data for an algorithm.
        Returns list of timeline segments.
        """
        if algorithm not in self.results:
            return []

        timeline = []
        for task in self.results[algorithm]:
            if (task.start_time is not None and
                    task.end_time is not None):
                timeline.append({
                    "task_id":    task.id,
                    "task_name":  task.name,
                    "start":      task.start_time,
                    "end":        task.end_time,
                    "duration":   task.duration,
                    "deadline":   task.deadline,
                    "priority":   task.priority,
                    "profit":     task.profit,
                    "status":     task.status,
                    "department": task.department,
                    "resource":   task.assigned_to,
                    "late":       task.is_late(),
                })
        return sorted(timeline, key=lambda x: x["start"])

    def get_metrics_df(self):
        """Return metrics as DataFrame."""
        if not self.metrics:
            return pd.DataFrame()
        rows = list(self.metrics.values())
        return pd.DataFrame(rows).sort_values(
            "score", ascending=False
        ).reset_index(drop=True)

    def get_schedule_df(self, algorithm):
        """Return schedule as DataFrame."""
        if algorithm not in self.results:
            return pd.DataFrame()
        tasks = self.results[algorithm]
        return tasks_to_dataframe(tasks)

    def print_summary(self):
        """Print schedule summary to terminal."""
        print("\n" + "=" * 60)
        print("  📊 SCHEDULING RESULTS SUMMARY")
        print("=" * 60)
        print(f"\n  {'Algorithm':<25} {'Done':>6} "
              f"{'Missed':>8} {'Profit':>10} "
              f"{'Score':>8}")
        print(f"  {'-'*60}")

        for algo, m in sorted(
            self.metrics.items(),
            key=lambda x: x[1]["score"],
            reverse=True
        ):
            flag = " 🏆" if algo == self.best_algo else ""
            print(
                f"  {algo:<25} "
                f"{m['completed']:>5}/"
                f"{m['total_tasks']:<2} "
                f"{m['missed']:>6}    "
                f"₹{m['total_profit']:>8.1f}  "
                f"{m['score']:>6.1f}{flag}"
            )

        print(f"\n  🏆 Best Algorithm: {self.best_algo}")
        print("=" * 60)


if __name__ == "__main__":
    from src.generator import generate_tasks

    tasks     = generate_tasks(15)
    scheduler = TaskScheduler()
    scheduler.load_tasks(tasks).run("all")
    scheduler.print_summary()

    # Show timeline for best algo
    timeline = scheduler.get_timeline(
        scheduler.best_algo
    )
    print(f"\n📅 Timeline ({scheduler.best_algo}):")
    print(f"{'Task':<30} {'Start':>6} "
          f"{'End':>6} {'Status':>12}")
    print("-" * 60)
    for seg in timeline[:10]:
        print(
            f"{seg['task_name'][:28]:<30} "
            f"{seg['start']:>6} "
            f"{seg['end']:>6} "
            f"{seg['status']:>12}"
        )