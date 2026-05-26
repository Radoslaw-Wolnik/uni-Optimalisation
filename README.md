# Vertex Cover Approximation

This project implements the classic 2-approximation algorithm for the unweighted vertex cover problem. It is a good first example of how optimization changes when an exact answer is too expensive: instead of always finding the smallest possible cover, we find a cover that is guaranteed to be no more than twice as large as optimal.

## What You Learn

- What a vertex cover is and why it matters.
- Why vertex cover is a difficult optimization problem in general.
- How a greedy maximal matching leads to a simple approximation algorithm.
- What an approximation ratio means.
- How to test an approximation algorithm with small exact examples.

## Important Concepts

A **vertex cover** is a set of vertices that touches every edge in a graph. If every road in a network has at least one selected endpoint, the selected endpoints form a vertex cover.

An **optimal vertex cover** is the smallest possible cover. Finding it exactly is NP-hard, which means no known algorithm solves every input efficiently as the graph grows.

A **matching** is a set of edges that do not share endpoints. A **maximal matching** is a matching where no more edges can be added without reusing a vertex. It does not have to be the largest matching; it only has to be impossible to extend greedily.

The **2-approximation** works by taking both endpoints of every edge in a maximal matching. Every matched edge needs at least one endpoint in any valid cover, so the optimal cover has size at least the number of matched edges. This algorithm picks exactly two endpoints per matched edge, which gives the bound.

An **approximation ratio** compares an algorithm's answer with the optimal answer. For a minimization problem, a 2-approximation means:

```text
algorithm_cost <= 2 * optimal_cost
```

## Repository Layout

```text
src/vertex_cover/   Reusable approximation code
tests/              Unit tests and exact checks on small graphs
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
from vertex_cover import approximate_vertex_cover, is_vertex_cover

edges = [("A", "B"), ("A", "C"), ("B", "C"), ("C", "D")]
cover = approximate_vertex_cover(edges)

assert is_vertex_cover(edges, cover)
```

## Implementation Notes

The main implementation uses plain Python edges like `("A", "B")`, so the idea is visible without requiring NetworkX. The branch also includes `brute_force_min_vertex_cover`, but that helper is intentionally exponential and should only be used for small tests or teaching examples.
