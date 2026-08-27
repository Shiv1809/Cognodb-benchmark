import json
from pathlib import Path

from metrics import measure_query, calculate_percentiles

from neo4j_adapter import Neo4jAdapter
from memgraph_adapter import MemgraphAdapter
from arangodb_adapter import ArangoDBAdapter
from falkordb_adapter import FalkorDBAdapter
from cognodb_adapter import CognoDBAdapter


RESULTS_FILE = Path("results/aggregation.json")

ITERATIONS = 100
WARMUP_ITERATIONS = 10


DATABASES = {
    "CognoDB": CognoDBAdapter,
    "Neo4j": Neo4jAdapter,
    "Memgraph": MemgraphAdapter,
    "ArangoDB": ArangoDBAdapter,
    "FalkorDB": FalkorDBAdapter,
}


def benchmark_database(name, adapter_class):

    print()
    print("=" * 50)
    print(f"Benchmarking {name}")
    print("=" * 50)

    db = adapter_class()
    db.connect()

    print("Connected.")

    # Warm-up
    for _ in range(WARMUP_ITERATIONS):
        db.aggregation()

    print("Warm-up complete.")

    # Measured queries
    latencies = measure_query(
        db.aggregation,
        iterations=ITERATIONS
    )

    stats = calculate_percentiles(latencies)

    result = {
        "database": name,
        "workload": "aggregation",
        "queries": len(latencies),
        "warmup_iterations": WARMUP_ITERATIONS,
        "p50_ms": stats["p50_ms"],
        "p95_ms": stats["p95_ms"],
        "mean_ms": stats["mean_ms"],
        "min_ms": stats["min_ms"],
        "max_ms": stats["max_ms"],
    }

    db.close()

    print(f"p50:  {result['p50_ms']:.3f} ms")
    print(f"p95:  {result['p95_ms']:.3f} ms")
    print(f"mean: {result['mean_ms']:.3f} ms")

    return result


def main():

    RESULTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    for name, adapter_class in DATABASES.items():

        result = benchmark_database(
            name,
            adapter_class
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
    print("Aggregation benchmark complete.")
    print("=" * 50)

    print(
        f"Results saved to: {RESULTS_FILE}"
    )


if __name__ == "__main__":
    main()