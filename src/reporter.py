"""
reporter.py
Generates scheduling reports in multiple formats.
"""

import os
import json
import pandas as pd
from datetime import datetime


def save_schedule_csv(scheduler, algorithm,
    output_path="outputs/schedule.csv"):
    """Save schedule as CSV."""
    os.makedirs("outputs", exist_ok=True)
    df = scheduler.get_schedule_df(algorithm)
    df.to_csv(output_path, index=False)
    print(f"✅ Schedule CSV → {output_path}")
    return df


def save_metrics_csv(scheduler,
    output_path="outputs/metrics.csv"):
    """Save metrics comparison as CSV."""
    os.makedirs("outputs", exist_ok=True)
    df = scheduler.get_metrics_df()
    df.to_csv(output_path, index=False)
    print(f"✅ Metrics CSV → {output_path}")
    return df


def save_text_report(scheduler, analyzer,
    output_path="outputs/report.txt"):
    """Generate detailed text report."""
    os.makedirs("outputs", exist_ok=True)
    now  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    best = scheduler.best_algo
    m    = scheduler.metrics.get(best, {})

    lines = [
        "=" * 60,
        "  TASK SCHEDULER OPTIMIZATION REPORT",
        f"  Generated: {now}",
        "=" * 60,
        "",
        "📋 TASK SET SUMMARY",
        "-" * 40,
    ]
    for k, v in analyzer.task_analysis().items():
        lines.append(f"  {k:<22}: {v}")

    lines += [
        "",
        "📊 ALGORITHM COMPARISON",
        "-" * 40,
        f"  {'Algorithm':<25} {'Done':>5} "
        f"{'Miss':>5} {'Profit':>10} {'Score':>7}",
        f"  {'-'*55}",
    ]

    for algo, met in sorted(
        scheduler.metrics.items(),
        key=lambda x: x[1]["score"],
        reverse=True
    ):
        flag = " ← BEST" if algo == best else ""
        lines.append(
            f"  {algo:<25} "
            f"{met['completed']:>4}/{met['total_tasks']:<2} "
            f"{met['missed']:>4}    "
            f"₹{met['total_profit']:>8.1f}  "
            f"{met['score']:>5.1f}{flag}"
        )

    lines += [
        "",
        f"🏆 BEST ALGORITHM: {best}",
        "-" * 40,
        f"  Completion Rate : {m.get('completion_rate',0)}%",
        f"  Total Profit    : ₹{m.get('total_profit',0)}",
        f"  Avg Wait Time   : {m.get('avg_waiting',0)} units",
        f"  Makespan        : {m.get('makespan',0)} units",
        "",
        "💡 INSIGHTS",
        "-" * 40,
    ]
    for insight in analyzer.generate_insights(best):
        lines.append(f"  {insight}")

    lines += ["", "=" * 60, "  END OF REPORT", "=" * 60]

    report = "\n".join(lines)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"✅ Text report → {output_path}")
    return report


def generate_all_reports(scheduler, analyzer):
    """Generate all report formats."""
    best = scheduler.best_algo
    print("\n📄 Generating reports...")
    save_schedule_csv(scheduler, best)
    save_metrics_csv(scheduler)
    report = save_text_report(scheduler, analyzer)
    print("✅ All reports saved to outputs/")
    return report