from arangodb_adapter import ArangoDBAdapter


def main():

    db = ArangoDBAdapter()

    db.connect()

    print("ArangoDB adapter connected.")

    result = db.point_lookup(3)
    print("Point lookup result:", result)

    result = db.traversal_1hop(3)
    print("1-hop result count:", len(result))

    result = db.traversal_2hop(3)
    print("2-hop result count:", len(result))

    result = db.traversal_3hop(3)
    print("3-hop result count:", len(result))

    result = db.aggregation()
    print("Aggregation result:", result)

    db.close()


if __name__ == "__main__":
    main()