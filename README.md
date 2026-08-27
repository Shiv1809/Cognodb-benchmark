# CognoDB Graph Database Benchmark

## 1. Overview

This project benchmarks **CognoDB** against four graph/database systems:

* CognoDB
* Neo4j
* Memgraph
* ArangoDB
* FalkorDB

The benchmark evaluates database behavior across:

1. Point lookups
2. 1-hop graph traversal
3. 2-hop graph traversal
4. 3-hop graph traversal
5. Aggregation queries
6. Data-loading performance
7. Concurrent point-lookup workloads

The objective is to provide a reproducible comparison under the same dataset and local benchmark environment.

---

# 2. Dataset

The benchmark uses a canonicalized Wiki-Vote graph dataset.

| Property      |       Value |
| ------------- | ----------: |
| Nodes         |   **7,115** |
| Relationships | **103,689** |
| Benchmark IDs |     **100** |

The dataset was validated before loading:

```text
Nodes: 7,115
Relationships: 103,689
Malformed lines: 0
```

The same canonical dataset was subsequently loaded into all five systems.

All five databases successfully contained exactly **7,115 nodes and 103,689 relationships** after loading. 

---

# 3. Benchmark Environment

The benchmark was executed locally using Dockerized database instances.

The observed host configuration during the experiment was:

```text
CPUs: 12
Memory available to benchmark environment: approximately 3.94 GB
```

The database containers were configured with approximately:

```text
Memory limit: 3.671 GiB
```

The benchmark therefore compares the systems under the same local resource-constrained environment used during the experiment.

> **Important:** Exact CPU model, operating-system version, Docker version, database image versions, and detailed configuration parameters should be added here if they are required by the assignment specification. They were not contained in the consolidated result file, so they should not be invented.

---

# 4. Systems Tested

| System       |              Role                            |
| ------------ | -------------------------------------------- |
| **CognoDB**  | System under evaluation                      |
| **Neo4j**    | Graph database baseline                      |
| **Memgraph** | Graph database baseline                      |
| **ArangoDB** | Multi-model database with graph capabilities |
| **FalkorDB** | Redis-based graph database                   |

Each system was loaded with the same logical graph dataset.

---

# 5. Benchmark Methodology

## 5.1 Dataset loading

Each database was cleared before loading.

The benchmark measured:

* total node/relationship loading time
* nodes per second
* relationships per second

After loading, node and relationship counts were verified.

The measured load results are **end-to-end measurements of the specific loader implementations**. Because the loaders use different ingestion APIs, these values should not be interpreted as theoretical maximum ingestion rates of the underlying engines. 

---

## 5.2 Query latency

For query workloads, the benchmark measured:

* p50 latency
* p95 latency
* mean latency

Lower latency is better.

The benchmark included:

```text
Point lookup
1-hop traversal
2-hop traversal
3-hop traversal
Aggregation
```

The traversal benchmarks used 1,000 queries, while point lookup and aggregation used 100 queries in the recorded benchmark results. 

---

# 6. Point Lookup

| Database     |  p50 (ms) |  p95 (ms) | Mean (ms) |
| ------------ | --------: | --------: | --------: |
| **FalkorDB** | **2.508** | **3.618** | **2.622** |
| Memgraph     |     5.255 |     7.399 |     5.483 |
| Neo4j        |     9.053 |    14.835 |    10.477 |
| ArangoDB     |    51.747 |    55.443 |    51.673 |
| CognoDB      |   408.972 |   546.392 |   388.732 |



### Observation

FalkorDB produced the lowest measured point-lookup latency.

CognoDB's measured p50 was substantially higher than all four baselines.

---

# 7. 1-Hop Traversal

| Database     |  p50 (ms) |  p95 (ms) | Mean (ms) |
| ------------ | --------: | --------: | --------: |
| **FalkorDB** | **2.346** | **3.221** | **2.457** |
| Memgraph     |     5.155 |    14.736 |     6.493 |
| Neo4j        |     7.894 |    21.571 |    10.052 |
| ArangoDB     |    50.241 |    54.675 |    50.351 |
| CognoDB      |   346.651 |   441.414 |   362.585 |



### Observation

FalkorDB again produced the lowest measured latency.

CognoDB remained significantly slower than the baseline systems.

---

# 8. 2-Hop Traversal

| Database     |  p50 (ms) |   p95 (ms) | Mean (ms) |
| ------------ | --------: | ---------: | --------: |
| **FalkorDB** | **3.737** | **10.495** | **4.593** |
| Memgraph     |    10.126 |     65.512 |    20.664 |
| Neo4j        |    13.551 |    169.161 |    36.275 |
| ArangoDB     |    52.404 |    119.655 |    59.927 |
| CognoDB      |   409.358 |    944.453 |   580.082 |



### Observation

The latency gap becomes more pronounced as traversal depth increases.

CognoDB's p95 reached approximately **944 ms** for 2-hop traversal.

---

# 9. 3-Hop Traversal

| Database     |  p50 (ms) |  p95 (ms) | Mean (ms) |
| ------------ | --------: | --------: | --------: |
| **FalkorDB** | **2.689** | **5.334** | **2.796** |
| Memgraph     |    22.495 |   102.975 |    29.461 |
| Neo4j        |    30.328 |   134.691 |    39.667 |
| ArangoDB     |    67.913 |  1,115.17 |   185.774 |
| CognoDB      |   989.180 |  4,839.47 |  1,595.53 |



### Observation

3-hop traversal exposes the largest performance difference.

CognoDB recorded:

```text
p50: 989.180 ms
p95: 4839.47 ms
```

while FalkorDB recorded:

```text
p50: 2.689 ms
p95: 5.334 ms
```

This indicates that traversal depth is currently a major performance challenge for CognoDB.

---

# 10. Aggregation

| Database     |  p50 (ms) |  p95 (ms) | Mean (ms) |
| ------------ | --------: | --------: | --------: |
| **FalkorDB** | **0.481** | **1.104** | **0.606** |
| Neo4j        |     3.067 |     6.024 |     3.329 |
| Memgraph     |     4.463 |     6.536 |     4.619 |
| ArangoDB     |    47.745 |    52.210 |    47.747 |
| CognoDB      |   318.211 |   347.697 |   316.008 |



### Observation

FalkorDB again achieved the lowest measured latency.

CognoDB's aggregation latency was considerably higher than the baselines.

---

# 11. Load Performance

| Database     |   Load Time |  Nodes/sec | Relationships/sec |
| ------------ | ----------: | ---------: | ----------------: |
| **ArangoDB** | **7.432 s** | **957.36** |      **13,951.8** |
| Neo4j        |     7.821 s |     909.74 |            13,258 |
| CognoDB      |    57.912 s |     122.86 |          1,790.46 |
| Memgraph     |    99.659 s |      71.39 |          1,040.44 |
| FalkorDB     |   156.210 s |      45.55 |            663.78 |



### Observation

ArangoDB had the fastest measured loading phase, closely followed by Neo4j.

CognoDB was substantially faster than Memgraph and FalkorDB in this particular loader implementation, but substantially slower than ArangoDB and Neo4j.

Again, these results should be interpreted as **implementation-level end-to-end loader measurements**, not engine-only ingestion limits. 

---

# 12. Concurrency Benchmark

The concurrency experiment used point lookups with:

```text
1 client
10 clients
40 clients
```

## 12.1 One client

| Database |        QPS |          p50 |          p95 |
| -------- | ---------: | -----------: | -----------: |
| FalkorDB | **146.27** | **2.523 ms** | **7.920 ms** |
| Memgraph |     138.61 |     5.054 ms |    12.022 ms |
| Neo4j    |      50.94 |     6.468 ms |     9.568 ms |
| ArangoDB |      18.70 |    52.518 ms |    61.872 ms |
| CognoDB  |       3.10 |   318.823 ms |   327.976 ms |



## 12.2 Ten clients

| Database     |          QPS |          p50 |          p95 |
| ------------ | -----------: | -----------: | -----------: |
| **FalkorDB** | **1,966.76** | **3.798 ms** | **8.441 ms** |
| Memgraph     |       699.56 |    12.050 ms |    24.616 ms |
| Neo4j        |       487.70 |    14.635 ms |    24.564 ms |
| ArangoDB     |       181.63 |    53.041 ms |    63.531 ms |
| CognoDB      |        23.22 |   406.529 ms |   480.165 ms |



## 12.3 Forty clients

| Database     |          QPS |           p50 |           p95 |
| ------------ | -----------: | ------------: | ------------: |
| **FalkorDB** | **2,456.13** | **12.192 ms** | **25.749 ms** |
| Memgraph     |       775.20 |     45.015 ms |     87.915 ms |
| Neo4j        |       582.33 |     55.363 ms |    101.861 ms |
| ArangoDB     |       487.03 |     73.327 ms |    119.320 ms |
| CognoDB      |        41.38 |    400.868 ms |   2,320.33 ms |



---

# 13. Concurrency Analysis

At 40 clients:

**FalkorDB:**

```text
2,456.13 QPS
12.192 ms p50
25.749 ms p95
```

**CognoDB:**

```text
41.38 QPS
400.868 ms p50
2320.33 ms p95
```



This demonstrates a significant concurrency-performance gap under the current implementation.

The CognoDB p95 also grows dramatically under the 40-client workload, indicating substantial tail-latency degradation.

---

# 14. Overall Results

The benchmark produced the following broad ranking for **query latency**:

| Rank | Database     | Overall observation                                     |
| ---: | ------------ | ------------------------------------------------------- |
|   🥇 | **FalkorDB** | Lowest measured latency across all five query workloads |
|   🥈 | **Memgraph** | Strong traversal and concurrency performance            |
|   🥉 | **Neo4j**    | Strong general-purpose graph performance                |
|    4 | **ArangoDB** | Strong loading performance but higher query latency     |
|    5 | **CognoDB**  | Significant latency and concurrency gap                 |

The consolidated results specifically show FalkorDB as the lowest-p50 system across all five query workloads. 

For loading, the ranking differs:

```text
ArangoDB
   ↓
Neo4j
   ↓
CognoDB
   ↓
Memgraph
   ↓
FalkorDB
```



This demonstrates why the benchmark should not use a single metric to characterize overall database performance.

---

# 15. CognoDB Performance Assessment

The current benchmark indicates that **CognoDB's principal performance bottleneck is query execution rather than simply data ingestion**.

The largest concerns are:

### Point lookup

High baseline latency:

**408.972 ms p50**

### Traversal

Latency grows substantially with traversal depth:

```text
1-hop: 346.651 ms
2-hop: 409.358 ms
3-hop: 989.180 ms
```



### Concurrency

At 40 clients:

```text
41.38 QPS
400.868 ms p50
2320.33 ms p95
```



These measurements suggest that future CognoDB optimization should focus heavily on:

* query execution overhead
* index lookup efficiency
* graph traversal implementation
* connection/session overhead
* concurrency handling
* query planning
* caching
* reducing per-query round trips

These are **engineering hypotheses suggested by the benchmark**, not conclusions directly proven by the measurements.

---

# 16. Important Benchmark Limitations

The results should be interpreted within the experimental conditions.

### 16.1 Different ingestion implementations

The database loaders don't use identical ingestion APIs.

Therefore:

> Load-time results represent the complete benchmark loader implementations rather than an engine-only ingestion limit.

This is explicitly noted in the consolidated benchmark. 

### 16.2 Local environment

The experiment was performed on a local machine with Docker containers and constrained memory.

Therefore, the results may differ significantly on production hardware.

### 16.3 Query implementations

Equivalent logical operations were tested, but the underlying query implementations/adapters differ between systems.

Consequently, the benchmark evaluates the **complete client/database path used by this project**, rather than purely isolated database-engine execution.

### 16.4 Dataset size

The dataset contains only:

```text
7,115 nodes
103,689 relationships
```

Larger graphs may produce different performance characteristics.

### 16.5 Limited concurrency levels

The concurrency test used:

```text
1
10
40
```

clients.

It does not establish behavior at substantially higher concurrency.

---

# 17. Final Conclusion

Under the tested workload and local configuration, **FalkorDB achieved the strongest measured query performance**, recording the lowest p50 latency across point lookup, 1-hop traversal, 2-hop traversal, 3-hop traversal, and aggregation. It also achieved the highest measured point-lookup throughput at 40 concurrent clients. 

**ArangoDB and Neo4j demonstrated the strongest measured loading performance**, with load times of 7.432 seconds and 7.821 seconds respectively. 

**CognoDB successfully loaded and queried the complete dataset, but its current implementation showed substantially higher latency and lower concurrent throughput than the evaluated baselines.** The performance gap became particularly pronounced with deeper graph traversals and concurrent workloads. 

Therefore, the current benchmark provides a useful baseline for **future CognoDB optimization**. The most valuable next step is not another comparison run, but profiling CognoDB's query path to identify why point lookup and traversal operations require hundreds of milliseconds while the baseline systems complete equivalent operations in milliseconds.

---

## 18. Reproducibility

The benchmark produced the following result files:

```text
results/
├── point_lookup.json
├── traversal_1hop.json
├── traversal_2hop.json
├── traversal_3hop.json
├── aggregation.json
├── concurrency.json
└── final_benchmark.json
```

The consolidated file contains the benchmark dataset metadata and all recorded result sets.

The benchmark should be rerun after any significant CognoDB optimization, using the same dataset, query workload, resource configuration, warm-up procedure, and client configuration so that improvements can be measured against this baseline.

### Baseline status

**CognoDB benchmark baseline: COMPLETE**

This is now a solid **v1.0 performance baseline** for the project.
