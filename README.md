# Christofides TSP

This project implements Christofides' algorithm for the metric traveling-salesman problem. The traveling-salesman problem asks for the cheapest cycle that visits every vertex exactly once and returns to the start.

For general inputs, TSP is very hard. Christofides' algorithm is important because it gives a guaranteed 1.5-approximation for metric TSP, where all distances obey the triangle inequality.

## What You Learn

- What makes the traveling-salesman problem difficult.
- Why Christofides requires a complete metric graph.
- How minimum spanning trees give a cheap connected backbone.
- Why odd-degree vertices need to be paired.
- How perfect matching, Euler circuits, and shortcutting combine into a TSP tour.
- What a 1.5-approximation guarantee means.

## Important Concepts

A **Hamiltonian cycle** visits every vertex exactly once and then returns to the starting vertex. A TSP tour is a Hamiltonian cycle with a cost.

A **metric graph** is a complete weighted graph where distances satisfy the triangle inequality:

```text
distance(a, c) <= distance(a, b) + distance(b, c)
```

This condition matters because Christofides shortcuts repeated vertices in an Euler tour. The triangle inequality guarantees that shortcutting cannot make the tour more expensive.

A **minimum spanning tree** connects all vertices as cheaply as possible without cycles. Its cost is always no more than the optimal TSP tour, because removing one edge from any TSP tour leaves a spanning tree.

A **perfect matching** pairs vertices so each selected vertex appears in exactly one pair. Christofides finds a minimum-weight perfect matching on the odd-degree vertices of the MST.

An **Eulerian circuit** traverses every edge of a graph exactly once. After adding the matching to the MST, every vertex has even degree, so an Eulerian circuit exists.

## Repository Layout

```text
src/christofides_tsp/   Christofides implementation and helpers
tests/                  Metric validation, MST, matching, and tour tests
examples/demo.py        Small runnable example
```

## Run It

```powershell
python -m pip install -e ".[dev]"
python -m pytest
python examples/demo.py
```

## Example

```python
from christofides_tsp import christofides_tour, tour_cost

matrix = [
    [0, 3, 4, 5],
    [3, 0, 5, 4],
    [4, 5, 0, 3],
    [5, 4, 3, 0],
]

tour = christofides_tour(matrix)
print(tour, tour_cost(matrix, tour))
```

## Implementation Notes

The original lab used NetworkX for graph operations. This branch implements the core steps directly:

1. Validate the input as a complete metric distance matrix.
2. Build an MST with Kruskal's algorithm.
3. Find odd-degree MST vertices.
4. Compute an exact minimum-weight perfect matching for the odd set.
5. Build an Eulerian multigraph.
6. Shortcut the Eulerian circuit into a Hamiltonian cycle.

The matching implementation is exponential and intended for clear coursework-scale examples. Production Christofides implementations normally use a Blossom-style matching algorithm.
