import gzip
from pathlib import Path

DATASET = Path("datasets/Wiki-Vote.txt.gz")


def main():
    nodes = set()
    relationships = 0
    malformed = 0

    with gzip.open(DATASET, "rt", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            # Ignore SNAP comments/header lines
            if line.startswith("#") or not line.strip():
                continue

            parts = line.split()

            if len(parts) != 2:
                malformed += 1
                continue

            source, target = map(int, parts)

            nodes.add(source)
            nodes.add(target)
            relationships += 1

    print("Dataset validation complete.")
    print(f"Nodes: {len(nodes):,}")
    print(f"Relationships: {relationships:,}")
    print(f"Malformed lines: {malformed:,}")


if __name__ == "__main__":
    main()