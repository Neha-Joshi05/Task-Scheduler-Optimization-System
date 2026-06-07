"""
analyzer.py
Analyzes scheduling results and generates insights.
"""

import pandas as pd
import numpy as np
from src.generator import tasks_to_dataframe


class ScheduleAnalyzer:
    """
    Analyzes scheduling performance and
    generates actionable insights.
    """

    def __init__(self, scheduler):
        self.scheduler = scheduler
        self.tasks     = scheduler.tasks
        self.results   = scheduler.results
        self.metrics   = scheduler.metrics

    def get_best_algorithm(self):
        """Return best algorithm name."""
        return self.scheduler.best_algo

    def get_winner_summary(self):
        """Get summary of winning algorithm."""
        best  = self.scheduler.best_algo
        if not best or best not in self.metrics:
            return {}
        return self.metrics[best]

    def compare_algorithms(self):
        """
        Side-by-side algorithm comparison.
        Returns DataFrame with all metrics.
        """
        return self.scheduler.get_metrics_df()

    def task_analysis(self):
        """
        Analyze task characteristics.
        Returns stats about the task set.
        """
        df = tasks_to_dataframe(self.tasks)
        return {
            "total_tasks":    len(self.tasks),
            "avg_priority":   round(
                df["priority"].mean(), 2
            ),
            "avg_deadline":   round(
                df["deadline"].mean(), 2
            ),
            "avg_duration":   round(
                df["duration"].mean(), 2
            ),
            "total_profit":   round(
                df["profit"].sum(), 2
            ),
            "departments":    df["department"]
                              .nunique(),
            "resources":      df["assigned_to"]
                              .nunique(),
            "high_priority":  len(
                df[df["priority"] <= 3]
            ),
            "tight_deadline": len(
                df[df["deadline"] <= 10]
            ),
        }

    def bottleneck_analysis(self, algorithm):
        """
        Find scheduling bottlenecks.
        Returns list of problematic tasks.
        """
        if algorithm not in self.results:
            return []

        bottlenecks = []
        for task in self.results[algorithm]:
            issues = []
            if task.is_late():
                issues.append("missed_deadline")
            if (task.waiting_time() >
                    task.duration * 2):
                issues.append("long_wait")
            if (task.priority <= 3 and
                    task.status == "missed"):
                issues.append("high_priority_missed")

            if issues:
                bottlenecks.append({
                    "task_id":   task.id,
                    "task_name": task.name,
                    "priority":  task.priority,
                    "deadline":  task.deadline,
                    "status":    task.status,
                    "issues":    ", ".join(issues),
                    "lateness":  task.lateness()
                                 if task.end_time
                                 else "N/A",
                })

        return sorted(
            bottlenecks,
            key=lambda x: x["priority"]
        )

    def resource_utilization(self, algorithm):
        """
        Calculate resource utilization stats.
        """
        if algorithm not in self.results:
            return {}

        tasks      = self.results[algorithm]
        resources  = {}

        for task in tasks:
            r = task.assigned_to
            if r not in resources:
                resources[r] = {
                    "tasks":     0,
                    "busy_time": 0,
                    "profit":    0,
                    "missed":    0,
                }
            resources[r]["tasks"]     += 1
            resources[r]["busy_time"] += task.duration
            if task.status == "completed":
                resources[r]["profit"] += task.profit
            else:
                resources[r]["missed"] += 1

        return resources

    def department_analysis(self, algorithm):
        """Analyze performance by department."""
        if algorithm not in self.results:
            return pd.DataFrame()

        rows = []
        depts = {}

        for task in self.results[algorithm]:
            d = task.department
            if d not in depts:
                depts[d] = {
                    "department": d,
                    "total":      0,
                    "completed":  0,
                    "missed":     0,
                    "profit":     0,
                }
            depts[d]["total"]  += 1
            depts[d]["profit"] += task.profit
            if task.status == "completed":
                depts[d]["completed"] += 1
            else:
                depts[d]["missed"] += 1

        for d, stats in depts.items():
            stats["completion_rate"] = round(
                stats["completed"] /
                max(stats["total"], 1) * 100, 1
            )
            rows.append(stats)

        return pd.DataFrame(rows).sort_values(
            "profit", ascending=False
        )

    def generate_insights(self, algorithm):
        """Generate human-readable insights."""
        if algorithm not in self.metrics:
            return []

        m        = self.metrics[algorithm]
        insights = []

        # Completion rate insight
        cr = m["completion_rate"]
        if cr >= 90:
            insights.append(
                f"✅ Excellent! {cr}% task completion rate"
            )
        elif cr >= 70:
            insights.append(
                f"🟡 Good {cr}% completion rate. "
                f"{m['missed']} tasks missed deadlines."
            )
        else:
            insights.append(
                f"🔴 Poor {cr}% completion. "
                f"{m['missed']} of {m['total_tasks']} "
                f"tasks missed!"
            )

        # Profit insight
        total = sum(t.profit for t in self.tasks)
        pct   = round(
            m["total_profit"] / total * 100, 1
        )
        insights.append(
            f"💰 Captured ₹{m['total_profit']:.1f} "
            f"({pct}%) of total ₹{total:.1f} profit"
        )

        # Waiting time insight
        if m["avg_waiting"] > 5:
            insights.append(
                f"⏳ High avg waiting time: "
                f"{m['avg_waiting']} units. "
                f"Consider priority adjustment."
            )
        else:
            insights.append(
                f"⚡ Low avg waiting time: "
                f"{m['avg_waiting']} units. Efficient!"
            )

        # Makespan insight
        insights.append(
            f"📅 Total makespan: {m['makespan']} "
            f"time units to complete all tasks"
        )

        # Best algorithm
        if algorithm == self.scheduler.best_algo:
            insights.append(
                f"🏆 {algorithm} is the BEST algorithm "
                f"for this task set!"
            )

        return insights


if __name__ == "__main__":
    from src.generator  import generate_tasks
    from src.scheduler  import TaskScheduler

    tasks     = generate_tasks(15)
    scheduler = TaskScheduler()
    scheduler.load_tasks(tasks).run("all")

    analyzer  = ScheduleAnalyzer(scheduler)

    print("\n📊 Task Analysis:")
    for k, v in analyzer.task_analysis().items():
        print(f"   {k:<20}: {v}")

    print(f"\n💡 Insights ({scheduler.best_algo}):")
    for insight in analyzer.generate_insights(
        scheduler.best_algo
    ):
        print(f"   {insight}")

    print(f"\n🏢 Department Analysis:")
    print(analyzer.department_analysis(
        scheduler.best_algo
    ).to_string(index=False))