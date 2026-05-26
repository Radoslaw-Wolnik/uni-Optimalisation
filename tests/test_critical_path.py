import pytest

from critical_path import analyze_tasks, build_aoa_network, critical_path, topological_sort_tasks


SAMPLE_TASKS = [
    ("A", 3, []),
    ("B", 2, ["A"]),
    ("C", 4, ["A"]),
    ("D", 2, ["B", "C"]),
]


def timing_by_task(analysis):
    return {timing.task: timing for timing in analysis.timings}


def test_topological_sort_places_predecessors_first():
    ordered = topological_sort_tasks(SAMPLE_TASKS)

    assert [task.name for task in ordered] == ["A", "B", "C", "D"]


def test_analyze_tasks_computes_early_late_times_and_slack():
    analysis = analyze_tasks(SAMPLE_TASKS)
    timing = timing_by_task(analysis)

    assert analysis.project_duration == 9
    assert timing["A"].early_start == 0
    assert timing["C"].early_finish == 7
    assert timing["B"].slack == 2
    assert timing["C"].slack == 0
    assert timing["D"].is_critical is True


def test_critical_path_returns_longest_dependency_chain():
    assert critical_path(SAMPLE_TASKS) == ["A", "C", "D"]


def test_aoa_network_uses_dummy_edge_for_merge():
    _, edges = build_aoa_network(SAMPLE_TASKS)

    assert any(edge.task is None and edge.duration == 0 for edge in edges)
    assert {edge.task for edge in edges if edge.task} == {"A", "B", "C", "D"}


def test_unknown_predecessor_is_rejected():
    with pytest.raises(ValueError):
        topological_sort_tasks([("A", 1, ["missing"])])


def test_cycles_are_rejected():
    with pytest.raises(ValueError):
        topological_sort_tasks([("A", 1, ["B"]), ("B", 1, ["A"])])


def test_duplicate_task_names_are_rejected():
    with pytest.raises(ValueError):
        topological_sort_tasks([("A", 1, []), ("A", 2, [])])
