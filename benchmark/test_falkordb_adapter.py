from falkordb_adapter import FalkorDBAdapter


def get_result_count(result):
    # FalkorDB response format:
    # [column_names, rows, metadata]
    if len(result) >= 2:
        return len(result[1])
    return 0


def main():

    db = FalkorDBAdapter()

    db.connect()

    print("FalkorDB adapter connected.")

    result = db.point_lookup(3)
    print(
        "Point lookup rows:",
        get_result_count(result)
    )

    result = db.traversal_1hop(3)
    print(
        "1-hop result count:",
        get_result_count(result)
    )

    result = db.traversal_2hop(3)
    print(
        "2-hop result count:",
        get_result_count(result)
    )

    result = db.traversal_3hop(3)
    print(
        "3-hop result count:",
        get_result_count(result)
    )

    result = db.aggregation()

    print(
        "Aggregation result:",
        result
    )

    db.close()


if __name__ == "__main__":
    main()