from triangle_cycles import find_triangle_naive, format_triangle, has_triangle_by_matrix_power


def main() -> None:
    graph = [
        [0, 1, 1, 0],
        [1, 0, 1, 1],
        [1, 1, 0, 0],
        [0, 1, 0, 0],
    ]

    triangle = find_triangle_naive(graph)
    print(format_triangle(triangle))
    print(f"Matrix-power detector agrees: {has_triangle_by_matrix_power(graph)}")


if __name__ == "__main__":
    main()
