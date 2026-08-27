import statistics
import time


def measure_query(query_function, iterations=100):
    """
    Execute a query repeatedly and return latency measurements
    in milliseconds.
    """

    latencies_ms = []

    for _ in range(iterations):
        start = time.perf_counter()

        query_function()

        end = time.perf_counter()

        latency_ms = (end - start) * 1000
        latencies_ms.append(latency_ms)

    return latencies_ms


def calculate_percentiles(latencies_ms):
    """
    Calculate p50 and p95 latency.
    """

    if not latencies_ms:
        raise ValueError("No latency measurements provided.")

    sorted_latencies = sorted(latencies_ms)

    p50 = statistics.quantiles(
        sorted_latencies,
        n=100,
        method="inclusive"
    )[49]

    p95 = statistics.quantiles(
        sorted_latencies,
        n=100,
        method="inclusive"
    )[94]

    return {
        "p50_ms": p50,
        "p95_ms": p95,
        "min_ms": min(sorted_latencies),
        "max_ms": max(sorted_latencies),
        "mean_ms": statistics.mean(sorted_latencies),
    }


def calculate_throughput(operation_count, elapsed_seconds):
    """
    Calculate operations per second.
    """

    if elapsed_seconds <= 0:
        raise ValueError(
            "Elapsed time must be greater than zero."
        )

    return operation_count / elapsed_seconds


def measure_with_timer(function):
    """
    Measure total wall-clock execution time.
    """

    start = time.perf_counter()

    result = function()

    end = time.perf_counter()

    elapsed_seconds = end - start

    return result, elapsed_seconds