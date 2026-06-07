"""
generator.py
Generates realistic synthetic task datasets.
"""

import random
import pandas as pd
from src.task import create_task

DEPARTMENTS = [
    "Engineering", "Marketing", "Finance",
    "HR", "Operations", "Design", "Sales",
]
RESOURCES = [
    "Alice", "Bob", "Charlie", "Diana",
    "Eve", "Frank", "Grace", "Henry",
]
TASK_NAMES = [
    "Database Migration",    "UI Redesign",
    "API Development",       "Bug Fix",
    "Code Review",           "Testing",
    "Deployment",            "Documentation",
    "Security Audit",        "Performance Tuning",
    "Feature Development",   "Data Analysis",
    "Report Generation",     "Client Meeting",
    "Sprint Planning",       "Server Maintenance",
    "Email Campaign",        "Invoice Processing",
    "Payroll Update",        "HR Onboarding",
    "Sales Presentation",    "Product Demo",
    "Market Research",       "Budget Review",
    "System Backup",         "Log Analysis",
    "Network Setup",         "Compliance Check",
    "Training Session",      "Release Planning",
]

SEED = 42


def generate_tasks(n=20, seed=SEED):
    """
    Generate n realistic tasks with random attributes.
    Returns list of Task objects.
    """
    random.seed(seed)
    tasks = []

    for i in range(1, n + 1):
        name       = random.choice(TASK_NAMES)
        priority   = random.randint(1, 10)
        deadline   = random.randint(5, 50)
        duration   = random.randint(1, min(deadline, 10))
        profit     = round(random.uniform(10, 100), 2)
        arrival    = random.randint(0, 5)
        department = random.choice(DEPARTMENTS)
        assigned   = random.choice(RESOURCES)

        tasks.append(create_task(
            id=i,
            name=f"Task-{i:02d}: {name}",
            priority=priority,
            deadline=deadline,
            duration=duration,
            profit=profit,
            arrival=arrival,
            department=department,
            assigned_to=assigned,
        ))

    return tasks


def tasks_to_dataframe(tasks):
    """Convert list of tasks to pandas DataFrame."""
    return pd.DataFrame([t.to_dict() for t in tasks])


def generate_cpu_tasks(n=15, seed=SEED):
    """Generate CPU-like process scheduling tasks."""
    random.seed(seed + 1)
    tasks = []
    process_names = [
        "Chrome", "VSCode", "Spotify", "Slack",
        "Python", "Node.js", "Docker", "Zoom",
        "Photoshop", "Terminal", "MySQL",
        "Redis", "Nginx", "Git", "Firefox",
    ]
    for i in range(1, n + 1):
        tasks.append(create_task(
            id=i,
            name=process_names[i-1]
                 if i <= len(process_names)
                 else f"Process-{i}",
            priority=random.randint(1, 5),
            deadline=random.randint(10, 40),
            duration=random.randint(1, 8),
            profit=round(random.uniform(20, 90), 2),
            arrival=random.randint(0, 10),
            department="System",
            assigned_to="CPU Core",
        ))
    return tasks


def generate_project_tasks(n=12, seed=SEED):
    """Generate project management tasks."""
    random.seed(seed + 2)
    project_tasks = [
        "Requirements Analysis",
        "System Design",
        "Database Schema",
        "Backend API",
        "Frontend UI",
        "Unit Testing",
        "Integration Testing",
        "Code Review",
        "Documentation",
        "UAT Testing",
        "Deployment",
        "Post-Launch Review",
    ]
    tasks = []
    for i, task_name in enumerate(
        project_tasks[:n], 1
    ):
        tasks.append(create_task(
            id=i,
            name=task_name,
            priority=i,
            deadline=i * 5,
            duration=random.randint(2, 8),
            profit=round(100 - i * 5, 2),
            arrival=max(0, (i-1) * 3),
            department="Engineering",
            assigned_to=random.choice(RESOURCES[:4]),
        ))
    return tasks


if __name__ == "__main__":
    tasks = generate_tasks(20)
    df    = tasks_to_dataframe(tasks)
    print("✅ Generated Tasks:")
    print(f"   Total tasks : {len(tasks)}")
    print(f"   Departments : {df['department'].nunique()}")
    print(f"   Avg priority: {df['priority'].mean():.1f}")
    print(f"   Avg deadline: {df['deadline'].mean():.1f}")
    print(f"   Total profit: ₹{df['profit'].sum():.2f}")
    print(f"\n📋 Sample tasks:")
    print(df[["id","name","priority","deadline",
              "duration","profit"]].head(5).to_string(
        index=False
    ))