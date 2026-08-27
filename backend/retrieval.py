import os
import requests
import psycopg


EMBEDDER_URL = os.getenv(
    "EMBEDDER_URL",
    "http://localhost:8080"
)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://rag:rag@localhost:5440/rag"
)


def embed_query(query):
    response = requests.post(
        f"{EMBEDDER_URL}/embed",
        json={
            "inputs": [query]
        },
        timeout=300
    )

    response.raise_for_status()

    return response.json()[0]


def retrieve(query, top_k=5):
    query_embedding = embed_query(query)

    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute(
            """
            SELECT
                document_id,
                chunk_id,
                content,
                metadata,
                1 - (embedding <=> %s::vector) AS similarity
            FROM chunks
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector
            LIMIT %s
            """,
            (
                query_embedding,
                query_embedding,
                top_k
            )
        ).fetchall()

    return [
        {
            "document_id": row[0],
            "chunk_id": row[1],
            "text": row[2],
            "metadata": row[3],
            "similarity": float(row[4])
        }
        for row in rows
    ]