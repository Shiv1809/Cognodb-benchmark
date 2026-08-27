import time


def measure_load(load_function):
    """
    Measure total wall-clock time for a database load.
    """

    start = time.perf_counter()

    result = load_function()

    end = time.perf_counter()

    elapsed_seconds = end - start

    return result, elapsed_seconds


def calculate_load_metrics(
    nodes,
    relationships,
    elapsed_seconds
):
    if elapsed_seconds <= 0:
        raise ValueError(
            "Elapsed time must be greater than zero."
        )

    return {
        "nodes": nodes,
        "relationships": relationships,
        "elapsed_seconds": elapsed_seconds,
        "nodes_per_second": (
            nodes / elapsed_seconds
        ),
        "relationships_per_second": (
            relationships / elapsed_seconds
        ),
    }