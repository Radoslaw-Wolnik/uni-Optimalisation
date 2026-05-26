from itertools import combinations
from typing import Hashable, Iterable

Vertex = Hashable
Edge = tuple[Vertex, Vertex]


def _edge_key(edge: Edge) -> tuple[str, str]:
    return tuple(sorted((repr(edge[0]), repr(edge[1]))))  # type: ignore[return-value]


def normalize_edges(edges: Iterable[Edge]) -> list[Edge]:
    """Return a duplicate-free undirected edge list with deterministic ordering."""
    normalized: dict[tuple[str, str], Edge] = {}
    for u, v in edges:
        if u == v:
            raise ValueError(f"Self-loop {u!r}-{v!r} is not valid for this simple graph model.")
        key = _edge_key((u, v))
        normalized.setdefault(key, (u, v))
    return [normalized[key] for key in sorted(normalized)]


def maximal_matching(edges: Iterable[Edge]) -> set[Edge]:
    """Build a greedy maximal matching.

    A matching is a set of edges that do not share endpoints. It is maximal when no additional
    input edge can be added without breaking that rule.
    """
    chosen: set[Edge] = set()
    used_vertices: set[Vertex] = set()

    for u, v in normalize_edges(edges):
        if u in used_vertices or v in used_vertices:
            continue
        chosen.add((u, v))
        used_vertices.update((u, v))

    return chosen


def approximate_vertex_cover(edges: Iterable[Edge]) -> set[Vertex]:
    """Return a 2-approximate vertex cover for an unweighted graph."""
    cover: set[Vertex] = set()
    for u, v in maximal_matching(edges):
        cover.update((u, v))
    return cover


def is_vertex_cover(edges: Iterable[Edge], cover: Iterable[Vertex]) -> bool:
    """Check whether every edge touches at least one vertex from cover."""
    cover_set = set(cover)
    return all(u in cover_set or v in cover_set for u, v in normalize_edges(edges))


def vertices_from_edges(edges: Iterable[Edge]) -> set[Vertex]:
    vertices: set[Vertex] = set()
    for u, v in normalize_edges(edges):
        vertices.update((u, v))
    return vertices


def brute_force_min_vertex_cover(edges: Iterable[Edge]) -> set[Vertex]:
    """Find an exact minimum vertex cover for small graphs.

    This helper is exponential and exists only for tests and teaching examples.
    """
    normalized_edges = normalize_edges(edges)
    vertices = sorted(vertices_from_edges(normalized_edges), key=repr)

    for size in range(len(vertices) + 1):
        for candidate in combinations(vertices, size):
            if is_vertex_cover(normalized_edges, candidate):
                return set(candidate)

    raise RuntimeError("Every finite graph has a vertex cover, so this should be unreachable.")
