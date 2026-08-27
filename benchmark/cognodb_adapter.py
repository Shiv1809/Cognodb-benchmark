import os

from dotenv import load_dotenv
from neo4j import GraphDatabase

from database import DatabaseAdapter


load_dotenv()


class CognoDBAdapter(DatabaseAdapter):

    def __init__(self):
        self.uri = os.getenv("COGNODB_URI")
        self.username = os.getenv("COGNODB_USERNAME")
        self.password = os.getenv("COGNODB_PASSWORD")

        self.driver = None

    def connect(self):
        if not self.uri or not self.username or not self.password:
            raise RuntimeError(
                "CognoDB environment variables are missing."
            )

        self.driver = GraphDatabase.driver(
            self.uri,
            auth=(self.username, self.password)
        )

        self.driver.verify_connectivity()

    def close(self):
        if self.driver:
            self.driver.close()

    def point_lookup(self, user_id):
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (u:User {id: $id})
                RETURN u.id AS id
                """,
                id=user_id
            )

            return result.single()

    def traversal_1hop(self, user_id):
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (u:User {id: $id})
                      -[:VOTED_FOR]->
                      (v:User)
                RETURN v.id AS id
                """,
                id=user_id
            )

            return result.data()

    def traversal_2hop(self, user_id):
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (u:User {id: $id})
                      -[:VOTED_FOR]->
                      ()-[:VOTED_FOR]->
                      (v:User)
                RETURN DISTINCT v.id AS id
                """,
                id=user_id
            )

            return result.data()

    def traversal_3hop(self, user_id):
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (u:User {id: $id})
                      -[:VOTED_FOR]->
                      ()-[:VOTED_FOR]->
                      ()-[:VOTED_FOR]->
                      (v:User)
                RETURN DISTINCT v.id AS id
                """,
                id=user_id
            )

            return result.data()

    def aggregation(self):
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (u:User)
                RETURN count(u) AS user_count
                """
            )

            return result.single()