from arango import ArangoClient

from database import DatabaseAdapter


class ArangoDBAdapter(DatabaseAdapter):

    def __init__(self):
        self.client = None
        self.db = None

    def connect(self):
        self.client = ArangoClient(
            hosts="http://localhost:8529"
        )

        self.db = self.client.db(
            "_system",
            username="root",
            password=""
        )

    def close(self):
        self.client = None
        self.db = None

    def point_lookup(self, user_id):
        cursor = self.db.aql.execute(
            """
            FOR u IN users
                FILTER u.id == @id
                RETURN u.id
            """,
            bind_vars={"id": user_id}
        )

        return next(cursor, None)

    def traversal_1hop(self, user_id):
        cursor = self.db.aql.execute(
            """
            FOR v IN 1..1 OUTBOUND
                CONCAT("users/", @id)
                GRAPH "wikivote"
                RETURN v.id
            """,
            bind_vars={"id": user_id}
        )

        return list(cursor)

    def traversal_2hop(self, user_id):
        cursor = self.db.aql.execute(
            """
            FOR v IN 2..2 OUTBOUND
                CONCAT("users/", @id)
                GRAPH "wikivote"
                RETURN DISTINCT v.id
            """,
            bind_vars={"id": user_id}
        )

        return list(cursor)

    def traversal_3hop(self, user_id):
        cursor = self.db.aql.execute(
            """
            FOR v IN 3..3 OUTBOUND
                CONCAT("users/", @id)
                GRAPH "wikivote"
                RETURN DISTINCT v.id
            """,
            bind_vars={"id": user_id}
        )

        return list(cursor)

    def aggregation(self):
        cursor = self.db.aql.execute(
            """
            FOR u IN users
                COLLECT WITH COUNT INTO user_count
                RETURN user_count
            """
        )

        return next(cursor, None)