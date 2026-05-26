# Critical Path and Activity-on-Arrow

This project analyzes project schedules with precedence constraints. Given tasks, durations, and dependencies, it computes the project duration, early and late task times, slack, a critical path, and a compact Activity-on-Arrow network.

The original lab mixed the scheduling logic with plotting. This branch separates the core algorithm from visualization so the scheduling behavior is easier to test and reuse.

## What You Learn

- How dependencies form a directed acyclic graph.
- Why cycles make a schedule impossible.
- How topological sorting orders tasks safely.
- How early and late times are computed.
- What slack means and why zero-slack tasks are critical.
- How Activity-on-Arrow diagrams represent tasks as arrows between events.

## Important Concepts

A **precedence constraint** says one task must finish before another task can start. For example, if `B` depends on `A`, then `A` must happen first.

A **directed acyclic graph** is a graph with one-way edges and no directed cycles. Schedules need this property because a cycle would mean a task indirectly depends on itself.

A **topological order** lists tasks so every predecessor appears before its successors. It is the safe order used by the forward scheduling pass.

**Early start** is the earliest time a task can begin. **Early finish** is early start plus duration.

**Late finish** is the latest time a task may finish without delaying the project. **Late start** is late finish minus duration.

**Slack** is the amount of delay a task can absorb without changing the final project duration. A task with zero slack is critical.

An **Activity-on-Arrow network** draws events as nodes and activities as arrows. Dummy zero-duration arrows are used when multiple predecessor branches need to merge cleanly.

## Repository Layout

```text
src/critical_path/   Scheduling analysis and AoA construction
tests/               Timing, critical-path, validation, and AoA tests
examples/demo.py     Small runnable schedule example
```

## Run It

```powershell
python -m pip install -e ".[dev]"
python -m pytest
python examples/demo.py
```

## Example

```python
from critical_path import analyze_tasks

tasks = [
    ("A", 3, []),
    ("B", 2, ["A"]),
    ("C", 4, ["A"]),
    ("D", 2, ["B", "C"]),
]

analysis = analyze_tasks(tasks)
assert analysis.project_duration == 9
assert analysis.critical_path == ["A", "C", "D"]
```

## Implementation Notes

The forward pass computes early times from predecessors to successors. The backward pass starts at the project duration and computes late times from successors back to predecessors.

`critical_path` returns one longest dependency chain. `TaskTiming.is_critical` is based on zero slack, because a project can have more than one critical chain.

The AoA builder is intentionally compact. It records real task arrows and inserts zero-duration dummy arrows only when predecessor branches end at different event nodes and must be merged.
