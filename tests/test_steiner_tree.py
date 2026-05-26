import pytest

from steiner_tree import (
    approximate_steiner_tree,
    build_graph,
    dijkstra,
    metric_closure,
    minimum_spanning_tree,
    reconstruct_path,
)


def sample_graph():
    return build_graph(
        [
            (0, 1, 2),
            (0, 3, 1),
            (1, 2, 3),
            (1, 3, 2),
            (2, 3, 4),
            (2, 4, 5),
            (3, 4, 3),
        ]
    )


def test_dijkstra_reconstructs_shortest_path():
    graph = sample_graph()

    distances, previous = dijkstra(graph, 0)

    assert distances[4] == 4
    assert reconstruct_path(previous, 0, 4) == [0, 3, 4]


def test_metric_closure_contains_terminal_distances():
    closure, paths = metric_closure(sample_graph(), [0, 2, 4])
    weights = {frozenset((u, v)): weight for u, v, weight in closure}

    assert weights[frozenset((0, 4))] == 4
    assert weights[frozenset((0, 2))] == 5
    assert paths[(0, 4)] == [0, 3, 4]


def test_mst_uses_lowest_connecting_edges():
    tree = minimum_spanning_tree(
        ["A", "B", "C"],
        [("A", "B", 1), ("B", "C", 2), ("A", "C", 10)],
    )

    assert tree == {("A", "B"), ("B", "C")}


def test_approximation_connects_all_terminals():
    result = approximate_steiner_tree(sample_graph(), [0, 2, 4])

    assert {0, 2, 4}.issubset(result.vertices)
    assert result.edges == {(0, 3), (2, 3), (3, 4)}
    assert result.cost == 8


def test_single_terminal_has_zero_cost():
    result = approximate_steiner_tree(sample_graph(), [0])

    assert result.vertices == {0}
    assert result.edges == set()
    assert result.cost == 0


def test_disconnected_terminal_is_rejected():
    graph = build_graph([("A", "B", 1), ("C", "D", 1)])

    with pytest.raises(ValueError):
        approximate_steiner_tree(graph, ["A", "D"])


def test_negative_weights_are_rejected():
    with pytest.raises(ValueError):
        build_graph([("A", "B", -1)])
