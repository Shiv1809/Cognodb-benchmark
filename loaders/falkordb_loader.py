import csv
import time
from pathlib import Path

import redis


REDIS_HOST = "localhost"
REDIS_PORT = 6379

NODES_FILE = Path("datasets/nodes.csv")
RELATIONSHIPS_FILE = Path("datasets/relationships.csv")

GRAPH_NAME = "wikivote"

EXPECTED_NODES = 7115
EXPECTED_RELATIONSHIPS = 103689


def load_falkordb():

    client = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        decode_responses=True
    )

    print("Connected to FalkorDB.")

    client.ping()

    print("Clearing existing FalkorDB graph...")

    try:
        client.execute_command(
            "GRAPH.DELETE",
            GRAPH_NAME
        )
    except redis.exceptions.ResponseError:
        pass

    print("Starting load timer...")

    start_time = time.perf_counter()

    print("Loading nodes...")

    with NODES_FILE.open(
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        batch = []

        for row in reader:

            batch.append(int(row["id"]))

            if len(batch) >= 500:

                for node_id in batch:

                    client.execute_command(
                        "GRAPH.QUERY",
                        GRAPH_NAME,
                        f"CREATE (:User {{id: {node_id}}})"
                    )

                batch.clear()

        for node_id in batch:

            client.execute_command(
                "GRAPH.QUERY",
                GRAPH_NAME,
                f"CREATE (:User {{id: {node_id}}})"
            )

    print("Loading relationships...")

    with RELATIONSHIPS_FILE.open(
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            source = int(row["source"])
            target = int(row["target"])

            query = f"""
            MATCH (source:User {{id: {source}}})
            MATCH (target:User {{id: {target}}})
            CREATE (source)-[:VOTED_FOR]->(target)
            """

            client.execute_command(
                "GRAPH.QUERY",
                GRAPH_NAME,
                query
            )

    end_time = time.perf_counter()

    elapsed_seconds = end_time - start_time

    print("FalkorDB loading complete.")

    node_result = client.execute_command(
        "GRAPH.QUERY",
        GRAPH_NAME,
        "MATCH (u:User) RETURN count(u)"
    )

    relationship_result = client.execute_command(
        "GRAPH.QUERY",
        GRAPH_NAME,
        "MATCH ()-[r:VOTED_FOR]->() RETURN count(r)"
    )

    node_count = int(
        node_result[1][0][0]
    )

    relationship_count = int(
        relationship_result[1][0][0]
    )

    print(
        f"Nodes in FalkorDB: {node_count}"
    )

    print(
        f"Relationships in FalkorDB: "
        f"{relationship_count}"
    )

    if node_count != EXPECTED_NODES:

        raise RuntimeError(
            f"Expected {EXPECTED_NODES} nodes, "
            f"found {node_count}."
        )

    if relationship_count != EXPECTED_RELATIONSHIPS:

        raise RuntimeError(
            f"Expected {EXPECTED_RELATIONSHIPS} "
            f"relationships, found "
            f"{relationship_count}."
        )

    nodes_per_second = (
        node_count / elapsed_seconds
    )

    relationships_per_second = (
        relationship_count / elapsed_seconds
    )

    print()
    print("FalkorDB Load Benchmark")
    print("-----------------------")

    print(
        f"Total load time: "
        f"{elapsed_seconds:.3f} seconds"
    )

    print(
        f"Nodes/sec: "
        f"{nodes_per_second:.2f}"
    )

    print(
        f"Relationships/sec: "
        f"{relationships_per_second:.2f}"
    )

    client.close()


if __name__ == "__main__":
    load_falkordb()