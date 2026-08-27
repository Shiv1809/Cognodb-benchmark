import json
from pathlib import Path

from metrics import measure_query, calculate_percentiles

from neo4j_adapter import Neo4jAdapter
from memgraph_adapter import MemgraphAdapter
from arangodb_adapter import ArangoDBAdapter
from falkordb_adapter import FalkorDBAdapter
from cognodb_adapter import CognoDBAdapter


IDS_FILE = Path("datasets/benchmark_ids.txt")
RESULTS_FILE = Path("results/point_lookup.json")


ITERATIONS_PER_ID = 10
WARMUP_PER_ID = 2


DATABASES = {
    "CognoDB": CognoDBAdapter,
    "Neo4j": Neo4jAdapter,
    "Memgraph": MemgraphAdapter,
    "ArangoDB": ArangoDBAdapter,
    "FalkorDB": FalkorDBAdapter,
}


def load_ids():
    return [
        int(line.strip())
        for line in IDS_FILE.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]


def benchmark_database(name, adapter_class, user_ids):

    print()
    print("=" * 50)
    print(f"Benchmarking {name}")
    print("=" * 50)

    db = adapter_class()
    db.connect()

    print("Connected.")

    # Warm-up
    for user_id in user_ids:
        for _ in range(WARMUP_PER_ID):
            db.point_lookup(user_id)

    print("Warm-up complete.")

    # Measured queries
    latencies = []

    for user_id in user_ids:
        measurements = measure_query(
            lambda uid=user_id: db.point_lookup(uid),
            iterations=ITERATIONS_PER_ID
        )

        latencies.extend(measurements)

    stats = calculate_percentiles(latencies)

    result = {
        "database": name,
        "workload": "point_lookup",
        "queries": len(latencies),
        "warmup_per_id": WARMUP_PER_ID,
        "iterations_per_id": ITERATIONS_PER_ID,
        "p50_ms": stats["p50_ms"],
        "p95_ms": stats["p95_ms"],
        "mean_ms": stats["mean_ms"],
        "min_ms": stats["min_ms"],
        "max_ms": stats["max_ms"],
    }

    db.close()

    print(
        f"p50:  {result['p50_ms']:.3f} ms"
    )
    print(
        f"p95:  {result['p95_ms']:.3f} ms"
    )
    print(
        f"mean: {result['mean_ms']:.3f} ms"
    )

    return result


def main():

    user_ids = load_ids()

    print(
        f"Loaded {len(user_ids)} benchmark IDs."
    )

    RESULTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    for name, adapter_class in DATABASES.items():

        result = benchmark_database(
            name,
            adapter_class,
            user_ids
        )

        results.append(result)

    RESULTS_FILE.write_text(
        json.dumps(
            results,
            indent=2
        ),
        encoding="utf-8"
    )

    print()
    print("=" * 50)
    print("Benchmark complete.")
    print("=" * 50)

    print(
        f"Results saved to: {RESULTS_FILE}"
    )


if __name__ == "__main__":
    main()