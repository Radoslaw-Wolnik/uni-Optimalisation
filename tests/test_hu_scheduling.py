import pytest

from hu_scheduling import (
    graph_from_edges,
    graph_from_task_dependencies,
    height_labels,
    hu_schedule,
    topological_order,
)


def test_out_tree_is_scheduled_by_height_labels():
    graph = graph_from_edges(
        [("A", "B"), ("A", "C"), ("B", "D"), ("C", "E")],
        direction="out",
    )

    schedule = hu_schedule(graph, machines=2)

    assert height_labels(graph) == {"A": 3, "B": 2, "C": 2, "D": 1, "E": 1}
    assert [slot.jobs for slot in schedule.slots] == [("A",), ("B", "C"), ("D", "E")]
    assert schedule.makespan == 3


def test_in_tree_edges_are_reversed_to_precedence_order():
    graph = graph_from_edges(
        [("B", "A"), ("C", "A"), ("D", "B"), ("E", "C")],
        direction="in",
    )

    assert topological_order(graph)[0] == "A"
    assert hu_schedule(graph, machines=2).makespan == 3


def test_forest_with_independent_components_uses_available_machines():
    graph = graph_from_edges(
        [("A", "B"), ("C", "D")],
        direction="out",
        nodes=["A", "B", "C", "D", "E"],
    )

    schedule = hu_schedule(graph, machines=3)

    assert schedule.slots[0].jobs == ("A", "C", "E")
    assert schedule.slots[1].jobs == ("B", "D")
    assert schedule.makespan == 2


def test_highest_label_job_is_chosen_when_machine_is_limited():
    graph = graph_from_edges(
        [("A", "C"), ("C", "E")],
        direction="out",
        nodes=["A", "B", "C", "E"],
    )

    schedule = hu_schedule(graph, machines=1)

    assert schedule.slots[0].jobs == ("A",)
    assert schedule.slots[1].jobs == ("C",)


def test_task_dependency_input_is_supported():
    graph = graph_from_task_dependencies(
        {
            "A": [],
            "B": ["A"],
            "C": ["A"],
        }
    )

    assert hu_schedule(graph, machines=2).slots[1].jobs == ("B", "C")


def test_cycles_are_rejected():
    with pytest.raises(ValueError):
        graph_from_edges([("A", "B"), ("B", "A")], direction="out")


def test_non_forest_precedence_graph_is_rejected():
    with pytest.raises(ValueError):
        graph_from_edges(
            [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")],
            direction="out",
        )


def test_machine_count_must_be_positive():
    graph = graph_from_edges([("A", "B")], direction="out")

    with pytest.raises(ValueError):
        hu_schedule(graph, machines=0)
