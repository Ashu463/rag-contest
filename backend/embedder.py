import os
import uuid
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


def embed_texts(texts):
    response = requests.post(
        f"{EMBEDDER_URL}/embed",
        json={
            "inputs": texts
        },
        timeout=600
    )

    response.raise_for_status()

    return response.json()


def save_document(
    document_id,
    document_type,
    source_name=None
):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            """
            INSERT INTO documents (
                id,
                document_id,
                document_type,
                source_name
            )
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (document_id)
            DO UPDATE SET
                document_type = EXCLUDED.document_type,
                source_name = EXCLUDED.source_name
            """,
            (
                str(uuid.uuid4()),
                document_id,
                document_type,
                source_name
            )
        )


def save_chunks(document_id, chunks):
    BATCH_SIZE = 16

    texts = [chunk["text"] for chunk in chunks]
    embeddings = []

    for i in range(0, len(texts), BATCH_SIZE):
        batch = texts[i:i + BATCH_SIZE]
        embeddings.extend(embed_texts(batch))

    with psycopg.connect(DATABASE_URL) as conn:

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings),
            start=1
        ):

            conn.execute(
                """
                INSERT INTO chunks (
                    document_id,
                    chunk_id,
                    content,
                    metadata,
                    embedding
                )
                VALUES (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                )
                ON CONFLICT (
                    document_id,
                    chunk_id
                )
                DO UPDATE SET
                    content = EXCLUDED.content,
                    metadata = EXCLUDED.metadata,
                    embedding = EXCLUDED.embedding
                """,
                (
                    document_id,
                    chunk["metadata"].get(
                        "chunk_id",
                        index
                    ),
                    chunk["text"],
                    psycopg.types.json.Jsonb(
                        chunk["metadata"]
                    ),
                    embedding
                )
            )


def embed_and_store(
    document_id,
    document_type,
    chunks,
    source_name=None
):
    save_document(
        document_id=document_id,
        document_type=document_type,
        source_name=source_name
    )

    save_chunks(
        document_id=document_id,
        chunks=chunks
    )