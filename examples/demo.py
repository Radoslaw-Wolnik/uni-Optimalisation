from christofides_tsp import christofides_tour, tour_cost


def main() -> None:
    matrix = [
        [0, 3, 4, 5],
        [3, 0, 5, 4],
        [4, 5, 0, 3],
        [5, 4, 3, 0],
    ]

    tour = christofides_tour(matrix)
    print(f"Tour: {tour}")
    print(f"Cost: {tour_cost(matrix, tour):g}")


if __name__ == "__main__":
    main()
