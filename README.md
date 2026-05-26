# Steiner Tree Approximation

This project implements a 2-approximation workflow for the graph Steiner tree problem. A Steiner tree connects a required set of terminal vertices as cheaply as possible, while allowing extra non-terminal vertices when they make the connection cheaper.

This is a classic network-design problem: terminals can be cities, routers, or important points in a circuit, and Steiner vertices are intermediate connection points.

## What You Learn

- Why the Steiner tree problem is harder than a normal minimum spanning tree.
- How shortest paths turn the original graph into a complete graph on terminals.
- How a minimum spanning tree on the terminal graph chooses the main connections.
- How the terminal MST is expanded back into real graph paths.
- Why approximation algorithms are useful when exact optimization is expensive.

## Important Concepts

A **terminal** is a vertex that must appear in the final connected structure.

A **Steiner vertex** is an optional vertex. It is not required by the input, but the algorithm may use it to connect terminals more cheaply.

A **Steiner tree** is a connected, acyclic subgraph that includes all terminals and may include extra Steiner vertices.

A **shortest path** is the cheapest route between two vertices. This project uses Dijkstra's algorithm, so edge weights must be non-negative.

The **metric closure** is a complete graph on only the terminals. Each terminal pair receives an edge whose weight is the shortest-path distance between those terminals in the original graph.

A **minimum spanning tree** connects all vertices in a graph with minimum total edge cost. In this approximation, the MST is first found on the terminal metric closure, then expanded back into original graph paths.

## Repository Layout

```text
src/steiner_tree/   Dijkstra, metric closure, MST, and approximation code
tests/              Unit tests for paths, MSTs, validation, and the final tree
examples/demo.py    Small runnable example
```

## Run It

```powershell
python -m pip install -e ".[dev]"
python -m pytest
python examples/demo.py
```

## Example

```python
from steiner_tree import approximate_steiner_tree, build_graph

graph = build_graph([
    ("A", "B", 2),
    ("A", "D", 1),
    ("B", "C", 3),
    ("D", "E", 3),
    ("C", "E", 5),
])

result = approximate_steiner_tree(graph, terminals=["A", "C", "E"])
print(result.edges, result.cost)
```

## Implementation Notes

The original lab used adjacency matrices. This branch uses an adjacency-dictionary graph because it makes sparse weighted graphs easier to read and avoids carrying many zero entries.

The final implementation follows the teaching version of the KMB idea:

1. Compute shortest paths between terminals.
2. Build the metric closure on terminals.
3. Find an MST of the closure.
4. Expand closure edges back into original shortest paths.
5. Run an MST on the expanded subgraph and prune non-terminal leaves.

The exact Steiner tree problem is NP-hard, so this branch focuses on a clear approximation workflow rather than exhaustive search.
