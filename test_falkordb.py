import redis

client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

try:
    response = client.ping()

    print("FalkorDB connection established successfully.")
    print("Ping response:", response)

finally:
    client.close()