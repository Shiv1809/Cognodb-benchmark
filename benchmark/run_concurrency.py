import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from neo4j_adapter import Neo4jAdapter
from memgraph_adapter import MemgraphAdapter
from arangodb_adapter import ArangoDBAdapter
from falkordb_adapter import FalkorDBAdapter
from cognodb_adapter import CognoDBAdapter


IDS_FILE = Path("datasets/benchmark_ids.txt")
RESULTS_FILE = Path("results/concurrency.json")

CLIENT_LEVELS = [1, 10, 40]

QUERIES_PER_CLIENT = 100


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


def worker(adapter_class, user_ids, queries):

    db = adapter_class()
    db.connect()

    latencies = []

    try:

        for i in range(queries):

            user_id = user_ids[i % len(user_ids)]

            start = time.perf_counter()

            db.point_lookup(user_id)

            end = time.perf_counter()

            latencies.append(
                (end - start) * 1000
            )

    finally:

        db.close()

    return latencies


def percentile(values, percentile):

    values = sorted(values)

    if not values:
        return 0.0

    index = (
        (len(values) - 1)
        * percentile
        / 100
    )

    lower = int(index)
    upper = min(
        lower + 1,
        len(values) - 1
    )

    weight = index - lower

    return (
        values[lower]
        * (1 - weight)
        + values[upper]
        * weight
    )


def benchmark_database(
    name,
    adapter_class,
    user_ids
):

    print()
    print("=" * 50)
    print(f"Benchmarking {name}")
    print("=" * 50)

    database_results = []

    for clients in CLIENT_LEVELS:

        total_queries = (
            clients
            * QUERIES_PER_CLIENT
        )

        print()
        print(
            f"Clients: {clients}"
        )

        start_time = time.perf_counter()

        with ThreadPoolExecutor(
            max_workers=clients
        ) as executor:

            futures = [
                executor.submit(
                    worker,
                    adapter_class,
                    user_ids,
                    QUERIES_PER_CLIENT
                )
                for _ in range(clients)
            ]

            all_latencies = []

            for future in futures:
                all_latencies.extend(
                    future.result()
                )

        end_time = time.perf_counter()

        elapsed = (
            end_time - start_time
        )

        throughput = (
            total_queries / elapsed
        )

        p50 = percentile(
            all_latencies,
            50
        )

        p95 = percentile(
            all_latencies,
            95
        )

        result = {
            "database": name,
            "clients": clients,
            "queries": total_queries,
            "elapsed_seconds": elapsed,
            "throughput_qps": throughput,
            "p50_ms": p50,
            "p95_ms": p95,
        }

        database_results.append(result)

        print(
            f"Queries: {total_queries}"
        )

        print(
            f"Throughput: "
            f"{throughput:.2f} QPS"
        )

        print(
            f"p50: "
            f"{p50:.3f} ms"
        )

        print(
            f"p95: "
            f"{p95:.3f} ms"
        )

    return database_results


def main():

    user_ids = load_ids()

    print(
        f"Loaded {len(user_ids)} benchmark IDs."
    )

    RESULTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    all_results = []

    for name, adapter_class in DATABASES.items():

        results = benchmark_database(
            name,
            adapter_class,
            user_ids
        )

        all_results.extend(results)

    RESULTS_FILE.write_text(
        json.dumps(
            all_results,
            indent=2
        ),
        encoding="utf-8"
    )

    print()
    print("=" * 50)
    print("Concurrency benchmark complete.")
    print("=" * 50)

    print(
        f"Results saved to: {RESULTS_FILE}"
    )


if __name__ == "__main__":
    main()