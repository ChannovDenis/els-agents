import os
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance

def register_qdrant_tools(mcp):
    host = os.getenv("QDRANT_HOST", "qdrant")
    port = int(os.getenv("QDRANT_PORT", 6333))
    
    client = QdrantClient(host=host, port=port)

    @mcp.tool()
    def qdrant_index(collection: str, id: str, text: str, vector: list[float], metadata: dict = {}) -> str:
        """Index a text chunk with its vector embedding."""
        try:
            # Ensure collection exists
            if not client.collection_exists(collection_name=collection):
                 client.create_collection(
                    collection_name=collection,
                    vectors_config=VectorParams(size=len(vector), distance=Distance.COSINE),
                )
            
            client.upsert(
                collection_name=collection,
                points=[
                    PointStruct(
                        id=id,
                        vector=vector,
                        payload={"text": text, **metadata}
                    )
                ]
            )
            return "Indexed successfully."
        except Exception as e:
            return f"Qdrant Error: {e}"

    @mcp.tool()
    def qdrant_search(collection: str, vector: list[float], limit: int = 5) -> list:
        """Search for similar texts using a query vector."""
        try:
            results = client.search(
                collection_name=collection,
                query_vector=vector,
                limit=limit
            )
            return [{"score": hit.score, "payload": hit.payload} for hit in results]
        except Exception as e:
             return [{"error": str(e)}]
