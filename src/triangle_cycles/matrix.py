from pathlib import Path
from typing import Sequence

Matrix = Sequence[Sequence[int]]
Triangle = tuple[int, int, int]


def read_adjacency_matrix(path: str | Path) -> list[list[int]]:
    """Read a whitespace-separated adjacency matrix from a text file."""
    matrix_path = Path(path)
    return [list(map(int, line.split())) for line in matrix_path.read_text().splitlines() if line.strip()]


def validate_adjacency_matrix(matrix: Matrix) -> None:
    """Validate a simple undirected graph adjacency matrix.

    The course examples use matrices with 0/1 entries, a zero diagonal, and symmetry across
    the diagonal. Violations are reported as ValueError messages so callers can explain bad
    input to the user.
    """
    size = len(matrix)
    if size == 0:
        raise ValueError("Matrix must contain at least one row.")

    if any(len(row) != size for row in matrix):
        raise ValueError("Adjacency matrix must be square.")

    for row_index, row in enumerate(matrix):
        for column_index, value in enumerate(row):
            if value not in (0, 1):
                raise ValueError(
                    f"Matrix entries must be 0 or 1, got {value!r} at ({row_index}, {column_index})."
                )

    for index in range(size):
        if matrix[index][index] != 0:
            raise ValueError("Simple graphs cannot contain self-loops on the diagonal.")

    for row in range(size):
        for column in range(row + 1, size):
            if matrix[row][column] != matrix[column][row]:
                raise ValueError("Undirected graph adjacency matrices must be symmetric.")


def is_adjacency_matrix(matrix: Matrix) -> bool:
    """Return True when the matrix is valid, False otherwise."""
    try:
        validate_adjacency_matrix(matrix)
    except ValueError:
        return False
    return True


def multiply_matrices(left: Matrix, right: Matrix) -> list[list[int]]:
    """Multiply two square matrices using the direct O(n^3) algorithm."""
    size = len(left)
    product = [[0 for _ in range(size)] for _ in range(size)]
    for row in range(size):
        for column in range(size):
            product[row][column] = sum(left[row][k] * right[k][column] for k in range(size))
    return product


def has_triangle_by_matrix_power(matrix: Matrix) -> bool:
    """Detect whether an undirected graph contains a triangle using A^2.

    In A^2, the value at (u, v) counts how many two-edge walks connect u to v. If u and v
    already share an edge and there is a two-edge walk between them, those three vertices
    form a triangle.
    """
    validate_adjacency_matrix(matrix)
    if len(matrix) < 3:
        return False

    square = multiply_matrices(matrix, matrix)
    for row in range(len(matrix)):
        for column in range(row + 1, len(matrix)):
            if matrix[row][column] == 1 and square[row][column] > 0:
                return True
    return False


def format_triangle(triangle: Triangle | None) -> str:
    """Format a 0-based triangle as friendly 1-based vertex labels."""
    if triangle is None:
        return "No triangle cycle found."
    vertices = " -- ".join(f"v{vertex + 1}" for vertex in triangle)
    return f"Triangle cycle found: {vertices} -- v{triangle[0] + 1}"
