# Triangle Cycle Detection

This project studies a small but useful graph question: does an undirected graph contain a triangle? A triangle is a cycle of length three, meaning three vertices are all connected to each other.

The original lab compared a direct search through the adjacency matrix with a matrix-multiplication idea. This cleaned version keeps both approaches, adds validation, and makes the behavior testable.

## What You Learn

- How an undirected graph can be represented as an adjacency matrix.
- What a simple cycle is and why a triangle is the smallest possible cycle in a simple graph.
- How brute-force search checks triples of vertices.
- How the square of an adjacency matrix counts two-edge walks.
- Why input validation matters before running graph algorithms.

## Important Concepts

An **adjacency matrix** is a table where `matrix[u][v]` is `1` when vertices `u` and `v` share an edge, and `0` otherwise. For an undirected graph, the matrix must be symmetric because edge `u-v` is the same as edge `v-u`.

A **simple graph** has no self-loops and no duplicate edges. In the matrix, that means the diagonal must contain only zeroes.

A **triangle** is a group of three vertices where every pair is connected. If the vertices are `A`, `B`, and `C`, the graph contains edges `A-B`, `B-C`, and `A-C`.

A **matrix square** `A^2` has a nice graph meaning: entry `(u, v)` counts how many paths of length two go from `u` to `v`. If `u` and `v` are also directly connected, then the middle vertex from one of those two-edge paths completes a triangle.

## Repository Layout

```text
src/triangle_cycles/   Reusable triangle-detection code
tests/                 Automated behavior and validation tests
examples/demo.py       Small runnable example
sample-data/           Text adjacency matrices for manual experiments
```

## Run It

```powershell
python -m pip install -e ".[dev]"
python -m pytest
python examples/demo.py
```

## Example

```python
from triangle_cycles import find_triangle_naive, has_triangle_by_matrix_power

graph = [
    [0, 1, 1],
    [1, 0, 1],
    [1, 1, 0],
]

assert find_triangle_naive(graph) == (0, 1, 2)
assert has_triangle_by_matrix_power(graph) is True
```

## Implementation Notes

`find_triangle_naive` checks every ordered triple only once by using `i < j < k`. That keeps the result readable and avoids reporting the same triangle in multiple rotations.

`has_triangle_by_matrix_power` uses plain Python matrix multiplication instead of NumPy. The algorithm is still `O(n^3)`, but the branch stays dependency-light and easier to inspect line by line.
