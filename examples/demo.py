from critical_path import analyze_tasks


def main() -> None:
    tasks = [
        ("A", 3, []),
        ("B", 2, ["A"]),
        ("C", 4, ["A"]),
        ("D", 2, ["B", "C"]),
    ]

    analysis = analyze_tasks(tasks)
    print(f"Project duration: {analysis.project_duration}")
    print(f"Critical path: {' -> '.join(analysis.critical_path)}")
    for timing in analysis.timings:
        print(
            f"{timing.task}: ES={timing.early_start}, EF={timing.early_finish}, "
            f"LS={timing.late_start}, LF={timing.late_finish}, slack={timing.slack}"
        )


if __name__ == "__main__":
    main()
