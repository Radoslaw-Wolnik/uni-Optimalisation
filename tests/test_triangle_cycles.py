import pytest

from triangle_cycles import (
    find_triangle_naive,
    format_triangle,
    has_triangle_by_matrix_power,
    is_adjacency_matrix,
    validate_adjacency_matrix,
)


TRIANGLE_GRAPH = [
    [0, 1, 1, 0],
    [1, 0, 1, 1],
    [1, 1, 0, 0],
    [0, 1, 0, 0],
]

TREE_GRAPH = [
    [0, 1, 0, 0],
    [1, 0, 1, 1],
    [0, 1, 0, 0],
    [0, 1, 0, 0],
]


def test_naive_finds_triangle_once():
    assert find_triangle_naive(TRIANGLE_GRAPH) == (0, 1, 2)


def test_naive_returns_none_for_graph_without_triangle():
    assert find_triangle_naive(TREE_GRAPH) is None


def test_matrix_power_detection_agrees_with_search():
    assert has_triangle_by_matrix_power(TRIANGLE_GRAPH) is True
    assert has_triangle_by_matrix_power(TREE_GRAPH) is False


def test_small_graph_cannot_have_triangle():
    matrix = [
        [0, 1],
        [1, 0],
    ]

    assert find_triangle_naive(matrix) is None
    assert has_triangle_by_matrix_power(matrix) is False


@pytest.mark.parametrize(
    "matrix",
    [
        [[0, 1, 0]],
        [[0, 2], [2, 0]],
        [[1, 0], [0, 0]],
        [[0, 1], [0, 0]],
    ],
)
def test_invalid_adjacency_matrices_are_rejected(matrix):
    assert is_adjacency_matrix(matrix) is False
    with pytest.raises(ValueError):
        validate_adjacency_matrix(matrix)


def test_format_triangle_uses_human_vertex_numbers():
    assert format_triangle((0, 1, 2)) == "Triangle cycle found: v1 -- v2 -- v3 -- v1"
    assert format_triangle(None) == "No triangle cycle found."
