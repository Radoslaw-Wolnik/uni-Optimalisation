# Hu Tree Scheduling

This project implements Hu's algorithm for scheduling unit-time jobs with tree-shaped precedence constraints on identical parallel machines.

The original lab focused on `P|p_j=1, in-tree|C_max`: every job takes one time unit, jobs have precedence constraints, and the goal is to minimize the finishing time of the whole schedule. This cleaned version supports both in-tree and out-tree input direction by normalizing edges into standard `dependency -> task` form before scheduling.

## What You Learn

- How precedence constraints limit parallel scheduling.
- What `P|p_j=1, in-tree|C_max` means in scheduling notation.
- Why tree-shaped precedence graphs are easier than arbitrary precedence graphs.
- How Hu's height labels prioritize jobs.
- How to validate tree and forest inputs before scheduling.
- How multiple machines reduce makespan when enough jobs are ready.

## Important Concepts

A **job** is one unit of work. In this project every job has duration `1`.

A **precedence constraint** says one job must finish before another can start. In standard form, an edge `A -> B` means `A` is a dependency of `B`.

`P|p_j=1, in-tree|C_max` is scheduling notation:

- `P` means identical parallel machines.
- `p_j=1` means every job has processing time one.
- `in-tree` describes the shape of the precedence graph.
- `C_max` is the makespan, or the final completion time.

A **forest** is a collection of trees. This branch accepts forest-shaped precedence graphs, so separate trees can be scheduled together.

A **height label** is the length of the longest remaining chain below a job. Hu's rule schedules ready jobs with the largest labels first, because delaying them is more likely to delay the final makespan.

A **ready job** is a job whose predecessors have all completed.

## Repository Layout

```text
src/hu_scheduling/   Direction normalization, validation, labels, and scheduling
tests/               Tree, forest, priority, and validation tests
examples/demo.py     Small runnable example
```

## Run It

```powershell
python -m pip install -e ".[dev]"
python -m pytest
python examples/demo.py
```

## Example

```python
from hu_scheduling import graph_from_edges, hu_schedule

graph = graph_from_edges(
    [("A", "B"), ("A", "C"), ("B", "D"), ("C", "E")],
    direction="out",
)

schedule = hu_schedule(graph, machines=2)
assert schedule.makespan == 3
```

## Direction Handling

Use `direction="out"` when each input edge already means:

```text
dependency -> task
```

Use `direction="in"` when each input edge means:

```text
task -> dependency
```

The implementation reverses `in` edges before scheduling, so the algorithm always works with one clear internal meaning.

## Implementation Notes

The implementation is dependency-free and uses plain dictionaries and sets instead of NetworkX. Validation checks that the normalized precedence graph is acyclic and that, if edge directions are ignored, every connected component is a tree.

At each time slot, the scheduler:

1. Finds all ready unscheduled jobs.
2. Sorts them by descending height label.
3. Runs up to `m` jobs for one time unit.
4. Repeats until every job is scheduled.
