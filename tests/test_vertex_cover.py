import pytest

from vertex_cover import (
    approximate_vertex_cover,
    brute_force_min_vertex_cover,
    is_vertex_cover,
    maximal_matching,
    normalize_edges,
)


def test_approximation_covers_every_edge():
    edges = [("A", "B"), ("A", "C"), ("B", "C"), ("C", "D")]

    cover = approximate_vertex_cover(edges)

    assert is_vertex_cover(edges, cover)


def test_matching_edges_do_not_share_endpoints():
    matching = maximal_matching([(1, 2), (2, 3), (3, 4), (4, 5)])
    used = set()

    for u, v in matching:
        assert u not in used
        assert v not in used
        used.update((u, v))


def test_approximation_stays_within_twice_optimal_on_small_graph():
    edges = [("A", "B"), ("A", "C"), ("B", "C"), ("C", "D"), ("D", "E")]

    cover = approximate_vertex_cover(edges)
    optimal = brute_force_min_vertex_cover(edges)

    assert is_vertex_cover(edges, cover)
    assert len(cover) <= 2 * len(optimal)


def test_duplicate_undirected_edges_are_ignored():
    edges = [("A", "B"), ("B", "A"), ("A", "B")]

    assert normalize_edges(edges) == [("A", "B")]
    assert approximate_vertex_cover(edges) == {"A", "B"}


def test_empty_graph_has_empty_cover():
    assert approximate_vertex_cover([]) == set()
    assert brute_force_min_vertex_cover([]) == set()


def test_self_loops_are_rejected():
    with pytest.raises(ValueError):
        approximate_vertex_cover([("A", "A")])
