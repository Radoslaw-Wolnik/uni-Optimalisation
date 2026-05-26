from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Iterable, Sequence


@dataclass(frozen=True)
class Task:
    name: str
    duration: int
    predecessors: tuple[str, ...] = ()


@dataclass(frozen=True)
class ActivityEdge:
    start: int
    end: int
    duration: int
    task: str | None


@dataclass(frozen=True)
class TaskTiming:
    task: str
    early_start: int
    early_finish: int
    late_start: int
    late_finish: int
    slack: int
    is_critical: bool


@dataclass(frozen=True)
class ScheduleAnalysis:
    ordered_tasks: list[Task]
    timings: list[TaskTiming]
    critical_path: list[str]
    project_duration: int
    aoa_nodes: set[int]
    aoa_edges: list[ActivityEdge]


TaskInput = Task | tuple[str, int, Sequence[str]]


def _normalize_tasks(tasks: Iterable[TaskInput]) -> list[Task]:
    normalized: list[Task] = []
    seen: set[str] = set()
    for item in tasks:
        if isinstance(item, Task):
            task = item
        else:
            name, duration, predecessors = item
            task = Task(name=name, duration=duration, predecessors=tuple(predecessors))

        if not task.name:
            raise ValueError("Task name cannot be empty.")
        if task.name in seen:
            raise ValueError(f"Duplicate task name: {task.name}.")
        if task.duration < 0:
            raise ValueError(f"Task {task.name} has a negative duration.")

        seen.add(task.name)
        normalized.append(task)

    return normalized


def _task_maps(tasks: list[Task]) -> tuple[dict[str, Task], dict[str, set[str]], dict[str, set[str]]]:
    task_by_name = {task.name: task for task in tasks}
    predecessors = {task.name: set(task.predecessors) for task in tasks}
    successors = {task.name: set() for task in tasks}

    for task in tasks:
        for predecessor in task.predecessors:
            if predecessor not in task_by_name:
                raise ValueError(f"Task {task.name} depends on unknown task {predecessor}.")
            successors[predecessor].add(task.name)

    return task_by_name, predecessors, successors


def topological_sort_tasks(tasks: Iterable[TaskInput]) -> list[Task]:
    """Return tasks in an order where every predecessor appears first."""
    normalized = _normalize_tasks(tasks)
    task_by_name, predecessors, successors = _task_maps(normalized)
    indegree = {name: len(preds) for name, preds in predecessors.items()}
    queue = deque(sorted((name for name, degree in indegree.items() if degree == 0), key=str))
    order: list[str] = []

    while queue:
        name = queue.popleft()
        order.append(name)
        for successor in sorted(successors[name], key=str):
            indegree[successor] -= 1
            if indegree[successor] == 0:
                queue.append(successor)

    if len(order) != len(normalized):
        raise ValueError("Cycle detected in task dependencies.")

    return [task_by_name[name] for name in order]


def build_aoa_network(tasks: Iterable[TaskInput]) -> tuple[set[int], list[ActivityEdge]]:
    """Create a compact Activity-on-Arrow event network.

    Real tasks are labeled by name. Merge points for multiple predecessor events are represented
    by zero-duration dummy activities.
    """
    ordered = topological_sort_tasks(tasks)
    current_node = 0
    nodes = {0}
    edges: list[ActivityEdge] = []
    task_end: dict[str, int] = {}

    for task in ordered:
        predecessor_ends = [task_end[name] for name in task.predecessors]
        if not predecessor_ends:
            start = 0
        elif len(set(predecessor_ends)) == 1:
            start = predecessor_ends[0]
        else:
            current_node += 1
            start = current_node
            nodes.add(start)
            for predecessor_end in sorted(set(predecessor_ends)):
                edges.append(ActivityEdge(predecessor_end, start, 0, None))

        current_node += 1
        end = current_node
        nodes.add(end)
        edges.append(ActivityEdge(start, end, task.duration, task.name))
        task_end[task.name] = end

    return nodes, edges


def _early_times(ordered: list[Task], predecessors: dict[str, set[str]]) -> tuple[dict[str, int], dict[str, int]]:
    early_start: dict[str, int] = {}
    early_finish: dict[str, int] = {}

    for task in ordered:
        early_start[task.name] = max((early_finish[pred] for pred in predecessors[task.name]), default=0)
        early_finish[task.name] = early_start[task.name] + task.duration

    return early_start, early_finish


def _late_times(
    ordered: list[Task],
    successors: dict[str, set[str]],
    early_finish: dict[str, int],
) -> tuple[dict[str, int], dict[str, int], int]:
    project_duration = max(early_finish.values(), default=0)
    late_finish = {task.name: project_duration for task in ordered}
    late_start: dict[str, int] = {}

    for task in reversed(ordered):
        if successors[task.name]:
            late_finish[task.name] = min(late_start[successor] for successor in successors[task.name])
        late_start[task.name] = late_finish[task.name] - task.duration

    return late_start, late_finish, project_duration


def critical_path(tasks: Iterable[TaskInput]) -> list[str]:
    """Return one longest-duration dependency path."""
    ordered = topological_sort_tasks(tasks)
    _, predecessors, _ = _task_maps(ordered)
    best_finish: dict[str, int] = {}
    best_previous: dict[str, str | None] = {}

    for task in ordered:
        if predecessors[task.name]:
            previous = max(predecessors[task.name], key=lambda pred: best_finish[pred])
            best_finish[task.name] = best_finish[previous] + task.duration
            best_previous[task.name] = previous
        else:
            best_finish[task.name] = task.duration
            best_previous[task.name] = None

    if not ordered:
        return []

    end_task = max(best_finish, key=best_finish.get)
    path: list[str] = []
    while end_task is not None:
        path.append(end_task)
        end_task = best_previous[end_task]
    path.reverse()
    return path


def analyze_tasks(tasks: Iterable[TaskInput]) -> ScheduleAnalysis:
    ordered = topological_sort_tasks(tasks)
    _, predecessors, successors = _task_maps(ordered)
    early_start, early_finish = _early_times(ordered, predecessors)
    late_start, late_finish, project_duration = _late_times(ordered, successors, early_finish)
    nodes, edges = build_aoa_network(ordered)

    timings = [
        TaskTiming(
            task=task.name,
            early_start=early_start[task.name],
            early_finish=early_finish[task.name],
            late_start=late_start[task.name],
            late_finish=late_finish[task.name],
            slack=late_start[task.name] - early_start[task.name],
            is_critical=late_start[task.name] == early_start[task.name],
        )
        for task in ordered
    ]

    return ScheduleAnalysis(
        ordered_tasks=ordered,
        timings=timings,
        critical_path=critical_path(ordered),
        project_duration=project_duration,
        aoa_nodes=nodes,
        aoa_edges=edges,
    )
