"""
task.py
Task data model for the scheduler.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Task:
    """
    Represents a single task in the scheduler.

    Attributes:
        id          : Unique task identifier
        name        : Task name
        priority    : Priority (1=highest, 10=lowest)
        deadline    : Deadline in time units
        duration    : Execution time required
        profit      : Profit/importance score
        arrival     : Arrival time (default 0)
        status      : pending/scheduled/missed/completed
        start_time  : When task starts execution
        end_time    : When task ends execution
        department  : Department/category
        assigned_to : Resource assigned
    """
    id:          int
    name:        str
    priority:    int        # 1 = highest
    deadline:    int        # time units
    duration:    int        # execution time
    profit:      float      # importance score
    arrival:     int   = 0
    status:      str   = "pending"
    start_time:  Optional[int] = None
    end_time:    Optional[int] = None
    department:  str   = "General"
    assigned_to: str   = "Unassigned"

    def lateness(self):
        """Calculate lateness (negative = early)."""
        if self.end_time is None:
            return float("inf")
        return self.end_time - self.deadline

    def is_late(self):
        """Check if task missed deadline."""
        if self.end_time is None:
            return True
        return self.end_time > self.deadline

    def waiting_time(self):
        """Time task waited before execution."""
        if self.start_time is None:
            return 0
        return self.start_time - self.arrival

    def turnaround_time(self):
        """Total time from arrival to completion."""
        if self.end_time is None:
            return 0
        return self.end_time - self.arrival

    def __lt__(self, other):
        """For heap comparison."""
        return self.priority < other.priority

    def to_dict(self):
        """Convert task to dictionary."""
        return {
            "id":           self.id,
            "name":         self.name,
            "priority":     self.priority,
            "deadline":     self.deadline,
            "duration":     self.duration,
            "profit":       self.profit,
            "arrival":      self.arrival,
            "status":       self.status,
            "start_time":   self.start_time,
            "end_time":     self.end_time,
            "department":   self.department,
            "assigned_to":  self.assigned_to,
            "lateness":     self.lateness()
                            if self.end_time else None,
            "waiting_time": self.waiting_time(),
            "turnaround":   self.turnaround_time(),
        }


def create_task(id, name, priority, deadline,
                duration, profit, arrival=0,
                department="General",
                assigned_to="Unassigned"):
    """Factory function to create a Task."""
    return Task(
        id=id, name=name, priority=priority,
        deadline=deadline, duration=duration,
        profit=profit, arrival=arrival,
        department=department,
        assigned_to=assigned_to,
    )