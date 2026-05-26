from vertex_cover import approximate_vertex_cover, brute_force_min_vertex_cover, is_vertex_cover


def main() -> None:
    edges = [
        ("A", "B"),
        ("A", "C"),
        ("B", "C"),
        ("C", "D"),
        ("D", "E"),
    ]

    cover = approximate_vertex_cover(edges)
    optimal = brute_force_min_vertex_cover(edges)

    print(f"Approximate cover: {sorted(cover)}")
    print(f"Exact cover for this tiny example: {sorted(optimal)}")
    print(f"Covers every edge: {is_vertex_cover(edges, cover)}")


if __name__ == "__main__":
    main()
