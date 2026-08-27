import redis

from database import DatabaseAdapter


class FalkorDBAdapter(DatabaseAdapter):

    def __init__(self):
        self.client = None
        self.graph_name = "wikivote"

    def connect(self):
        self.client = redis.Redis(
            host="localhost",
            port=6379,
            decode_responses=True
        )

        self.client.ping()

    def close(self):
        if self.client:
            self.client.close()

    def _query(self, query):
        return self.client.execute_command(
            "GRAPH.QUERY",
            self.graph_name,
            query
        )

    def point_lookup(self, user_id):
        result = self._query(
            f"""
            MATCH (u:User {{id: {user_id}}})
            RETURN u.id
            """
        )

        return result

    def traversal_1hop(self, user_id):
        result = self._query(
            f"""
            MATCH (u:User {{id: {user_id}}})
                  -[:VOTED_FOR]->
                  (v:User)
            RETURN v.id
            """
        )

        return result

    def traversal_2hop(self, user_id):
        result = self._query(
            f"""
            MATCH (u:User {{id: {user_id}}})
                  -[:VOTED_FOR]->
                  ()-[:VOTED_FOR]->
                  (v:User)
            RETURN DISTINCT v.id
            """
        )

        return result

    def traversal_3hop(self, user_id):
        result = self._query(
            f"""
            MATCH (u:User {{id: {user_id}}})
                  -[:VOTED_FOR]->
                  ()-[:VOTED_FOR]->
                  ()-[:VOTED_FOR]->
                  (v:User)
            RETURN DISTINCT v.id
            """
        )

        return result

    def aggregation(self):
        result = self._query(
            """
            MATCH (u:User)
            RETURN count(u)
            """
        )

        return result