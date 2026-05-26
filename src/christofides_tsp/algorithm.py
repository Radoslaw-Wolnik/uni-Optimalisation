from __future__ import annotations

from itertools import permutations
from math import inf
from typing import Sequence

Matrix = Sequence[Sequence[float]]
Edge = tuple[int, int]


def _canonical_edge(u: int, v: int) -> Edge:
    return (u, v) if u <= v else (v, u)


def validate_metric_matrix(matrix: Matrix) -> None:
    """Validate a complete symmetric distance matrix satisfying triangle inequality."""
    n = len(matrix)
    if n == 0:
        raise ValueError("Matrix must contain at least one vertex.")
    if any(len(row) != n for row in matrix):
        raise ValueError("Distance matrix must be square.")

    for i in range(n):
        if matrix[i][i] != 0:
            raise ValueError("Diagonal distances must be zero.")
        for j in range(n):
            if matrix[i][j] < 0:
                raise ValueError("Distances must be non-negative.")
            if i != j and matrix[i][j] == 0:
                raise ValueError("Metric TSP requires every distinct vertex pair to be connected.")
            if matrix[i][j] != matrix[j][i]:
                raise ValueError("Distance matrix must be symmetric.")

    for i in range(n):
        for j in range(n):
            for k in range(n):
                if matrix[i][k] > matrix[i][j] + matrix[j][k]:
                    raise ValueError(f"Triangle inequality is violated by vertices {i}, {j}, {k}.")


def minimum_spanning_tree(matrix: Matrix) -> set[Edge]:
    """Compute a minimum spanning tree of a complete graph using Kruskal's algorithm."""
    validate_metric_matrix(matrix)
    n = len(matrix)
    parent = list(range(n))
    rank = [0] * n

    def find(vertex: int) -> int:
        while parent[vertex] != vertex:
            parent[vertex] = parent[parent[vertex]]
            vertex = parent[vertex]
        return vertex

    def union(left: int, right: int) -> bool:
        root_left = find(left)
        root_right = find(right)
        if root_left == root_right:
            return False
        if rank[root_left] < rank[root_right]:
            parent[root_left] = root_right
        elif rank[root_left] > rank[root_right]:
            parent[root_right] = root_left
        else:
            parent[root_right] = root_left
            rank[root_left] += 1
        return True

    edges = sorted(
        ((matrix[i][j], i, j) for i in range(n) for j in range(i + 1, n)),
        key=lambda item: (item[0], item[1], item[2]),
    )
    tree: set[Edge] = set()
    for _, u, v in edges:
        if union(u, v):
            tree.add((u, v))
        if len(tree) == n - 1:
            break
    return tree


def odd_degree_vertices(vertex_count: int, edges: set[Edge]) -> list[int]:
    degree = [0] * vertex_count
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
    return [vertex for vertex, value in enumerate(degree) if value % 2 == 1]


def minimum_weight_perfect_matching(matrix: Matrix, vertices: Sequence[int]) -> set[Edge]:
    """Find an exact minimum-weight perfect matching by recursion.

    This is exponential, but the odd-degree set in coursework examples is small and the code is
    easier to inspect than a full blossom implementation.
    """
    if len(vertices) % 2 != 0:
        raise ValueError("A perfect matching requires an even number of vertices.")
    remaining = tuple(sorted(vertices))
    memo: dict[tuple[int, ...], tuple[float, set[Edge]]] = {}

    def solve(items: tuple[int, ...]) -> tuple[float, set[Edge]]:
        if not items:
            return 0.0, set()
        if items in memo:
            cost, matching = memo[items]
            return cost, set(matching)

        first = items[0]
        best_cost = inf
        best_matching: set[Edge] = set()
        for index in range(1, len(items)):
            second = items[index]
            rest = items[1:index] + items[index + 1 :]
            rest_cost, rest_matching = solve(rest)
            candidate_cost = matrix[first][second] + rest_cost
            if candidate_cost < best_cost:
                best_cost = candidate_cost
                best_matching = {_canonical_edge(first, second), *rest_matching}

        memo[items] = (best_cost, set(best_matching))
        return best_cost, best_matching

    return solve(remaining)[1]


def _eulerian_circuit(vertex_count: int, edges: list[Edge], start: int = 0) -> list[int]:
    adjacency: list[list[tuple[int, int]]] = [[] for _ in range(vertex_count)]
    for edge_id, (u, v) in enumerate(edges):
        adjacency[u].append((v, edge_id))
        adjacency[v].append((u, edge_id))

    used: set[int] = set()
    stack = [start]
    circuit: list[int] = []

    while stack:
        vertex = stack[-1]
        while adjacency[vertex] and adjacency[vertex][-1][1] in used:
            adjacency[vertex].pop()
        if not adjacency[vertex]:
            circuit.append(stack.pop())
            continue

        neighbor, edge_id = adjacency[vertex].pop()
        used.add(edge_id)
        stack.append(neighbor)

    if len(used) != len(edges):
        raise ValueError("The multigraph is not connected, so no Eulerian circuit was found.")
    return list(reversed(circuit))


def shortcut_euler_tour(euler_vertices: Sequence[int]) -> list[int]:
    """Remove repeated vertices from an Euler tour and close the Hamiltonian cycle."""
    if not euler_vertices:
        return []

    visited: set[int] = set()
    tour: list[int] = []
    for vertex in euler_vertices:
        if vertex not in visited:
            visited.add(vertex)
            tour.append(vertex)

    tour.append(tour[0])
    return tour


def christofides_tour(matrix: Matrix) -> list[int]:
    """Return a Christofides tour for a complete metric graph."""
    validate_metric_matrix(matrix)
    n = len(matrix)
    if n == 1:
        return [0, 0]

    mst = minimum_spanning_tree(matrix)
    odd_vertices = odd_degree_vertices(n, mst)
    matching = minimum_weight_perfect_matching(matrix, odd_vertices)
    multigraph_edges = list(mst) + list(matching)
    euler_vertices = _eulerian_circuit(n, multigraph_edges, start=0)
    return shortcut_euler_tour(euler_vertices)


def tour_cost(matrix: Matrix, tour: Sequence[int]) -> float:
    return sum(matrix[tour[index]][tour[index + 1]] for index in range(len(tour) - 1))


def brute_force_tsp_cost(matrix: Matrix) -> float:
    """Exact TSP cost for tiny test cases."""
    validate_metric_matrix(matrix)
    n = len(matrix)
    if n == 1:
        return 0.0

    best = inf
    for ordering in permutations(range(1, n)):
        tour = (0, *ordering, 0)
        best = min(best, tour_cost(matrix, tour))
    return best
