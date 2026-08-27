from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USERNAME = "neo4j"
PASSWORD = ""

with GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
) as driver:

    driver.verify_connectivity()

    result = driver.execute_query(
        "RETURN 1 AS test"
    )

    print("Neo4j connection established successfully.")
    print("Query result:", result.records[0]["test"])