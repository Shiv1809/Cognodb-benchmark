from arango import ArangoClient

client = ArangoClient(hosts="http://localhost:8529")

db = client.db(
    "_system",
    username="root",
    password="BenchmarkPassword123!"
)

result = db.version()

print("ArangoDB connection established successfully.")
print("ArangoDB version:", result)