import csv
import time
from pathlib import Path

from arango import ArangoClient


ARANGO_URL = "http://localhost:8529"
ARANGO_USERNAME = "root"
ARANGO_PASSWORD = "BenchmarkPassword123!"

NODES_FILE = Path("datasets/nodes.csv")
RELATIONSHIPS_FILE = Path("datasets/relationships.csv")

GRAPH_NAME = "wikivote"
VERTEX_COLLECTION = "users"
EDGE_COLLECTION = "voted_for"

EXPECTED_NODES = 7115
EXPECTED_RELATIONSHIPS = 103689


def load_arangodb():

    client = ArangoClient(hosts=ARANGO_URL)

    db = client.db(
        "_system",
        username=ARANGO_USERNAME,
        password=ARANGO_PASSWORD
    )

    print("Connected to ArangoDB.")

    if db.has_graph(GRAPH_NAME):

        print("Removing existing Wiki-Vote graph...")

        db.delete_graph(
            GRAPH_NAME,
            drop_collections=True
        )

    print("Creating Wiki-Vote graph...")

    graph = db.create_graph(GRAPH_NAME)

    users = graph.create_vertex_collection(
        VERTEX_COLLECTION
    )

    voted_for = graph.create_edge_definition(
        edge_collection=EDGE_COLLECTION,
        from_vertex_collections=[VERTEX_COLLECTION],
        to_vertex_collections=[VERTEX_COLLECTION]
    )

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

            node_id = int(row["id"])

            batch.append({
                "_key": str(node_id),
                "id": node_id
            })

            if len(batch) >= 1000:

                users.insert_many(batch)
                batch.clear()

        if batch:

            users.insert_many(batch)

    print("Loading relationships...")

    with RELATIONSHIPS_FILE.open(
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        batch = []

        for row in reader:

            source = int(row["source"])
            target = int(row["target"])

            batch.append({
                "_from": f"{VERTEX_COLLECTION}/{source}",
                "_to": f"{VERTEX_COLLECTION}/{target}"
            })

            if len(batch) >= 1000:

                voted_for.insert_many(batch)
                batch.clear()

        if batch:

            voted_for.insert_many(batch)

    end_time = time.perf_counter()

    elapsed_seconds = end_time - start_time

    print("ArangoDB loading complete.")

    node_count = users.count()

    relationship_count = voted_for.count()

    print(
        f"Nodes in ArangoDB: "
        f"{node_count}"
    )

    print(
        f"Relationships in ArangoDB: "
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
    print("ArangoDB Load Benchmark")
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


if __name__ == "__main__":
    load_arangodb()