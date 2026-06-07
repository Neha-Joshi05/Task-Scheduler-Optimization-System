"""
main.py — Task Scheduler CLI
Run: python main.py
"""

import sys
sys.path.insert(0, ".")

from src.generator  import generate_tasks, generate_cpu_tasks
from src.scheduler  import TaskScheduler
from src.analyzer   import ScheduleAnalyzer
from src.reporter   import generate_all_reports


def main():
    print("=" * 60)
    print("  🗓️  Task Scheduler Optimization System")
    print("=" * 60)

    # Generate tasks
    print("\n📋 Generating tasks...")
    tasks     = generate_tasks(20)
    scheduler = TaskScheduler()
    scheduler.load_tasks(tasks).run("all")
    scheduler.print_summary()

    # Analyze
    analyzer  = ScheduleAnalyzer(scheduler)

    print(f"\n💡 Insights ({scheduler.best_algo}):")
    for insight in analyzer.generate_insights(
        scheduler.best_algo
    ):
        print(f"   {insight}")

    print(f"\n🏢 Department Analysis:")
    print(analyzer.department_analysis(
        scheduler.best_algo
    ).to_string(index=False))

    # Reports
    generate_all_reports(scheduler, analyzer)

    print("\n✅ Done!")
    print("   📁 Check outputs/ for reports")
    print(
        "   🚀 Run: python -m streamlit run dashboard.py"
    )


if __name__ == "__main__":
    main()