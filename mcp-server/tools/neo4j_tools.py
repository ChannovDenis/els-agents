from neo4j import GraphDatabase
import os

def register_neo4j_tools(mcp):
    driver = GraphDatabase.driver(
        os.getenv("NEO4J_URI", "bolt://neo4j:7687"),
        auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD"))
    )

    @mcp.tool()
    def neo4j_query(query: str, params: dict = {}) -> list:
        """Execute a raw Cypher query against the Neo4j database."""
        with driver.session() as session:
            result = session.run(query, params)
            return [record.data() for record in result]

    @mcp.tool()
    def neo4j_create_node(label: str, properties: dict) -> dict:
        """Create a new node with the specified label and properties."""
        query = f"CREATE (n:{label} $props) RETURN n"
        with driver.session() as session:
            result = session.run(query, props=properties)
            record = result.single()
            return record["n"] if record else {}

    @mcp.tool()
    def neo4j_create_relationship(from_id: str, to_id: str, type: str, properties: dict = {}) -> dict:
        """Create a relationship between two nodes identified by their IDs."""
        query = f"""
        MATCH (a), (b)
        WHERE a.id = $from_id AND b.id = $to_id
        CREATE (a)-[r:{type} $props]->(b)
        RETURN r
        """
        with driver.session() as session:
            result = session.run(query, from_id=from_id, to_id=to_id, props=properties)
            record = result.single()
            return dict(record["r"]) if record else {}
