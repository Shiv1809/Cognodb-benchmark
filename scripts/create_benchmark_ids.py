import csv
from pathlib import Path


NODES_FILE = Path("datasets/nodes.csv")
OUTPUT_FILE = Path("datasets/benchmark_ids.txt")

SAMPLE_SIZE = 100


def main():
    ids = []

    with NODES_FILE.open(
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            ids.append(int(row["id"]))

    if len(ids) < SAMPLE_SIZE:
        raise RuntimeError(
            "Dataset contains fewer than 100 nodes."
        )

    # Deterministic selection:
    # take evenly spaced IDs from the sorted node list.
    step = len(ids) / SAMPLE_SIZE

    selected = [
        ids[int(i * step)]
        for i in range(SAMPLE_SIZE)
    ]

    OUTPUT_FILE.write_text(
        "\n".join(map(str, selected)) + "\n",
        encoding="utf-8"
    )

    print(
        f"Created {len(selected)} benchmark IDs."
    )
    print(
        f"Output: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()