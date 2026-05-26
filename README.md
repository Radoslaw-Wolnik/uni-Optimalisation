# University Combinatorial Optimization

This repository collects my university work from a combinatorial optimization course and turns the original lab folders into a branch-based learning showcase. The course focused on how hard optimization problems are modeled, why some problems are not efficiently solvable exactly, and how approximation or scheduling algorithms can still give useful answers.

The original `oryginal/` directory is kept locally as raw reference material and is intentionally ignored by Git. Each polished project lives on its own branch as a standalone Python project with documentation, examples, and tests.

## What This Repository Teaches

The labs move from graph basics to approximation algorithms and scheduling:

1. Detecting triangles in undirected graphs with adjacency matrices.
2. Building a 2-approximation for vertex cover from a maximal matching idea.
3. Approximating Steiner trees by connecting terminals through shortest paths.
4. Approximating metric traveling-salesman tours with Christofides' algorithm.
5. Finding critical paths in project schedules with Activity-on-Arrow networks.
6. Scheduling unit-time jobs on parallel machines with Hu's algorithm.

## Projects

| Branch | Project | Focus |
| --- | --- | --- |
| [`01-triangle-cycle-detection`](../../tree/01-triangle-cycle-detection) | Triangle Cycle Detection | Adjacency matrices, graph validation, triangle detection by search and matrix powers |
| [`02-vertex-cover-approximation`](../../tree/02-vertex-cover-approximation) | Vertex Cover Approximation | NP-hardness intuition, vertex covers, matchings, 2-approximation guarantees |
| [`03-steiner-tree-approximation`](../../tree/03-steiner-tree-approximation) | Steiner Tree Approximation | Terminals, shortest paths, metric closure, MST expansion, pruning |
| [`04-christofides-tsp`](../../tree/04-christofides-tsp) | Christofides TSP | Metric TSP, MSTs, odd-degree vertices, perfect matching, Euler tours, shortcutting |
| [`05-critical-path-aoa`](../../tree/05-critical-path-aoa) | Critical Path and AoA | DAG schedules, early and late times, slack, dummy activities, project duration |
| [`06-hu-tree-scheduling`](../../tree/06-hu-tree-scheduling) | Hu Tree Scheduling | Parallel-machine scheduling, unit jobs, in-trees/out-trees, height labels |

## Repository Layout

The `main` branch is intentionally small. It acts as a table of contents for the course. To inspect or run a project, switch to one of the project branches:

```powershell
git switch 04-christofides-tsp
python -m pip install -e ".[dev]"
python -m pytest
python examples/demo.py
```

Each project branch contains:

- `src/` package code with the reusable implementation.
- `tests/` automated tests for the main behavior and edge cases.
- `examples/` small runnable examples.
- `README.md` explaining the topic, learning goals, concepts, and commands.
- `pyproject.toml` with project metadata and test tooling.

## Why Branches

These labs are separate optimization topics rather than one application. Keeping each project on its own branch makes every lab easy to browse as a complete mini-repository while keeping this `main` branch readable as the course index.

## Public Profile Note

This is educational code, not a production optimization library. The goal is to make the algorithms understandable, tested, and easy to discuss. Approximation algorithms are presented with their assumptions because their guarantees only hold when the required graph or scheduling conditions are satisfied.
