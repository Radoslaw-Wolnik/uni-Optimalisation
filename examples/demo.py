from hu_scheduling import graph_from_edges, hu_schedule


def main() -> None:
    graph = graph_from_edges(
        [("A", "B"), ("A", "C"), ("B", "D"), ("C", "E")],
        direction="out",
    )

    schedule = hu_schedule(graph, machines=2)
    print(f"Height labels: {schedule.labels}")
    print(f"Makespan: {schedule.makespan}")
    for slot in schedule.slots:
        print(f"t={slot.time}: {', '.join(slot.jobs)}")


if __name__ == "__main__":
    main()
