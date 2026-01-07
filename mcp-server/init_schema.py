from neo4j import GraphDatabase
import os

# Connect to Neo4j
uri = os.getenv("NEO4J_URI", "bolt://neo4j:7687")
user = os.getenv("NEO4J_USER", "neo4j")
password = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(uri, auth=(user, password))

schema_queries = [
    "CREATE CONSTRAINT person_id_unique IF NOT EXISTS FOR (p:Person) REQUIRE p.id IS UNIQUE",
    "CREATE CONSTRAINT meeting_id_unique IF NOT EXISTS FOR (m:Meeting) REQUIRE m.id IS UNIQUE",
    "CREATE CONSTRAINT action_item_id_unique IF NOT EXISTS FOR (a:ActionItem) REQUIRE a.id IS UNIQUE",
    "CREATE CONSTRAINT decision_id_unique IF NOT EXISTS FOR (d:Decision) REQUIRE d.id IS UNIQUE",
    "CREATE CONSTRAINT content_id_unique IF NOT EXISTS FOR (c:Content) REQUIRE c.id IS UNIQUE",
    "CREATE CONSTRAINT person_telegram_unique IF NOT EXISTS FOR (p:Person) REQUIRE p.telegram_id IS UNIQUE",
    "CREATE INDEX meeting_datetime IF NOT EXISTS FOR (m:Meeting) ON (m.datetime)",
    "CREATE INDEX meeting_status IF NOT EXISTS FOR (m:Meeting) ON (m.status)",
    "CREATE INDEX action_item_status IF NOT EXISTS FOR (a:ActionItem) ON (a.status)",
    "CREATE INDEX content_status IF NOT EXISTS FOR (c:Content) ON (c.status)",
    "CREATE INDEX content_type IF NOT EXISTS FOR (c:Content) ON (c.type)"
]

def run_schema():
    with driver.session() as session:
        for query in schema_queries:
            try:
                print(f"Running: {query}")
                session.run(query)
                print("OK")
            except Exception as e:
                print(f"Error: {e}")

if __name__ == "__main__":
    run_schema()
    driver.close()
