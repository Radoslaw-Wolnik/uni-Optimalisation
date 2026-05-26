from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence


@dataclass(frozen=True)
class PrecedenceGraph:
    """A standard precedence graph where every edge means predecessor -> task."""

    nodes: set[str]
    predecessors: dict[str, set[str]]
    successors: dict[str, set[str]]


@dataclass(frozen=True)
class ScheduledSlot:
    time: int
    jobs: tuple[str, ...]


@dataclass(frozen=True)
class HuSchedule:
    slots: list[ScheduledSlot]
    makespan: int
    labels: dict[str, int]


def _empty_graph(nodes: Iterable[str]) -> PrecedenceGraph:
    node_set = set(nodes)
    return PrecedenceGraph(
        nodes=node_set,
        predecessors={node: set() for node in node_set},
        successors={node: set() for node in node_set},
    )


def graph_from_edges(
    edges: Iterable[tuple[str, str]],
    *,
    direction: str = "out",
    nodes: Iterable[str] | None = None,
) -> PrecedenceGraph:
    """Build a precedence graph from tree edges.

    direction="out" means each input edge is dependency -> task.
    direction="in" means each input edge is task -> dependency and is reversed.
    """
    if direction not in {"out", "in"}:
        raise ValueError("direction must be 'out' or 'in'.")

    edge_list = list(edges)
    node_set = set(nodes or [])
    for left, right in edge_list:
        node_set.update((left, right))

    graph = _empty_graph(node_set)
    for left, right in edge_list:
        predecessor, task = (left, right) if direction == "out" else (right, left)
        if predecessor == task:
            raise ValueError("Self-dependencies are not valid scheduling constraints.")
        graph.successors[predecessor].add(task)
        graph.predecessors[task].add(predecessor)

    validate_precedence_forest(graph)
    return graph


def graph_from_task_dependencies(tasks: Mapping[str, Sequence[str]]) -> PrecedenceGraph:
    """Build a precedence graph from {task: dependencies} data."""
    graph = _empty_graph(tasks.keys())
    for task, dependencies in tasks.items():
        for dependency in dependencies:
            if dependency not in graph.nodes:
                raise ValueError(f"Unknown dependency {dependency!r} for task {task!r}.")
            if dependency == task:
                raise ValueError("Self-dependencies are not valid scheduling constraints.")
            graph.predecessors[task].add(dependency)
            graph.successors[dependency].add(task)

    validate_precedence_forest(graph)
    return graph


def topological_order(graph: PrecedenceGraph) -> list[str]:
    indegree = {node: len(graph.predecessors[node]) for node in graph.nodes}
    queue = deque(sorted((node for node, degree in indegree.items() if degree == 0), key=str))
    order: list[str] = []

    while queue:
        node = queue.popleft()
        order.append(node)
        for successor in sorted(graph.successors[node], key=str):
            indegree[successor] -= 1
            if indegree[successor] == 0:
                queue.append(successor)

    if len(order) != len(graph.nodes):
        raise ValueError("Precedence graph contains a cycle.")
    return order


def validate_precedence_forest(graph: PrecedenceGraph) -> None:
    """Validate that the precedence graph is a directed forest after normalization."""
    topological_order(graph)

    undirected_edges = {
        frozenset((predecessor, task))
        for predecessor in graph.nodes
        for task in graph.successors[predecessor]
    }

    adjacency = {node: set() for node in graph.nodes}
    for edge in undirected_edges:
        left, right = tuple(edge)
        adjacency[left].add(right)
        adjacency[right].add(left)

    seen: set[str] = set()
    for root in graph.nodes:
        if root in seen:
            continue

        queue = deque([root])
        component_nodes: set[str] = set()
        component_edges = 0
        seen.add(root)
        while queue:
            node = queue.popleft()
            component_nodes.add(node)
            component_edges += len(adjacency[node])
            for neighbor in adjacency[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append(neighbor)

        if component_edges // 2 != max(0, len(component_nodes) - 1):
            raise ValueError("The precedence graph must be a forest when edge directions are ignored.")


def height_labels(graph: PrecedenceGraph) -> dict[str, int]:
    """Label each job by the longest remaining chain length below it."""
    order = topological_order(graph)
    labels = {node: 1 for node in graph.nodes}
    for node in reversed(order):
        if graph.successors[node]:
            labels[node] = 1 + max(labels[successor] for successor in graph.successors[node])
    return labels


def hu_schedule(graph: PrecedenceGraph, machines: int) -> HuSchedule:
    """Schedule unit-time jobs by Hu's highest-label-first rule."""
    if machines <= 0:
        raise ValueError("Number of machines must be positive.")
    validate_precedence_forest(graph)

    labels = height_labels(graph)
    completed: set[str] = set()
    unscheduled = set(graph.nodes)
    slots: list[ScheduledSlot] = []
    time = 1

    while unscheduled:
        ready = [
            job
            for job in unscheduled
            if graph.predecessors[job].issubset(completed)
        ]
        if not ready:
            raise RuntimeError("No job is ready even though unscheduled jobs remain.")

        ready.sort(key=lambda job: (-labels[job], str(job)))
        chosen = tuple(ready[:machines])
        slots.append(ScheduledSlot(time=time, jobs=chosen))

        completed.update(chosen)
        unscheduled.difference_update(chosen)
        time += 1

    return HuSchedule(slots=slots, makespan=len(slots), labels=labels)
