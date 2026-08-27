import csv
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase


load_dotenv()

URI = os.getenv("COGNODB_URI")
USERNAME = os.getenv("COGNODB_USERNAME")
PASSWORD = os.getenv("COGNODB_PASSWORD")

NODES_FILE = Path("datasets/nodes.csv")
RELATIONSHIPS_FILE = Path("datasets/relationships.csv")

EXPECTED_NODES = 7115
EXPECTED_RELATIONSHIPS = 103689


def load_cognodb():

    if not URI or not USERNAME or not PASSWORD:
        raise RuntimeError(
            "CognoDB environment variables are missing."
        )

    driver = GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    )

    driver.verify_connectivity()

    with driver.session() as session:

        print("Connected to CognoDB.")

        print("Clearing existing CognoDB data...")

        session.run(
            "MATCH (n) DETACH DELETE n"
        ).consume()

        print("Creating User constraint/index...")

        session.run("""
            CREATE CONSTRAINT user_id_unique IF NOT EXISTS
            FOR (u:User)
            REQUIRE u.id IS UNIQUE
        """).consume()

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

                batch.append({
                    "id": int(row["id"])
                })

                if len(batch) >= 1000:

                    session.run("""
                        UNWIND $rows AS row
                        CREATE (:User {id: row.id})
                    """, rows=batch).consume()

                    batch.clear()

            if batch:

                session.run("""
                    UNWIND $rows AS row
                    CREATE (:User {id: row.id})
                """, rows=batch).consume()

        print("Loading relationships...")

        with RELATIONSHIPS_FILE.open(
            "r",
            encoding="utf-8",
            newline=""
        ) as file:

            reader = csv.DictReader(file)
            batch = []

            for row in reader:

                batch.append({
                    "source": int(row["source"]),
                    "target": int(row["target"])
                })

                if len(batch) >= 1000:

                    session.run("""
                        UNWIND $rows AS row
                        MATCH (source:User {id: row.source})
                        MATCH (target:User {id: row.target})
                        CREATE (source)-[:VOTED_FOR]->(target)
                    """, rows=batch).consume()

                    batch.clear()

            if batch:

                session.run("""
                    UNWIND $rows AS row
                    MATCH (source:User {id: row.source})
                    MATCH (target:User {id: row.target})
                    CREATE (source)-[:VOTED_FOR]->(target)
                """, rows=batch).consume()

        end_time = time.perf_counter()

        elapsed_seconds = end_time - start_time

        print("CognoDB loading complete.")

        result = session.run("""
            MATCH (u:User)
            RETURN count(u) AS nodes
        """).single()

        node_count = result["nodes"]

        result = session.run("""
            MATCH ()-[r:VOTED_FOR]->()
            RETURN count(r) AS relationships
        """).single()

        relationship_count = result["relationships"]

        print(
            f"Nodes in CognoDB: "
            f"{node_count}"
        )

        print(
            f"Relationships in CognoDB: "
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
        print("CognoDB Load Benchmark")
        print("----------------------")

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

    driver.close()


if __name__ == "__main__":
    load_cognodb()