from steiner_tree import approximate_steiner_tree, build_graph


def main() -> None:
    graph = build_graph(
        [
            ("A", "B", 2),
            ("A", "D", 1),
            ("B", "C", 3),
            ("B", "D", 2),
            ("C", "D", 4),
            ("C", "E", 5),
            ("D", "E", 3),
        ]
    )

    result = approximate_steiner_tree(graph, terminals=["A", "C", "E"])

    print(f"Steiner vertices: {sorted(result.vertices)}")
    print(f"Steiner edges: {sorted(result.edges)}")
    print(f"Approximate cost: {result.cost:g}")


if __name__ == "__main__":
    main()
