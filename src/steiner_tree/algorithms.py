from __future__ import annotations

from dataclasses import dataclass
from heapq import heappop, heappush
from math import inf
from typing import Hashable, Iterable

Vertex = Hashable
WeightedEdge = tuple[Vertex, Vertex, float]
Graph = dict[Vertex, dict[Vertex, float]]
SimpleEdge = tuple[Vertex, Vertex]


@dataclass(frozen=True)
class SteinerTreeResult:
    """Result of the approximation algorithm."""

    edges: set[SimpleEdge]
    vertices: set[Vertex]
    cost: float


def _canonical_edge(u: Vertex, v: Vertex) -> SimpleEdge:
    return (u, v) if repr(u) <= repr(v) else (v, u)


def build_graph(edges: Iterable[WeightedEdge]) -> Graph:
    """Build an undirected weighted graph from edge triples."""
    graph: Graph = {}
    for u, v, weight in edges:
        if u == v:
            raise ValueError("Self-loops are not supported.")
        if weight < 0:
            raise ValueError("Dijkstra's algorithm requires non-negative edge weights.")
        graph.setdefault(u, {})[v] = float(weight)
        graph.setdefault(v, {})[u] = float(weight)
    return graph


def dijkstra(graph: Graph, source: Vertex) -> tuple[dict[Vertex, float], dict[Vertex, Vertex | None]]:
    """Compute shortest-path distances and predecessors from one source."""
    if source not in graph:
        raise ValueError(f"Unknown source vertex {source!r}.")

    distances = {vertex: inf for vertex in graph}
    previous: dict[Vertex, Vertex | None] = {vertex: None for vertex in graph}
    distances[source] = 0.0
    queue: list[tuple[float, str, Vertex]] = [(0.0, repr(source), source)]

    while queue:
        distance, _, vertex = heappop(queue)
        if distance > distances[vertex]:
            continue

        for neighbor, weight in graph[vertex].items():
            candidate = distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                previous[neighbor] = vertex
                heappush(queue, (candidate, repr(neighbor), neighbor))

    return distances, previous


def reconstruct_path(previous: dict[Vertex, Vertex | None], source: Vertex, target: Vertex) -> list[Vertex]:
    """Reconstruct a path from Dijkstra predecessor links."""
    path: list[Vertex] = []
    current: Vertex | None = target
    while current is not None:
        path.append(current)
        if current == source:
            break
        current = previous.get(current)

    path.reverse()
    return path if path and path[0] == source else []


def metric_closure(
    graph: Graph, terminals: Iterable[Vertex]
) -> tuple[list[WeightedEdge], dict[SimpleEdge, list[Vertex]]]:
    """Connect every terminal pair by shortest-path distance."""
    terminal_list = list(dict.fromkeys(terminals))
    missing = [terminal for terminal in terminal_list if terminal not in graph]
    if missing:
        raise ValueError(f"Unknown terminal vertices: {missing!r}.")

    closure_edges: list[WeightedEdge] = []
    paths: dict[SimpleEdge, list[Vertex]] = {}

    for index, source in enumerate(terminal_list):
        distances, previous = dijkstra(graph, source)
        for target in terminal_list[index + 1 :]:
            if distances[target] == inf:
                raise ValueError(f"Terminal {target!r} is unreachable from {source!r}.")
            edge = _canonical_edge(source, target)
            closure_edges.append((source, target, distances[target]))
            paths[edge] = reconstruct_path(previous, source, target)

    return closure_edges, paths


def minimum_spanning_tree(vertices: Iterable[Vertex], edges: Iterable[WeightedEdge]) -> set[SimpleEdge]:
    """Compute an undirected MST with Kruskal's algorithm."""
    vertex_list = list(dict.fromkeys(vertices))
    parent = {vertex: vertex for vertex in vertex_list}
    rank = {vertex: 0 for vertex in vertex_list}

    def find(vertex: Vertex) -> Vertex:
        while parent[vertex] != vertex:
            parent[vertex] = parent[parent[vertex]]
            vertex = parent[vertex]
        return vertex

    def union(left: Vertex, right: Vertex) -> bool:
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

    tree: set[SimpleEdge] = set()
    sorted_edges = sorted(edges, key=lambda edge: (edge[2], repr(edge[0]), repr(edge[1])))
    for u, v, _ in sorted_edges:
        if union(u, v):
            tree.add(_canonical_edge(u, v))
        if len(tree) == max(0, len(vertex_list) - 1):
            break

    if len(tree) != max(0, len(vertex_list) - 1):
        raise ValueError("The graph is disconnected, so no spanning tree exists.")
    return tree


def _subgraph_edges_from_paths(graph: Graph, paths: Iterable[list[Vertex]]) -> set[WeightedEdge]:
    edges: dict[SimpleEdge, WeightedEdge] = {}
    for path in paths:
        for u, v in zip(path, path[1:]):
            edge = _canonical_edge(u, v)
            edges[edge] = (edge[0], edge[1], graph[u][v])
    return set(edges.values())


def _prune_non_terminal_leaves(edges: set[SimpleEdge], terminals: set[Vertex]) -> set[SimpleEdge]:
    adjacency: dict[Vertex, set[Vertex]] = {}
    for u, v in edges:
        adjacency.setdefault(u, set()).add(v)
        adjacency.setdefault(v, set()).add(u)

    changed = True
    while changed:
        changed = False
        leaves = [vertex for vertex, neighbors in adjacency.items() if len(neighbors) == 1 and vertex not in terminals]
        for leaf in leaves:
            if leaf not in adjacency or not adjacency[leaf]:
                continue
            neighbor = next(iter(adjacency[leaf]))
            adjacency[neighbor].remove(leaf)
            del adjacency[leaf]
            changed = True

    pruned: set[SimpleEdge] = set()
    for u, neighbors in adjacency.items():
        for v in neighbors:
            pruned.add(_canonical_edge(u, v))
    return pruned


def _edge_cost(graph: Graph, edge: SimpleEdge) -> float:
    u, v = edge
    return graph[u][v]


def approximate_steiner_tree(graph: Graph, terminals: Iterable[Vertex]) -> SteinerTreeResult:
    """Approximate a Steiner tree using metric closure and MST expansion."""
    terminal_set = set(terminals)
    if not terminal_set:
        return SteinerTreeResult(edges=set(), vertices=set(), cost=0.0)
    if len(terminal_set) == 1:
        return SteinerTreeResult(edges=set(), vertices=set(terminal_set), cost=0.0)

    closure_edges, shortest_paths = metric_closure(graph, terminal_set)
    closure_tree = minimum_spanning_tree(terminal_set, closure_edges)
    expanded_paths = [shortest_paths[_canonical_edge(u, v)] for u, v in closure_tree]
    expanded_edges = _subgraph_edges_from_paths(graph, expanded_paths)
    expanded_vertices = {vertex for edge in expanded_edges for vertex in edge[:2]}

    mst_edges = minimum_spanning_tree(expanded_vertices, expanded_edges)
    pruned_edges = _prune_non_terminal_leaves(mst_edges, terminal_set)
    result_vertices = terminal_set | {vertex for edge in pruned_edges for vertex in edge}
    total_cost = sum(_edge_cost(graph, edge) for edge in pruned_edges)

    return SteinerTreeResult(edges=pruned_edges, vertices=result_vertices, cost=total_cost)
