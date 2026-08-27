import argparse

from backend.chunking import (
    chunk_book,
    chunk_conversation,
    chunk_numbered_doc,
    chunk_by_topic,
    split_oversized_chunks
)

from backend.embedder import embed_and_store
from backend.retrieval import retrieve


def ingest(
    document_id,
    document_type,
    text,
    source_name=None
):
    if document_type == "book":
        chunks = chunk_book(
            text,
            document_id=document_id
        )

    elif document_type == "conversation":
        chunks = chunk_conversation(text)

        for chunk in chunks:
            chunk["metadata"]["document_id"] = document_id

    elif document_type == "numbered":
        chunks = chunk_numbered_doc(
            text,
            document_id=document_id
        )

    elif document_type == "topic":
        chunks = chunk_by_topic(
            text,
            document_id=document_id
        )

    else:
        raise ValueError(
            f"Unknown document type: {document_type}"
        )

    chunks = split_oversized_chunks(chunks)

    embed_and_store(
        document_id=document_id,
        document_type=document_type,
        chunks=chunks,
        source_name=source_name
    )

    return len(chunks)


def query(question, top_k=5):
    results = retrieve(
        question,
        top_k=top_k
    )

    for result in results:
        print(
            f"\nSimilarity: {result['similarity']:.4f}"
        )
        print(
            f"Document: {result['document_id']}"
        )
        print(
            f"Chunk: {result['chunk_id']}"
        )
        print(result["text"])

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "mode",
        choices=["ingest", "query"]
    )

    parser.add_argument(
        "--document-id"
    )

    parser.add_argument(
        "--document-type",
        choices=[
            "book",
            "conversation",
            "numbered",
            "topic"
        ]
    )

    parser.add_argument(
        "--file"
    )

    parser.add_argument(
        "--question"
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=5
    )

    args = parser.parse_args()

    if args.mode == "ingest":

        from backend.cleaning import clean_doc, pdf_to_text

        if args.file.lower().endswith(".pdf"):
            text = clean_doc(pdf_to_text(args.file))
        else:
            with open(
                args.file,
                "r",
                encoding="utf-8"
            ) as file:
                text = file.read()

        count = ingest(
            document_id=args.document_id,
            document_type=args.document_type,
            text=text,
            source_name=args.file
        )

        print(
            f"Ingested {count} chunks."
        )

    elif args.mode == "query":

        query(
            question=args.question,
            top_k=args.top_k
        )

# Documents
#    ↓
# Parsing / extraction
#    ↓
# Cleaning / normalization
#    ↓
# Chunking
#    ↓
# Metadata
#    ↓
# Embedding generation
#    ↓
# Vector index / storage