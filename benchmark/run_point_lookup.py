from pathlib import Path

from metrics import measure_query, calculate_percentiles
from neo4j_adapter import Neo4jAdapter


IDS_FILE = Path("datasets/benchmark_ids.txt")


def load_ids():
    return [
        int(line.strip())
        for line in IDS_FILE.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]


def main():
    user_ids = load_ids()

    print(f"Loaded {len(user_ids)} benchmark IDs.")

    db = Neo4jAdapter()
    db.connect()

    print("Neo4j connected.")

    # Warm-up
    for user_id in user_ids[:10]:
        db.point_lookup(user_id)

    print("Warm-up complete.")

    # Measured queries
    latencies = []

    for user_id in user_ids:
        measurements = measure_query(
            lambda: db.point_lookup(user_id),
            iterations=1
        )

        latencies.extend(measurements)

    stats = calculate_percentiles(latencies)

    print("\nPoint Lookup Results")
    print("--------------------")
    print(f"Queries: {len(latencies)}")
    print(f"p50:     {stats['p50_ms']:.3f} ms")
    print(f"p95:     {stats['p95_ms']:.3f} ms")
    print(f"Mean:    {stats['mean_ms']:.3f} ms")
    print(f"Min:     {stats['min_ms']:.3f} ms")
    print(f"Max:     {stats['max_ms']:.3f} ms")

    db.close()


if __name__ == "__main__":
    main()