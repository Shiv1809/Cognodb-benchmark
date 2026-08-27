import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("COGNODB_URI")
USERNAME = os.getenv("COGNODB_USERNAME")
PASSWORD = os.getenv("COGNODB_PASSWORD")

if not URI or not USERNAME or not PASSWORD:
    raise RuntimeError("CognoDB environment variables are missing.")

with GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
) as driver:

    driver.verify_connectivity()

    print("Connection established successfully.")

    result = driver.execute_query(
        "RETURN 1 AS test"
    )

    print("Query result:", result.records[0]["test"])