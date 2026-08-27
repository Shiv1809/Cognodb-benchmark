import csv
import gzip
from pathlib import Path

SOURCE = Path("datasets/Wiki-Vote.txt.gz")
NODES = Path("datasets/nodes.csv")
RELATIONSHIPS = Path("datasets/relationships.csv")


def prepare_dataset():
    nodes = set()
    relationships = []

    with gzip.open(SOURCE, "rt", encoding="utf-8") as file:
        for line in file:

            if line.startswith("#") or not line.strip():
                continue

            source, target = map(int, line.split())

            nodes.add(source)
            nodes.add(target)

            relationships.append((source, target))

    # Write nodes
    with NODES.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["id"])

        for node_id in sorted(nodes):
            writer.writerow([node_id])

    # Write relationships
    with RELATIONSHIPS.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["source", "target"])

        for source, target in relationships:
            writer.writerow([source, target])

    print("Canonical dataset created.")
    print(f"Nodes: {len(nodes):,}")
    print(f"Relationships: {len(relationships):,}")
    print(f"Node file: {NODES}")
    print(f"Relationship file: {RELATIONSHIPS}")


if __name__ == "__main__":
    prepare_dataset()