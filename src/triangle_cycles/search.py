from .matrix import Matrix, Triangle, validate_adjacency_matrix


def find_triangle_naive(matrix: Matrix) -> Triangle | None:
    """Return the first triangle found by checking every triple of vertices.

    The search uses i < j < k, so each possible triangle is considered once instead of being
    reported in every rotation and direction.
    """
    validate_adjacency_matrix(matrix)
    size = len(matrix)
    if size < 3:
        return None

    for first in range(size - 2):
        for second in range(first + 1, size - 1):
            if matrix[first][second] == 0:
                continue
            for third in range(second + 1, size):
                if matrix[first][third] == 1 and matrix[second][third] == 1:
                    return first, second, third
    return None
