from neo4j import GraphDatabase

URI = "bolt://localhost:7688"

with GraphDatabase.driver(URI) as driver:
    driver.verify_connectivity()

    result = driver.execute_query(
        "RETURN 1 AS test"
    )

    print("Memgraph connection established successfully.")
    print("Query result:", result.records[0]["test"])