import time

from metrics import (
    measure_query,
    calculate_percentiles,
    calculate_throughput,
)


def fake_query():
    time.sleep(0.001)


latencies = measure_query(
    fake_query,
    iterations=100
)

stats = calculate_percentiles(latencies)

throughput = calculate_throughput(
    operation_count=100,
    elapsed_seconds=1
)

print("Measurements:", len(latencies))
print("p50:", stats["p50_ms"], "ms")
print("p95:", stats["p95_ms"], "ms")
print("Throughput:", throughput, "operations/sec")