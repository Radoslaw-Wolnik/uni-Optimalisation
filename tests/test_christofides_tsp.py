import pytest

from christofides_tsp import (
    christofides_tour,
    minimum_spanning_tree,
    minimum_weight_perfect_matching,
    odd_degree_vertices,
    shortcut_euler_tour,
    tour_cost,
    validate_metric_matrix,
)
from christofides_tsp.algorithm import brute_force_tsp_cost


FOUR_NODE_MATRIX = [
    [0, 3, 4, 5],
    [3, 0, 5, 4],
    [4, 5, 0, 3],
    [5, 4, 3, 0],
]


def assert_hamiltonian_cycle(tour, size):
    assert len(tour) == size + 1
    assert tour[0] == tour[-1]
    assert set(tour[:-1]) == set(range(size))


def test_christofides_returns_hamiltonian_cycle_within_bound():
    tour = christofides_tour(FOUR_NODE_MATRIX)
    optimum = brute_force_tsp_cost(FOUR_NODE_MATRIX)

    assert_hamiltonian_cycle(tour, 4)
    assert tour_cost(FOUR_NODE_MATRIX, tour) <= 1.5 * optimum


def test_mst_and_odd_degree_vertices():
    mst = minimum_spanning_tree(FOUR_NODE_MATRIX)

    assert mst == {(0, 1), (0, 2), (2, 3)}
    assert odd_degree_vertices(4, mst) == [1, 3]


def test_minimum_weight_perfect_matching():
    matrix = [
        [0, 1, 10, 10],
        [1, 0, 10, 10],
        [10, 10, 0, 2],
        [10, 10, 2, 0],
    ]

    assert minimum_weight_perfect_matching(matrix, [0, 1, 2, 3]) == {(0, 1), (2, 3)}


def test_shortcut_euler_tour_removes_repeated_vertices():
    assert shortcut_euler_tour([0, 1, 2, 1, 3, 0]) == [0, 1, 2, 3, 0]


def test_triangle_inequality_is_required():
    invalid = [
        [0, 1, 10],
        [1, 0, 1],
        [10, 1, 0],
    ]

    with pytest.raises(ValueError):
        validate_metric_matrix(invalid)


def test_single_vertex_tour():
    assert christofides_tour([[0]]) == [0, 0]
